"""
Integration tests for server.py — requires a live IBM i connection.

These tests are skipped automatically when the MAPEPIRE_CONFIG environment
variable does not point to an ini file that contains valid credentials, or
when the IBM i host is unreachable.

Dependency stubs are applied in conftest.py before this module is collected,
so `import server` here gets the same stubbed version used by the unit tests.
The real IBM i connection is made inside execute_query at test runtime when
the test actually calls a tool function.

To run:
    export MAPEPIRE_CONFIG=/path/to/mapepire.ini   # real credentials
    pytest tests/test_server_integration.py -v
"""

import os
import configparser

import pytest
import server


# ---------------------------------------------------------------------------
# Skip guard — skip entire module if credentials are not available
# ---------------------------------------------------------------------------

def _credentials_available() -> bool:
    """Return True only when real (non-mock) credentials and SQLJob are present."""
    # If SQLJob is a MagicMock the integration tests can't run real queries
    try:
        from mapepire_python.client.sql_job import SQLJob
        from unittest.mock import MagicMock
        if isinstance(SQLJob, MagicMock) or isinstance(SQLJob, type(MagicMock())):
            return False
    except ImportError:
        return False

    cfg_path = os.getenv("MAPEPIRE_CONFIG", "./mapepire.ini")
    if not os.path.isfile(cfg_path):
        return False
    section = os.getenv("MAPEPIRE_SECTION", "mapepire")
    cfg = configparser.ConfigParser()
    cfg.read(cfg_path)
    if section not in cfg:
        return False
    required = {"host", "user", "password"}
    return required.issubset(set(cfg[section].keys()))


pytestmark = pytest.mark.skipif(
    not _credentials_available(),
    reason="IBM i credentials not configured or mapepire_python is stubbed — set MAPEPIRE_CONFIG to a valid ini file and run outside the unit-test stub context",
)


# ---------------------------------------------------------------------------
# health_check
# ---------------------------------------------------------------------------

class TestHealthCheckIntegration:
    def test_status_ok(self):
        result = server.health_check()
        assert result["status"] == "ok"

    def test_server_name_is_string(self):
        result = server.health_check()
        assert isinstance(result["server"], str)
        assert result["server"] != "unknown"

    def test_schema_matches_env(self):
        result = server.health_check()
        assert result["schema"] == server.DEFAULT_SCHEMA


# ---------------------------------------------------------------------------
# list_sample_tables
# ---------------------------------------------------------------------------

class TestListSampleTablesIntegration:
    def test_returns_tables(self):
        result = server.list_sample_tables()
        assert result["table_count"] > 0

    def test_employee_table_present(self):
        result = server.list_sample_tables()
        names = [t["TABLE_NAME"] for t in result["tables"]]
        assert "EMPLOYEE" in names

    def test_schema_uppercased(self):
        result = server.list_sample_tables(server.DEFAULT_SCHEMA.lower())
        assert result["schema"] == server.DEFAULT_SCHEMA.upper()


# ---------------------------------------------------------------------------
# describe_table
# ---------------------------------------------------------------------------

class TestDescribeTableIntegration:
    def test_employee_has_columns(self):
        result = server.describe_table("EMPLOYEE")
        assert result["column_count"] > 0

    def test_empno_column_present(self):
        result = server.describe_table("EMPLOYEE")
        col_names = [c["COLUMN_NAME"] for c in result["columns"]]
        assert "EMPNO" in col_names


# ---------------------------------------------------------------------------
# preview_table_rows
# ---------------------------------------------------------------------------

class TestPreviewTableRowsIntegration:
    def test_returns_rows(self):
        result = server.preview_table_rows("EMPLOYEE", limit=3)
        assert result["row_count"] == 3

    def test_limit_respected(self):
        result = server.preview_table_rows("EMPLOYEE", limit=1)
        assert len(result["rows"]) == 1


# ---------------------------------------------------------------------------
# run_sample_query
# ---------------------------------------------------------------------------

class TestRunSampleQueryIntegration:
    def test_select_from_employee(self):
        sql = f"SELECT EMPNO FROM {server.DEFAULT_SCHEMA}.EMPLOYEE FETCH FIRST 1 ROWS ONLY"
        result = server.run_sample_query(sql)
        assert result["row_count"] == 1
        assert "EMPNO" in result["rows"][0]
