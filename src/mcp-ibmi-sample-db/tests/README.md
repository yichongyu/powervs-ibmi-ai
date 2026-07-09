# MCP Server Tests

Two test suites for [`server.py`](../server.py):

| File | Needs IBM i? | What it covers |
|---|---|---|
| `test_server_unit.py` | No | Pure logic — `_quote_literal`, all tool return shapes, `run_sample_query` validation |
| `test_server_integration.py` | Yes | Live DB — real rows returned, schema content, connectivity |

## Setup

```bash
cd src/mcp-ibmi-sample-db
python3 -m venv venv-test
source venv-test/bin/activate
pip install -r requirements.txt -r tests/requirements-test.txt
```

## Run unit tests (no IBM i needed)

```bash
pytest tests/test_server_unit.py -v
```

## Run integration tests (IBM i required)

Point `MAPEPIRE_CONFIG` at a real ini file before running:

```bash
export MAPEPIRE_CONFIG=./mapepire.ini   # contains real credentials
pytest tests/test_server_integration.py -v
```

If `MAPEPIRE_CONFIG` is missing or the credentials are incomplete the integration
tests are **skipped automatically** — they will not fail your CI pipeline.

## Run everything

```bash
pytest tests/ -v
```
