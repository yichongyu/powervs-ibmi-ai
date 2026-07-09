# IBM i Sample Database MCP Server

## Overview

A Model Context Protocol (MCP) server that gives AI agents read access to the IBM i SQL sample schema. It connects to IBM i through a [Mapepire](https://github.com/Mapepire-IBMi/mapepire-server) server using `mapepire_python`, and is designed to be deployed to IBM Cloud Code Engine and connected to an agent such as watsonx Orchestrate.

---

## Prerequisites

The following must be in place on IBM i before deploying the MCP server.

### 1 — Create the sample schema

From a 5250 session or SSH into the IBM i LPAR:

```sql
CALL QSYS.CREATE_SQL_SAMPLE('SAMPLE')
```

Verify:

```sql
SELECT * FROM SAMPLE.EMPLOYEE FETCH FIRST 5 ROWS ONLY
```

### 2 — Create a dedicated IBM i user

Create a user with read-only access to the sample schema:

```sql
CREATE USER MCPUSER PASSWORD('strong-password');
GRANT SELECT ON SAMPLE.* TO MCPUSER;
```

### 3 — Install and start the Mapepire server on IBM i

Follow the [Mapepire server installation guide](https://github.com/Mapepire-IBMi/mapepire-server). Once running, confirm connectivity from the jump server or Code Engine using the Python client:

```python
from mapepire_python.client.sql_job import SQLJob

with SQLJob("./mapepire.ini", section="mapepire") as sql_job:
    with sql_job.query("SELECT * FROM SAMPLE.EMPLOYEE FETCH FIRST 1 ROWS ONLY") as query:
        print(query.run(rows_to_fetch=1)["data"])
```

### 4 — Set up network connectivity

The MCP server running in Code Engine must be able to reach the Mapepire endpoint on IBM i. The recommended approach is **IBM Cloud Satellite Connector**, which creates a secure outbound tunnel from the jump server to IBM Cloud without exposing IBM i to the internet. See the [AI with IBM i tutorial](../../docs/tutorials/AI-with-IBMi.md) for setup steps.

---

## MCP Server

### File structure

| File | Description |
|---|---|
| [`server.py`](server.py) | MCP server and all tool implementations |
| [`requirements.txt`](requirements.txt) | Python dependencies |
| [`Dockerfile`](Dockerfile) | Container image definition |
| [`deploy.sh`](deploy.sh) | Automated deployment script for Code Engine |
| [`deploy-code-engine.yaml`](deploy-code-engine.yaml) | Code Engine app manifest |
| [`mapepire.ini.example`](mapepire.ini.example) | Example Mapepire connection configuration |
| [`.env.example`](.env.example) | Example deployment environment variables |
| [`tests/`](tests/) | Unit and integration tests |

### Available tools

| Tool | Description |
|---|---|
| `health_check` | Verify Mapepire connectivity and return the IBM i server name |
| `list_sample_tables` | List tables in the `SAMPLE` schema |
| `describe_table` | Return column metadata for a table |
| `preview_table_rows` | Fetch a small row sample from a table (max 100 rows) |
| `get_customer_orders` | Return orders for a given customer number |
| `get_order_details` | Return order header and line items for a given order number |
| `search_customers` | Search customers by partial name and optional state |
| `get_sales_summary_by_state` | Aggregate sales totals by customer state |
| `run_sample_query` | Execute a read-only `SELECT` or `WITH` statement that references the `SAMPLE` schema |

### Configuration

The server reads connection settings from a `mapepire.ini` file. Copy the example and fill in your values:

```bash
cp mapepire.ini.example mapepire.ini
```

```ini
[mapepire]
host     = <satellite-connector-endpoint or IBM i hostname>
port     = <mapepire port, e.g. 8076>
user     = MCPUSER
password = <password>
```

The following environment variables control server behaviour:

| Variable | Default | Description |
|---|---|---|
| `MAPEPIRE_CONFIG` | `./mapepire.ini` | Path to the Mapepire ini file |
| `MAPEPIRE_SECTION` | `mapepire` | INI section to use |
| `DB_SCHEMA` | `SAMPLE` | IBM i sample schema name |
| `PORT` | `8080` | HTTP listen port |
| `LOG_LEVEL` | `INFO` | Python logging level |

---

## Deployment

### Local test

Verify the server works before deploying to Code Engine.

1. Create a virtual environment and install dependencies:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Configure the connection:

   ```bash
   cp mapepire.ini.example mapepire.ini
   # edit mapepire.ini with your IBM i credentials
   ```

3. Start the server:

   ```bash
   python server.py
   ```

   The server listens on `http://localhost:8080` by default.

4. Run the unit tests (no IBM i connection needed):

   ```bash
   pip install -r tests/requirements-test.txt
   pytest tests/test_server_unit.py -v
   ```

#### Docker local test

Build and run the container to validate the image before pushing:

```bash
docker build --platform linux/amd64 -t ibmi-sample-db-mcp-server .

docker run -p 8080:8080 \
  -e MAPEPIRE_CONFIG=/app/mapepire.ini \
  -e MAPEPIRE_SECTION=mapepire \
  -e DB_SCHEMA=SAMPLE \
  -v $(pwd)/mapepire.ini:/app/mapepire.ini:ro \
  ibmi-sample-db-mcp-server
```

---

### Code Engine deployment

#### Automated deployment (recommended)

```bash
cp .env.example .env
# edit .env — set CR_NAMESPACE and IBM_CLOUD_API_KEY

cp mapepire.ini.example mapepire.ini
# edit mapepire.ini with your IBM i credentials

chmod +x deploy.sh
./deploy.sh
```

The script builds and pushes the Docker image, creates the Code Engine project, stores credentials as secrets, and deploys the application.

#### Manual deployment

**1 — Build and push the image**

```bash
ibmcloud cr login
export CR_NAMESPACE=YOUR_NAMESPACE

docker build --platform linux/amd64 \
  -t us.icr.io/$CR_NAMESPACE/ibmi-sample-db-mcp-server:latest .

docker push us.icr.io/$CR_NAMESPACE/ibmi-sample-db-mcp-server:latest
```

**2 — Create the Code Engine project**

```bash
ibmcloud ce project create --name ibmi-sample-db-mcp
ibmcloud ce project select --name ibmi-sample-db-mcp
```

**3 — Store credentials as secrets**

```bash
ibmcloud ce secret create --name mapepire-config \
  --from-file mapepire.ini=./mapepire.ini

ibmcloud ce registry create --name mcp-icr-secret \
  --server us.icr.io \
  --username iamapikey \
  --password YOUR_SERVICE_ID_API_KEY
```

**4 — Deploy the application**

```bash
ibmcloud ce app create --name ibmi-sample-db-mcp-server \
  --image us.icr.io/$CR_NAMESPACE/ibmi-sample-db-mcp-server:latest \
  --registry-secret mcp-icr-secret \
  --cpu 0.25 \
  --memory 0.5G \
  --min-scale 1 \
  --max-scale 5 \
  --port 8080 \
  --env DB_SCHEMA=SAMPLE \
  --env MAPEPIRE_SECTION=mapepire \
  --mount-secret /app mapepire-config
```

To update an existing deployment, replace `app create` with `app update`.

---

## Security considerations

See [`SECURITY.md`](SECURITY.md) for full details. Key points:

- Never commit `mapepire.ini` or `.env` to version control — both are excluded by `.gitignore`
- Use IBM Cloud Code Engine secrets to store credentials in production (not environment variables)
- Use IBM Cloud Satellite Connector for secure private connectivity to IBM i
- Create a dedicated IBM i user with `SELECT`-only access to the `SAMPLE` schema
- Enable TLS for the Mapepire connection (`ignore_tls = false`)
