#!/usr/bin/env python3
"""
MCP Server for IBM i sample database access using FastMCP.
Provides sample tools that query the IBM i SQL sample schema created with
CALL QSYS.CREATE_SQL_SAMPLE('SAMPLE').
"""

import logging
import os
from typing import Any, Dict, List, Optional
from urllib.parse import quote

from fastmcp import FastMCP
from mapepire_python.client.sql_job import SQLJob

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger(__name__)

MAPEPIRE_CONFIG = os.getenv("MAPEPIRE_CONFIG", "./mapepire.ini")
MAPEPIRE_SECTION = os.getenv("MAPEPIRE_SECTION", "mapepire")
DEFAULT_SCHEMA = os.getenv("DB_SCHEMA", "SAMPLE")
PORT = int(os.getenv("PORT", "8080"))

mcp = FastMCP("IBM i Sample Database Service")


def _quote_literal(value: Any) -> str:
    """Quote a Python value for safe embedding in a SQL string."""
    if isinstance(value, bool):
        return "1" if value else "0"
    if isinstance(value, (int, float)):
        return str(value)
    return "'" + str(value).replace("'", "''") + "'"


def execute_query(query: str, rows_to_fetch: Optional[int] = None) -> List[Dict[str, Any]]:
    """Execute a SQL query through Mapepire and return rows as dictionaries."""
    try:
        with SQLJob(MAPEPIRE_CONFIG, section=MAPEPIRE_SECTION) as sql_job:
            with sql_job.query(query) as job_query:
                result = (
                    job_query.run(rows_to_fetch=rows_to_fetch)
                    if rows_to_fetch is not None
                    else job_query.run()
                )
    except Exception as exc:
        logger.error("Query execution failed: %s", exc)
        raise

    return result.get("data", [])


@mcp.tool()
def health_check() -> dict:
    """
    Verify database connectivity and return the configured sample schema.
    """
    result = execute_query("SELECT CURRENT SERVER AS SERVER_NAME FROM SYSIBM.SYSDUMMY1", rows_to_fetch=1)
    return {
        "status": "ok",
        "schema": DEFAULT_SCHEMA,
        "server": result[0]["SERVER_NAME"] if result else "unknown",
    }


@mcp.tool()
def list_sample_tables(schema: str = DEFAULT_SCHEMA) -> dict:
    """
    List the base tables that exist in the IBM i sample schema.

    Args:
        schema: Schema/library name that contains the sample database objects.

    Returns:
        Dictionary with table metadata for the schema.
    """
    query = f"""
        SELECT TABLE_SCHEMA, TABLE_NAME, TABLE_TYPE
        FROM QSYS2.SYSTABLES
        WHERE TABLE_SCHEMA = '{schema.upper()}'
        ORDER BY TABLE_NAME
    """
    tables = execute_query(query)
    return {
        "schema": schema.upper(),
        "table_count": len(tables),
        "tables": tables,
    }


@mcp.tool()
def describe_table(table_name: str, schema: str = DEFAULT_SCHEMA) -> dict:
    """
    Describe the columns for a table in the IBM i sample schema.

    Args:
        table_name: Table name to inspect.
        schema: Schema/library name that contains the table.

    Returns:
        Dictionary with ordered column metadata.
    """
    query = f"""
        SELECT COLUMN_NAME, DATA_TYPE, LENGTH, NUMERIC_SCALE, IS_NULLABLE, COLUMN_TEXT
        FROM QSYS2.SYSCOLUMNS
        WHERE TABLE_SCHEMA = '{schema.upper()}' AND TABLE_NAME = '{table_name.upper()}'
        ORDER BY ORDINAL_POSITION
    """
    columns = execute_query(query)
    return {
        "schema": schema.upper(),
        "table_name": table_name.upper(),
        "column_count": len(columns),
        "columns": columns,
    }


@mcp.tool()
def preview_table_rows(
    table_name: str,
    schema: str = DEFAULT_SCHEMA,
    limit: int = 10,
) -> dict:
    """
    Return a small preview of rows from a table in the IBM i sample schema.

    Args:
        table_name: Table name to preview.
        schema: Schema/library name that contains the table.
        limit: Maximum number of rows to return.

    Returns:
        Dictionary containing a row preview.
    """
    safe_limit = max(1, min(limit, 100))
    query = f"SELECT * FROM {schema.upper()}.{table_name.upper()} FETCH FIRST {safe_limit} ROWS ONLY"
    rows = execute_query(query)
    return {
        "schema": schema.upper(),
        "table_name": table_name.upper(),
        "row_count": len(rows),
        "rows": rows,
    }


@mcp.tool()
def get_customer_orders(
    customer_number: int,
    schema: str = DEFAULT_SCHEMA,
) -> dict:
    """
    Retrieve a customer's order history from the sample order header table.

    Args:
        customer_number: Customer identifier from the sample data.
        schema: Schema/library name that contains the sample tables.

    Returns:
        Dictionary with the customer's matching orders.
    """
    query = f"""
        SELECT ORDERNO, CUSTNO, ORDERDATE, STATUS
        FROM {schema.upper()}.ORDHDR
        WHERE CUSTNO = ?
        ORDER BY ORDERDATE DESC, ORDERNO DESC
    """
    orders = execute_query(query.replace("?", _quote_literal(customer_number)))
    return {
        "schema": schema.upper(),
        "customer_number": customer_number,
        "order_count": len(orders),
        "orders": orders,
    }


