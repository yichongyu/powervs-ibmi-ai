"""
Unit tests for server.py — no database connection required.

All calls to execute_query are patched so these tests run entirely offline.
Dependency stubs are applied in conftest.py before this module is collected.
"""

from unittest.mock import patch

import pytest

import server


# ---------------------------------------------------------------------------
# _quote_literal
# ---------------------------------------------------------------------------

class TestQuoteLiteral:
    def test_integer(self):
        assert server._quote_literal(42) == "42"

    def test_float(self):
        assert server._quote_literal(3.14) == "3.14"

    def test_bool_true(self):
        assert server._quote_literal(True) == "1"

    def test_bool_false(self):
        assert server._quote_literal(False) == "0"

    def test_string_plain(self):
        assert server._quote_literal("hello") == "'hello'"

    def test_string_escapes_single_quote(self):
        assert server._quote_literal("O'Brien") == "'O''Brien'"

    def test_string_multiple_quotes(self):
        assert server._quote_literal("it's a test's") == "'it''s a test''s'"


# ---------------------------------------------------------------------------
# health_check
# ---------------------------------------------------------------------------

class TestHealthCheck:
    @patch("server.execute_query", return_value=[{"SERVER_NAME": "MYIBMI"}])
    def test_returns_ok_status(self, _mock):
        result = server.health_check()
        assert result["status"] == "ok"

    @patch("server.execute_query", return_value=[{"SERVER_NAME": "MYIBMI"}])
    def test_returns_server_name(self, _mock):
        result = server.health_check()
        assert result["server"] == "MYIBMI"

    @patch("server.execute_query", return_value=[])
    def test_empty_result_returns_unknown(self, _mock):
        result = server.health_check()
        assert result["server"] == "unknown"


# ---------------------------------------------------------------------------
# list_sample_tables
# ---------------------------------------------------------------------------

class TestListSampleTables:
    @patch("server.execute_query", return_value=[
        {"TABLE_SCHEMA": "SAMPLE", "TABLE_NAME": "EMPLOYEE", "TABLE_TYPE": "T"},
        {"TABLE_SCHEMA": "SAMPLE", "TABLE_NAME": "DEPARTMENT", "TABLE_TYPE": "T"},
    ])
    def test_table_count(self, _mock):
        result = server.list_sample_tables("sample")
        assert result["table_count"] == 2

    @patch("server.execute_query", return_value=[])
    def test_schema_uppercased(self, _mock):
        result = server.list_sample_tables("sample")
        assert result["schema"] == "SAMPLE"

    @patch("server.execute_query", return_value=[])
    def test_empty_tables(self, _mock):
        result = server.list_sample_tables()
        assert result["tables"] == []


# ---------------------------------------------------------------------------
# describe_table
# ---------------------------------------------------------------------------

class TestDescribeTable:
    @patch("server.execute_query", return_value=[
        {"COLUMN_NAME": "EMPNO", "DATA_TYPE": "CHAR", "LENGTH": 6},
        {"COLUMN_NAME": "FIRSTNME", "DATA_TYPE": "VARCHAR", "LENGTH": 12},
    ])
    def test_column_count(self, _mock):
        result = server.describe_table("EMPLOYEE")
        assert result["column_count"] == 2

    @patch("server.execute_query", return_value=[])
    def test_table_name_uppercased(self, _mock):
        result = server.describe_table("employee")
        assert result["table_name"] == "EMPLOYEE"


# ---------------------------------------------------------------------------
# preview_table_rows
# ---------------------------------------------------------------------------

class TestPreviewTableRows:
    @patch("server.execute_query", return_value=[{"EMPNO": "000010"}])
    def test_row_count(self, _mock):
        result = server.preview_table_rows("EMPLOYEE")
        assert result["row_count"] == 1

    @patch("server.execute_query", return_value=[])
    def test_limit_clamped_to_1(self, mock_eq):
        server.preview_table_rows("EMPLOYEE", limit=0)
        sql = mock_eq.call_args[0][0]
        assert "FETCH FIRST 1 ROWS ONLY" in sql

    @patch("server.execute_query", return_value=[])
    def test_limit_clamped_to_100(self, mock_eq):
        server.preview_table_rows("EMPLOYEE", limit=999)
        sql = mock_eq.call_args[0][0]
        assert "FETCH FIRST 100 ROWS ONLY" in sql


# ---------------------------------------------------------------------------
# get_customer_orders
# ---------------------------------------------------------------------------

class TestGetCustomerOrders:
    @patch("server.execute_query", return_value=[
        {"ORDERNO": 1001, "CUSTNO": 42, "ORDERDATE": "2024-01-15", "STATUS": "C"},
    ])
    def test_order_count(self, _mock):
        result = server.get_customer_orders(42)
        assert result["order_count"] == 1
        assert result["customer_number"] == 42

    @patch("server.execute_query", return_value=[])
    def test_no_orders(self, _mock):
        result = server.get_customer_orders(99999)
        assert result["order_count"] == 0
        assert result["orders"] == []


# ---------------------------------------------------------------------------
# get_order_details
# ---------------------------------------------------------------------------

class TestGetOrderDetails:
    @patch("server.execute_query", side_effect=[
        [{"ORDERNO": 1001, "CUSTNO": 42, "ORDERDATE": "2024-01-15", "STATUS": "C"}],
        [{"ORDERNO": 1001, "LINENO": 1, "ITEMNO": "ABC", "QTYORDERED": 2, "PRICE": 9.99, "DISCOUNT": 0}],
    ])
    def test_header_and_lines(self, _mock):
        result = server.get_order_details(1001)
        assert result["header"]["ORDERNO"] == 1001
        assert result["line_count"] == 1

    @patch("server.execute_query", side_effect=[[], []])
    def test_missing_order_returns_none_header(self, _mock):
        result = server.get_order_details(9999)
        assert result["header"] is None
        assert result["line_count"] == 0


# ---------------------------------------------------------------------------
# run_sample_query — validation logic (no DB needed)
# ---------------------------------------------------------------------------

class TestRunSampleQuery:
    def test_rejects_insert(self):
        with pytest.raises(ValueError, match="read-only"):
            server.run_sample_query("INSERT INTO SAMPLE.EMPLOYEE VALUES (1)", schema="SAMPLE")

    def test_rejects_update(self):
        with pytest.raises(ValueError, match="read-only"):
            server.run_sample_query("UPDATE SAMPLE.EMPLOYEE SET SALARY=0", schema="SAMPLE")

    def test_rejects_missing_schema(self):
        with pytest.raises(ValueError, match="must explicitly reference"):
            server.run_sample_query("SELECT 1 FROM SYSIBM.SYSDUMMY1", schema="SAMPLE")

    @patch("server.execute_query", return_value=[{"1": 1}])
    def test_accepts_select(self, _mock):
        result = server.run_sample_query("SELECT 1 FROM SAMPLE.EMPLOYEE", schema="SAMPLE")
        assert result["row_count"] == 1

    @patch("server.execute_query", return_value=[])
    def test_accepts_with(self, _mock):
        result = server.run_sample_query(
            "WITH cte AS (SELECT 1) SELECT * FROM cte JOIN SAMPLE.EMPLOYEE ON 1=1",
            schema="SAMPLE",
        )
        assert "sql" in result

    @patch("server.execute_query", return_value=[{"1": 1}])
    def test_strips_leading_whitespace(self, mock_eq):
        server.run_sample_query("  SELECT 1 FROM SAMPLE.EMPLOYEE  ", schema="SAMPLE")
        passed_sql = mock_eq.call_args[0][0]
        assert not passed_sql.startswith(" ")
