# Connect watsonx.data to DB2 on IBM i

## Table of Contents

1. [Overview](#1-overview)
2. [Prerequisites](#2-prerequisites)
3. [Collect Connection Information](#3-collect-connection-information)
4. [Connect to DB2 on IBM i](#4-connect-to-db2-on-ibm-i)
   - [Option A: IBM watsonx Platform UI](#4a-option-a-ibm-watsonx-platform-ui)
   - [Option B: watsonx.data Web Console](#4b-option-b-watsonxdata-web-console)
5. [Troubleshooting](#5-troubleshooting)

---

## 1. Overview

This tutorial shows how to connect **watsonx.data** SaaS to a **DB2 database on an IBM i LPAR** running on IBM PowerVS on IBM Cloud. The connection is made over IBM Cloud Satellite Connector, which provides a secure private network path from IBM Cloud services to the IBM i system.

### 1.1 What You'll Learn

- How to collect the connection information needed from your IBM i and Satellite Connector setup
- How to add DB2 on IBM i as a connection using the **IBM watsonx platform UI** (Option A)
- How to add DB2 on IBM i as a database using the **watsonx.data web console** (Option B)

> **Two UIs, one service:** When you launch watsonx.data from IBM Cloud, it opens the **IBM watsonx platform**, which is built on Cloud Pak for Data. This platform UI and the dedicated **watsonx.data web console** are two different interfaces for the same service — you do not need to provision them separately. Follow whichever option matches how you prefer to work, or the interface you have in front of you. You do not need to do both.

### 1.2 Architecture Overview

![watsonx.data to DB2 on IBM i](../images/wxdata_ibmi/wxdata-sc-ibmi.svg){: caption="watsonx.data to DB2 on IBM i" caption-side="bottom"}

The Satellite Connector agent runs on the jump server in the PowerVS network and creates a secure tunnel between IBM Cloud services and the private IBM i network. watsonx.data connects to DB2 on IBM i using the **JT400 (JTOpen) JDBC driver** on port **8471** (the IBM i Java toolbox port used by JT400).

> **Why Satellite Connector?**
> While IBM PowerVS LPARs can technically be assigned a public IP, the recommended security practice — and the topology set up by the Deployable Architecture used in this tutorial — is to keep the IBM i LPAR on a **private IP only**, accessible only from within the PowerVS workspace via a jump server in the edge VPC. This means watsonx.data SaaS cannot reach the IBM i directly over the internet. IBM Cloud Satellite Connector solves this by running a lightweight agent on the jump server that establishes an **outbound** secure tunnel to IBM Cloud, allowing watsonx.data to connect to the IBM i private network without exposing the LPAR to the internet or opening any inbound firewall rules.

---

## 2. Prerequisites

> **Note:** All connection details in this tutorial use the Satellite Connector endpoint hostname and port — never the IBM i private IP directly. See [Section 1.2](#12-architecture-overview) for the reason.

### 2.1 Already Completed (from AI-with-IBMi.md)

The following must already be in place. Refer to [AI-with-IBMi.md](./AI-with-IBMi.md) for setup steps:

| Component | Setup reference |
|---|---|
| PowerVS IBM i LPAR provisioned | Section 2.1 |
| IBM i sample database created (`CALL QSYS.CREATE_SQL_SAMPLE('SAMPLE')`) | Section 2.2.1.3 |
| IBM i DB2 user created (`TESTER`) | Section 2.2.1.4 |
| IBM Cloud Satellite Connector instance created and agent running | Section 3.1 – 3.2 |
| watsonx.data instance provisioned | — |

### 2.2 Additional Setup for This Tutorial

The following are specific to this tutorial and not covered in [AI-with-IBMi.md](./AI-with-IBMi.md):

- **watsonx.data instance** — provisioning watsonx.data also gives you access to the IBM watsonx platform UI (built on Cloud Pak for Data). No separate provisioning is needed.

- **IBM i host servers started** — the JT400 driver requires IBM i host services to be running. If not already started, run the following from a 5250 session:
  ```text
  STRHOSTSVR SERVER(*ALL)
  ```

- **Satellite Connector endpoint for port 8471** — a dedicated endpoint routing to IBM i port 8471 is needed for the JT400 driver. This is a direct JDBC connection to DB2 on IBM i and does not use Mapepire, so a new endpoint is required. Steps to create it are covered in [Section 3.4](#34-satellite-connector-endpoint-for-db2-port-8471) of this tutorial.

  > **Port and encryption note:** IBM i uses port **8471** for unencrypted JT400 connections and port **9471** for SSL/TLS connections. This tutorial uses port 8471 without TLS configured on the IBM i side. This is acceptable here because the traffic travels through two segments:
  > 1. **IBM Cloud → Satellite Connector agent (jump server):** encrypted by the Satellite Connector TLS tunnel — data is protected over the public internet.
  > 2. **Satellite Connector agent → IBM i (within PowerVS private network):** unencrypted, but entirely within the private PowerVS network which is not exposed to the internet.
  >
  > For production environments handling sensitive data, consider configuring SSL/TLS on the IBM i host and using port 9471 to encrypt the private network segment as well. To use secure port 9471 in a production environment, IBM i must be properly configured for SSL/TLS. Refer to instructions on how to configure SSL/TLS for IBM i: [Configure Host Servers TLS Using Navigator i](https://www.ibm.com/support/pages/configure-host-servers-tls-using-navigator-i).

---

## 3. Collect Connection Information

Before configuring any connections, gather the following values. You recorded most of these during the PowerVS and Satellite Connector setup in [AI-with-IBMi.md](AI-with-IBMi.md).

### 3.1 IBM i Private IP Address

- **Where to find it:** DA output `powervs_instance_management_ip` (D) (Section 2.1.3 of [AI-with-IBMi.md](AI-with-IBMi.md))
- **Example:** `10.51.0.37`

   ![DA output](../images/ibmi/DA-5-output-info.png){: caption="watsonx.data to DB2 on IBM i" caption-side="bottom"}

Record it:
```
IBM_I_PRIVATE_IP=<your value>
```

### 3.2 IBM i DB2 User ID and Password

- **Where to find it:** Created in Section 2.2.1.4 of [AI-with-IBMi.md](AI-with-IBMi.md)
- **Example user:** `TESTER`
- **Example password:** `<your password>`

Record it:
```
DB2_USER=TESTER
DB2_PASSWORD=<your password>
```

### 3.3 DB2 Location Name (RDB Name)

The DB2 location name (also called the RDB name or relational database name) identifies the IBM i database. It is typically the system name of the IBM i LPAR.

a. SSH to the IBM i LPAR, then run:
   ```text
   system "DSPRDBDIRE"
   ```

b. The **Relational Database** is your RDB name (A).

   ![IBMi RDB Name](../images/wxdata_ibmi/ibmi-rdbname.png){: caption="IBMi RDB Name" caption-side="bottom"}

c. Alternatively, you can open IBM i console and record the system name (A).

   ![IBMi System Name](../images/wxdata_ibmi/ibmi-system-name.png){: caption="IBMi System Name" caption-side="bottom"}

Record it:
```
DB2_LOCATION_NAME=<your value>   # e.g. AS400X3X
```

### 3.4 Satellite Connector Endpoint for DB2 Port 8471

You need a Satellite Connector endpoint that routes to IBM i port **8471** (JT400 / IBM i Java toolbox). If you only have a Mapepire endpoint (port 8076) from [AI-with-IBMi.md](AI-with-IBMi.md) Section 3.3, create a new endpoint now.

a. In the IBM Cloud console, navigate to **Satellite → Connectors** and open your connector.

b. Click **User endpoints** tab (A) → **Create endpoint** (B).

   ![Satellite Connector User Endpoint](../images/wxdata_ibmi/sc-user-endpoint-1.png){: caption="Satellite Connector User Endpoint" caption-side="bottom"}

c. Configure the endpoint:
   - **Destination resource:** Agent location
   - **Endpoint name:** `ibmi-db2-endpoint` (or similar)
   - **Destination IP:** `<IBM_I_PRIVATE_IP>` (e.g., `10.51.0.37`)
   - **Destination port:** `8471`
   - **Source protocol:** TCP

d. Click **Create endpoint**.

   ![Satellite Connector User Endpoint](../images/wxdata_ibmi/sc-user-endpoint-2.png){: caption="Satellite Connector User Endpoint" caption-side="bottom"}

e. Open the newly created endpoint and record:
   ```
   SC_ENDPOINT_HOST=<value>    # e.g. c-01.private.us-south.link.satellite.cloud.ibm.com
   SC_ENDPOINT_PORT=<value>    # e.g. 34791
   ```

   ![Satellite Connector User Endpoint](../images/wxdata_ibmi/sc-user-endpoint-3.png){: caption="Satellite Connector User Endpoint" caption-side="bottom"}

### 3.5 Connection Information Summary

At this point you should have all of the following:

| Field | Your value |
|---|---|
| IBM i Private IP | |
| DB2 User | |
| DB2 Password | |
| DB2 Location Name (RDB name) | |
| Satellite Connector endpoint host | |
| Satellite Connector endpoint port (8471) | |

---

## 4. Connect to DB2 on IBM i

Watsonx.data provides two interfaces for adding a DB2 connection. Follow **Option A** to add the connection via the IBM watsonx platform UI, or **Option B** to add it directly in the watsonx.data web console. You do not need to complete both.

---

## 4A. Option A: IBM watsonx Platform UI

The IBM watsonx platform UI (built on Cloud Pak for Data) is where platform-level connections are managed. You access it by launching watsonx.data from the IBM Cloud console.

### 4A.1 Open the IBM watsonx Platform UI

a. In the IBM Cloud console, navigate to your watsonx.data instance and click **Open**.

  ![Launch watsonx.data UI](../images/wxdata_ibmi/cp4d-launch.png){: caption="Launch Cloud Pak for Data" caption-side="bottom"}

### 4A.2 Create project

a. This opens the **IBM watsonx platform UI**. From the navigation menu (hamburger icon), select **View all projects** (A) and create a project if you don't have one already.

   ![watsonx.data UI projects](../images/wxdata_ibmi/cp4d-view-projects.png){: caption="watsonx.data UI projects" caption-side="bottom"}

b. Click **project name** (A).

   ![watsonx.data UI project](../images/wxdata_ibmi/cp4d-project-name.png){: caption="watsonx.data UI project" caption-side="bottom"}

### 4A.3 Configure Connection Details

a. On **Assets** tab (A), click **New asset** (B).

   ![watsonx.data UI new asset](../images/wxdata_ibmi/cp4d-new-asset.png){: caption="watsonx.data UI new asset" caption-side="bottom"}

b. Click **Connect to a data source** tile (A).

   ![watsonx.data UI connect data source](../images/wxdata_ibmi/cp4d-connect-data-source.png){: caption="watsonx.data UI connect data source" caption-side="bottom"}


c. Choose **IBM Db2** (A) on the left, click **IBM Db2 for i** tile (B), and click **Next** (C).

   ![watsonx.data UI DB2 for i](../images/wxdata_ibmi/cp4d-db2i.png){: caption="watsonx.data UI DB2 for i" caption-side="bottom"}


d. Provide **Connection name** (A) and optional description (B).

   ![watsonx.data UI connection name](../images/wxdata_ibmi/cp4d-connection-name.png){: caption="watsonx.data UI connection name" caption-side="bottom"}

e. Choose **JT400** Driver (A), enter Satellite Connector endpoint hostname (B), port (C), and location (D) of the system (RDB name collected before).

   ![watsonx.data UI connector config](../images/wxdata_ibmi/cp4d-connector-config-2.png){: caption="watsonx.data UI connector config" caption-side="bottom"}

f. Provide **User id** (A) and **password** (B). We already created Satellite Connector endpoint, so no need to use the private connectivity here, otherwise, you can let watsonx.data to create the endpoint for you. Click **Create** (C).

   ![watsonx.data UI connector credentials](../images/wxdata_ibmi/cp4d-connector-config-3.png){: caption="watsonx.data UI connector credentials" caption-side="bottom"}

### 4A.4 Test the Connection

a. You should see the connection being created (A). Click **Import assets** (B).

   ![watsonx.data UI connection](../images/wxdata_ibmi/cp4d-connection.png){: caption="watsonx.data UI connection" caption-side="bottom"}

b. Click connection name (A), SAMPLE schema (B), EMPLOYEE table (C), and you should see the table columns (D). Click **Import** (E).

   ![watsonx.data UI import assets](../images/wxdata_ibmi/cp4d-import-assets.png){: caption="watsonx.data UI import assets" caption-side="bottom"}

c. You should see the **EMPLOYEE table** (A). Click on it.

   ![watsonx.data UI EMPLOYEE table](../images/wxdata_ibmi/cp4d-employee-table.png){: caption="watsonx.data UI MPLOYEE table" caption-side="bottom"}

d. You should see the data of the EMPLOYEE table on the left and some information on the right.

   ![watsonx.data UI EMPLOYEE data](../images/wxdata_ibmi/cp4d-employee-data.png){: caption="watsonx.data UI MPLOYEE data" caption-side="bottom"}


---

## 4B. Option B: watsonx.data Web Console

The watsonx.data web console is the dedicated lakehouse interface where you manage databases, run queries, and browse data. You access it from within the IBM watsonx platform UI.

### 4B.1 Open the watsonx.data Web Console

a. From the IBM watsonx.data instance, click **Open web console** (A).

   ![watsonx.data launch web console](../images/wxdata_ibmi/wxdata-launch-web-console.png){: caption="watsonx.data launch web console" caption-side="bottom"}

### 4B.2 Add a Database Connection

a. In the watsonx.data navigation panel, click **Infrastructure manager**.

   ![watsonx.data Infrastructure manager](../images/wxdata_ibmi/wxdata-infrastructure-manager.png){: caption="watsonx.data Infrastructure manager" caption-side="bottom"}

b. Click **Add component** (A)

   ![watsonx.data add component](../images/wxdata_ibmi/wxdata-im-add-component.png){: caption="watsonx.data add componentr" caption-side="bottom"}

c. Click **IBM Db2 for i** tile (A) and click **Next** (B).

   ![watsonx.data DB2 for i connector](../images/wxdata_ibmi/wxdata-db2i.png){: caption="watsonx.data DB2 for i connector" caption-side="bottom"}

### 4B.3 Configure the Database

a. Provide Display name (A), Database name (B) (RDB name collected before), Satellite Connector hostname (C), port (D), Username (E), and password (F). Enable Associate catalog (G) and provide catalog name (H). Click Test connection (I), and if the test is successful, click Create (J).

   ![watsonx.data DB2 for i connector](../images/wxdata_ibmi/wxdata-db2i-config.png){: caption="watsonx.data DB2 for i connector" caption-side="bottom"}

b. You should see that database (A) and catalog (B) are created.

   ![watsonx.data DB2 for i connection](../images/wxdata_ibmi/wxdata-db2i-connection.png){: caption="watsonx.data DB2 for i connection" caption-side="bottom"}

### 4B.4 Start the engine

a. Click **Engine** (A), save and restart engine (B).

   ![watsonx.data DB2 for i engine](../images/wxdata_ibmi/wxdata-engine.png){: caption="watsonx.data DB2 for i engine" caption-side="bottom"}

b. You should see the engine started.

   ![watsonx.data DB2 for i engine](../images/wxdata_ibmi/wxdata-engine-started.png){: caption="watsonx.data DB2 for i engine" caption-side="bottom"}


### 4B.5 Browse IBM i Tables

a. In the watsonx.data navigation panel, click **Data manager**.

   ![watsonx.data DB2 for i Data Manger](../images/wxdata_ibmi/wxdata-data-manager.png){: caption="watsonx.data DB2 for i Data Manger" caption-side="bottom"}

b. Expand the catalog to find the IBM i connection, then expand **SAMPLE** schema (A), click on **EMPLOYE** table (B). On **Column** tab (C), you can view the column definitions, and on **Data sample** tab (D), you can view sample data.

   ![watsonx.data DB2 for i employee table](../images/wxdata_ibmi/wxdata-employee.png){: caption="watsonx.data DB2 for i employee table" caption-side="bottom"}


### 4B.6 Run a Query

a. In the watsonx.data navigation panel, click **Query workspace**.

   ![watsonx.data DB2 for i query workspace](../images/wxdata_ibmi/wxdata-query-workspace.png){: caption="watsonx.data DB2 for i query workspace" caption-side="bottom"}

b. Run a test query against the IBM i data:
   ```sql
   SELECT EMPNO, FIRSTNME, LASTNAME, JOB, SALARY
   FROM "<catalog>"."SAMPLE"."EMPLOYEE"
   FETCH FIRST 5 ROWS ONLY
   ```
   Replace `<catalog>` with the catalog name assigned to your IBM i connection.

   ![watsonx.data DB2 for i query](../images/wxdata_ibmi/wxdata-query.png){: caption="watsonx.data DB2 for i query" caption-side="bottom"}

---

## 5. Troubleshooting

| Symptom | Likely cause | Resolution |
|---|---|---|
| Test connection times out | IBM i port 8471 not reachable through Satellite Connector | Verify the endpoint destination port is 8471 (not 8076) |
| `Password not correct` / authentication failure | Wrong user or password | Confirm `DB2_USER` and `DB2_PASSWORD` match the IBM i user profile; check `QPWDLVL` with `DSPSYSVAL SYSVAL(QPWDLVL)` |
| `Communication link failure` | IBM i host servers not started | Run `STRHOSTSVR SERVER(*ALL)` on the IBM i; verify with `NETSTAT *CNN` that port 8471 is in LISTEN state |
| `RDB not found` / unknown database | Wrong RDB / location name | Re-run `DSPRDBDIRE` on IBM i and use the `*LOCAL` entry name exactly |
| SSL handshake error | SSL enabled when it should be disabled | Set SSL to disabled in the connection; the Satellite Connector tunnel handles encryption |
| Tables not visible in Data manager | User lacks schema privileges | Run `GRANT ALL ON SCHEMA SAMPLE TO TESTER` on the IBM i (Section 2.2.1.4 of AI-with-IBMi.md) |