@mcp.tool()
def get_order_details(
    order_number: int,
    schema: str = DEFAULT_SCHEMA,
) -> dict:
    """
    Return header and line-item information for an order in the sample schema.

    Args:
        order_number: Order number from the sample data.
        schema: Schema/library name that contains the sample tables.

    Returns:
        Dictionary with the order header and detail rows.
    """
    header_query = f"""
        SELECT ORDERNO, CUSTNO, ORDERDATE, STATUS
        FROM {schema.upper()}.ORDHDR
        WHERE ORDERNO = ?
    """
    detail_query = f"""
        SELECT ORDERNO, LINENO, ITEMNO, QTYORDERED, PRICE, DISCOUNT
        FROM {schema.upper()}.ORDLIN
        WHERE ORDERNO = ?
        ORDER BY LINENO
    """
    header = execute_query(header_query.replace("?", _quote_literal(order_number)))
    lines = execute_query(detail_query.replace("?", _quote_literal(order_number)))
    return {
        "schema": schema.upper(),
        "order_number": order_number,
        "header": header[0] if header else None,
        "line_count": len(lines),
        "lines": lines,
    }


@mcp.tool()
def search_customers(
    name_contains: Optional[str] = None,
    state: Optional[str] = None,
    schema: str = DEFAULT_SCHEMA,
    limit: int = 25,
) -> dict:
    """
    Search sample customers by partial name and optional state.

    Args:
        name_contains: Partial value matched against first or last name.
        state: Two-character state filter.
        schema: Schema/library name that contains the sample tables.
        limit: Maximum number of customers to return.

    Returns:
        Dictionary with matching customers.
    """
    safe_limit = max(1, min(limit, 100))
    conditions = ["1 = 1"]
    params: List[Any] = []

    if name_contains:
        conditions.append("(UPPER(FIRSTNME) LIKE ? OR UPPER(LASTNAME) LIKE ?)")
        wildcard = f"%{name_contains.upper()}%"
        params.extend([wildcard, wildcard])

    if state:
        conditions.append("STATE = ?")
        params.append(state.upper())

    where_clause = " AND ".join(conditions)
    query = f"""
        SELECT CUSTNO, FIRSTNME, LASTNAME, CITY, STATE, ZIPCODE, PHONENO
        FROM {schema.upper()}.CUSTOMER
        WHERE {where_clause}
        ORDER BY LASTNAME, FIRSTNME
        FETCH FIRST {safe_limit} ROWS ONLY
    """
    for value in params:
        query = query.replace("?", _quote_literal(value), 1)
    customers = execute_query(query)
    return {
        "schema": schema.upper(),
        "filters": {
            "name_contains": name_contains,
            "state": state,
            "limit": safe_limit,
        },
        "customer_count": len(customers),
        "customers": customers,
    }


@mcp.tool()
def get_sales_summary_by_state(schema: str = DEFAULT_SCHEMA) -> dict:
    """
    Summarize sample orders by customer state.

    Args:
        schema: Schema/library name that contains the sample tables.

    Returns:
        Dictionary with order counts and sales totals by state.
    """
    query = f"""
        SELECT
            c.STATE,
            COUNT(DISTINCT h.ORDERNO) AS ORDER_COUNT,
            COUNT(*) AS LINE_COUNT,
            DECIMAL(SUM(l.QTYORDERED * l.PRICE * (1 - l.DISCOUNT)), 15, 2) AS SALES_AMOUNT
        FROM {schema.upper()}.CUSTOMER c
        INNER JOIN {schema.upper()}.ORDHDR h
            ON c.CUSTNO = h.CUSTNO
        INNER JOIN {schema.upper()}.ORDLIN l
            ON h.ORDERNO = l.ORDERNO
        GROUP BY c.STATE
        ORDER BY SALES_AMOUNT DESC, c.STATE
    """
    summary = execute_query(query)
    return {
        "schema": schema.upper(),
        "state_count": len(summary),
        "states": summary,
    }


@mcp.tool()
def run_sample_query(sql: str, schema: str = DEFAULT_SCHEMA) -> dict:
    """
    Execute a read-only SQL query against the IBM i sample schema.

    Args:
        sql: SELECT statement to execute.
        schema: Expected schema/library for the query.

    Returns:
        Dictionary containing query results.

    Notes:
        - Only SELECT or WITH statements are allowed.
        - The query must reference the configured sample schema.
    """
    normalized_sql = sql.strip()
    lowered = normalized_sql.lower()

    if not (lowered.startswith("select") or lowered.startswith("with")):
        raise ValueError("Only read-only SELECT or WITH statements are allowed.")

    if schema.upper() not in normalized_sql.upper():
        raise ValueError(
            f"The query must explicitly reference the {schema.upper()} schema."
        )

    rows = execute_query(normalized_sql)
    return {
        "schema": schema.upper(),
        "row_count": len(rows),
        "rows": rows,
        "sql": normalized_sql,
    }


if __name__ == "__main__":
    logger.info(
        "Starting IBM i sample database MCP server on port %s for schema %s",
        PORT,
        DEFAULT_SCHEMA,
    )
    mcp.run(transport="streamable-http", port=PORT, host="0.0.0.0")

# Made with Bob
