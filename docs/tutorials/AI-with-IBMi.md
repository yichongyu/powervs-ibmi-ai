# Building Agentic AI with IBM i Data
## Table of Contents

1. [Overview](#1-overview)
   - 1.1 [What You'll Learn](#11-what-youll-learn)
   - 1.2 [Architecture Overview](#12-architecture-overview)
   - 1.3 [Prerequisites](#13-prerequisites)
   - 1.4 [Use Cases](#14-use-cases)

2. [PowerVS Setup](#2-powervs-setup)
   - 2.1 [Provision IBM i Environment via Deployable Architecture (DA)](#21-provision-ibm-i-environment-via-deployable-architecture-da)
   - 2.2 [Post DA Setup for IBM i](#22-post-da-setup-for-ibm-i)
   - 2.3 [Quick Test on Jump Server](#23-quick-test-on-jump-server)

3. [Satellite Connector Setup](#3-satellite-connector-setup)
   - 3.1 [Create Satellite Connector](#31-create-satellite-connector)
   - 3.2 [Set Up Satellite Connector Agent](#32-set-up-satellite-connector-agent)
   - 3.3 [Configure Connector User Endpoint](#33-configure-connector-user-endpoint)
   - 3.4 [Test Satellite Connector Connectivity](#34-test-satellite-connector-connectivity)

4. [MCP Server Deployment](#4-mcp-server-deployment)
   - 4.1 [Overview](#41-overview)
   - 4.2 [Deploy MCP Server to IBM Cloud Code Engine](#42-deploy-mcp-server-to-ibm-cloud-code-engine)

5. [Agent Deployment](#5-agent-deployment)
   - 5.1 [Overview](#51-overview)
   - 5.2 [Prerequisites](#52-prerequisites)
   - 5.3 [Deploy watsonx Orchestrate SaaS Instance](#53-deploy-watsonx-orchestrate-saas-instance)
   - 5.4 [Create an AI Agent](#54-create-an-ai-agent)
   - 5.5 [Test Your Agent](#55-test-your-agent)
   - 5.6 [Troubleshooting](#56-troubleshooting)
   - 5.7 [Next Steps](#57-next-steps)

6. [Conclusion](#6-conclusion)
   - 6.1 [What You Built](#61-what-you-built)
   - 6.2 [Key Benefits](#62-key-benefits)
   - 6.3 [Production Readiness](#63-production-readiness)

7. [Additional Resources](#7-additional-resources)

---


## 1. Overview

This tutorial demonstrates how to leverage data residing on IBM i systems to build intelligent agentic AI solutions that can drive actionable insights for your business. By combining the robust data management capabilities of IBM i with modern AI technologies, you can create autonomous agents that interact with your enterprise data to answer questions, automate workflows, and provide intelligent recommendations.

### 1.1 What You'll Learn

In this tutorial, you will:
- Provision and configure an IBM i LPAR on IBM Power Virtual Server (PowerVS) using Deployable Architecture
- Establish secure connectivity between IBM Cloud SaaS services and your PowerVS environment using Satellite Connector
- Deploy Model Context Protocol (MCP) servers to IBM Code Engine that provide AI agents with access to IBM i data
- Build and deploy an intelligent agent in watsonx Orchestrate that can interact with your IBM i data

### 1.2 Architecture Overview

The solution architecture consists of several key components:

1. **IBM i on PowerVS**: Your enterprise data source running on IBM Power Virtual Server
2. **Satellite Connector**: Provides secure, bidirectional connectivity between IBM Cloud SaaS services and your on-premises or PowerVS resources
3. **MCP Servers on Code Engine**: Serverless microservices that expose IBM i data and operations to AI agents through standardized protocols
4. **watsonx Orchestrate**: The AI orchestration platform where you build, deploy, and manage your agentic AI solutions

![Agentic AI with IBM i demo architecture](../images/ibmi/AI-with-IBMi.svg){: caption="Agentic AI with IBM i demo architecture" caption-side="bottom"}

### 1.3 Prerequisites

Before starting this tutorial, ensure you have:
- An IBM Cloud account with appropriate permissions to deploy the [PowerVS Quickstart Deployable Architecture](https://cloud.ibm.com/docs/powervs-vpc?topic=powervs-vpc-deploy-arch-ibm-pvs-inf-standard-plus-vsi), which includes Power Virtual Server, VPC, and other cloud resources
- Familiarity with basic IBM i concepts and operations
- Understanding of REST APIs and cloud-native application concepts

### 1.4 Use Cases

This architecture enables various AI-driven use cases, including:
- Intelligent data querying and reporting from IBM i databases
- Automated business process workflows that interact with IBM i applications
- Predictive analytics and insights based on historical IBM i data
- Natural language interfaces for IBM i system operations

Let's begin by setting up the foundational infrastructure.

---

## 2. PowerVS Setup

### 2.1 Provision IBM i Environment via Deployable Architecture (DA)

In this section, we'll deploy the IBM PowerVS infrastructure using the [PowerVS Quickstart Deployable Architecture](https://cloud.ibm.com/docs/powervs-vpc?topic=powervs-vpc-deploy-arch-ibm-pvs-inf-standard-plus-vsi). This deployable architecture automates the provisioning of a complete PowerVS environment including VPC networking, jump server, and IBM i LPAR.

#### 2.1.1 Prerequisites

Before deploying the Quickstart DA, ensure you have:
- An IBM Cloud account with appropriate IAM permissions
- A valid IBM Cloud API key (follow [this guide](https://cloud.ibm.com/docs/iam?topic=iam-userapikey&interface=ui) if you need to create one)
- An IBM Cloud resource group (follow [this guide](https://cloud.ibm.com/docs/account?topic=account-rgs&interface=ui) if you need to create one)
- An SSH key pair for secure access to the jump server and network server (follow [this guide](https://cloud.ibm.com/docs/vpc?topic=vpc-ssh-keys&interface=ui) if you need to create one)

**Note:** The Deployable Architecture uses default network configurations, so you don't need to specify custom IP ranges or subnets unless you have specific networking requirements.

#### 2.1.2 Deployment Steps

a. **Access the Deployable Architecture**
   - Log in to [**IBM Cloud**](https://cloud.ibm.com/) console , click **Catalog** (A), search for **Power Virtual Server** (B), and click **Power Virtual Server with VPC landing zone** (C) in the search results.
   ![IBM Cloud Catalog](../images/ibmi/DA-1-catalog.png){: caption="IBM Cloud Catalog" caption-side="bottom"}
   - Click **Create project** (A), enter **name** of the project (B), select **region** (C) and **resource group** (D), and click **Create** (E)
   ![PowerVS DA project](../images/ibmi/DA-2-project-create.png){: caption="PowerVS DA project" caption-side="bottom"}
   - Click Configure and deploy (A)
   ![PowerVS DA project config](../images/ibmi/DA-2-project-config.png){: caption="PowerVS DA project config" caption-side="bottom"}

b. **Configure Required Parameters**
   
   The Quickstart DA requires several key configuration parameters:
   
   - Enter **name** (A) of the config and click **Next** (B)
   ![PowerVS DA config name](../images/ibmi/DA-3-param-1.png){: caption="PowerVS DA config name" caption-side="bottom"}
   - Enter **API key** (A), and click **Next** (B)
   ![PowerVS DA API key](../images/ibmi/DA-3-param-2.png){: caption="PowerVS DA API key" caption-side="bottom"}
   - Provide the following information in the **Inputs** section:
      - Enable **Optional inputs** (A)
      - Provide a short **prefix** (B)
      - Select the **resource group** (C)
      - Select the **PowerVS zone** (D)
      - Select the **tshirt size** for the IBM i LPAR (E)
      - Provide **SSH public key** (F)
      - Provide **SSH private key** (G)
      - Provide **ansible password** (H) between 15-100 characters. Click the **i** icon to view the detailed requirements.
   ![PowerVS DA Inputs](../images/ibmi/DA-3-param-3.png){: caption="PowerVS DA Inputs" caption-side="bottom"}
   - Under **Optioinal inputs** section, disable **SCC WP** (A) which requires extra IAM permissions and not needed for this demo, click **Done** (B), and click **Save** (C)
   ![PowerVS DA Optional Inputs](../images/ibmi/DA-3-param-4.png){: caption="PowerVS DA Optional Inputs" caption-side="bottom"}


c. **Validate and deploy**
   - Review all configuration parameters and click **Validate and deploy**
   ![PowerVS DA validate and deploy](../images/ibmi/DA-4-deploy.png){: caption="PowerVS DA validate and deploy" caption-side="bottom"}
   - If everything goes well, you should see Deployment successful screen.
   ![PowerVS DA deploy result](../images/ibmi/DA-4-deploy-result.png){: caption="PowerVS DA deploy result" caption-side="bottom"}


d. **Verify Deployment**
   
   Once deployment completes successfully, the following resources will be created:
   - **VPC Infrastructure**: VPC with appropriate subnets and security groups
   - **Jump Server VSI**: A virtual server instance in the VPC for secure access to the PowerVS environment
   - **Network Server VSI**: A virtual server instance that facilitates network connectivity between VPC and PowerVS
   - **PowerVS Workspace**: The PowerVS workspace containing your IBM i LPAR
   - **IBM i LPAR**: The IBM i logical partition with configured storage
   - **Network Connectivity**: Secure connection between VPC and PowerVS environments

#### 2.1.3 Post-Deployment Information

After successful deployment, you need to record important connection details from the Deployable Architecture output:

a. **Access the Output Tab**
   - If you are not on the project configuration page already, click **naviagation menu** (A), and click **Projects** (B)
   ![PowerVS DA projects](../images/ibmi/DA-5-output-project.png){: caption="PowerVS DA projects" caption-side="bottom"}
   - Click the **project name** (A)
   ![PowerVS DA project name](../images/ibmi/DA-5-output-project-name.png){: caption="PowerVS DA project name" caption-side="bottom"}
   - Click the **Configurations** tab (A), and click **configuration name** (B)
   ![PowerVS DA project configuration](../images/ibmi/DA-5-output-config-tab.png){: caption="PowerVS DA project configuration" caption-side="bottom"}   


b. **Record the Following Information**
   - Click on the **Outputs** tab (A) and make note of these critical IP addresses - you'll need them for subsequent configuration steps:
      - **Jump Server IP** (access_host_or_ip (B)): The public IP address for accessing the jump server from the internet
      - **DNS host** (dns_host_or_ip (C)): The private IP address for accessing the DNS server from VSIs
      - **IBM i LPAR IP** (powervs_instance_management_ip (D): The private IP address of your IBM i LPAR     
      - **prefix** (prefix (E)): The prefix for the IBM Cloud resources
      - **Proxy host and port** (proxy_host_or_ip_port (F) ): The private IP and port of the network proxy server VSI
   - For example, in my case, I made note of the following information:
     - access_host_or_ip=52.116.204.232
     - dns_host_or_ip=10.30.40.4
     - powervs_instance_management_ip=10.51.0.37
     - proxy_host_or_ip_port=10.30.40.4:3128
     - prefix=yy0513 

   - These IP addresses will be used to:
      - SSH into the jump server for administrative access
      - Configure network routing and connectivity
      - Access and manage your IBM i system
      - Set up Satellite Connector in later steps

   ![PowerVS DA project outputs](../images/ibmi/DA-5-output-info.png){: caption="PowerVS DA project outputs" caption-side="bottom"}   


### 2.2 Post DA Setup for IBM i

After successfully deploying the PowerVS infrastructure, you need to configure the IBM i LPAR and set up secure SSH access from your local machine. This section covers the essential post-deployment configuration steps.

#### 2.2.1 Setup on IBM i LPAR

Once the IBM i LPAR is provisioned, perform the following configuration tasks to prepare it for the AI integration workflow. Refer to the [Configuring your IBM i VSI](https://cloud.ibm.com/docs/power-iaas?topic=power-iaas-configuring-ibmi) documentation for detailed instructions.

##### 2.2.1.1 Access IBM i Console and Change Default Password

The Deployable Architecture provisions IBM i with default credentials that must be changed for security.

a. **Access the VSI Console**
   - Click **navigation menu** (A) and click **Resource list** (B)
   ![PowerVS DA resources](../images/ibmi/DA-6-post-menu.png){: caption="PowerVS DA resources" caption-side="bottom"}  
   - Enter **prefix** (A), find **Virtual Machine for Power Virtual Server** entry (B), and click on the **name** of the LPAR (C)
   ![PowerVS DA IBM i LPAR](../images/ibmi/DA-6-post-ibmi-lpar.png){: caption="PowerVS DA IBM i LPAR" caption-side="bottom"}    
   - Click **menus** (A) and **Open console** (B). Click on **Open console** on the popup window.
   ![PowerVS DA IBM i LPAR open console](../images/ibmi/DA-6-post-ibmi-open-console.png){: caption="PowerVS DA IBM i LPAR open console" caption-side="bottom"}    


b. **Change the DST Password**
   
   When the VSI console loads, you'll see the **Dedicated Service Tools (DST) Sign On** screen:
   
   - Click user field and type `QSECOFR` (A). Press tab and the cursor should jump to password field (B), enter the default password `QSECOFR` and press **PF5** (C) at the bottom of the console window to open the change password screen
   ![IBM i DST Sign On](../images/ibmi/DA-7-post-DST-change-pwd.png){: caption="IBM i DST Sign On" caption-side="bottom"}    
   - Enter **Current password** (A), use TAB to move to the **New password** field (B) and enter a new password of at least 15 characters (no blanks), use TAB to move to the **New password (to verify)** field (C) and enter the same password, press Enter to continue.
   ![IBM i change password](../images/ibmi/DA-7-post-DST-change-pwd-2.png){: caption="IBM i change password" caption-side="bottom"}   
   - Log in with the user `QSECOFR` and the new password you just set. Press Enter to continue.
   - The **IPL or Install the System** screen is shown

   **Note:** For detailed password requirements, see [Changing the DST password](https://cloud.ibm.com/docs/power-iaas?topic=power-iaas-configuring-ibmi#first-boot-change-dst-password).

c. **Complete Initial Program Load (IPL)**
   
   - Enter 1 (A) to **Perform an IPL** (default option). Press ENTER to continue.
   ![IBM i IPL](../images/ibmi/DA-7-post-DST-IPL1.png){: caption="IBM i IPL" caption-side="bottom"}
   
   - **IMPORTANT: Wait for the IPL to fully complete** - The IPL process may take some time. The system will run cloud-init configuration in the background, which includes network interface setup. You can monitor progress on the **Current step / total** field.
   
   - **Do not interrupt the IPL process or sign on too early** - If you log in before the IPL and cloud-init processes complete, the network interfaces may not be configured properly.
   
   - **Be patient** - Wait until you see the sign-on screen appear, indicating the IPL and cloud-init processes have completed.

d. **Change the QSECOFR User Password**
   
   - After the system completes cloud-init configuration, the user sign on screen shows. Login with user `QSECOFR`, and default password is `QSECOFR`.
   ![IBM i user login](../images/ibmi/DA-7-post-user-login.png){: caption="IBM i user login" caption-side="bottom"}   
   
   - Change the `QSECOFR` user password (default password is `QSECOFR`) to a new one.
   ![IBM i user change password](../images/ibmi/DA-7-post-user-change-pwd.png){: caption="IBM i user change password" caption-side="bottom"}   

   **Important:** The DST `QSECOFR` password requires at least 15 characters. The regular user profile `QSECOFR` password may have different requirements depending on your system's password policy (typically 8-128 characters).

e. **Accept Software Agreements**
   
   - After login, the **Work with Software Agreements** screen appears. Type option `5` to display the license, `PF15` button on the bottom to accept the license (You may need to click `NextPad` on the bottom to get to `PF15`). Press `Enter` to confirm.
   ![IBM i accept license](../images/ibmi/DA-7-post-accept-license.png){: caption="IBM i accept license" caption-side="bottom"}
   - Review and accept all the Software Agreements. You should see `Yes` for all accepted agreements. Make sure to page down to accept all the agreements. The status column should show `Yes` to all the Softwares. Press `PF3` to exit.
   ![IBM i accept license](../images/ibmi/DA-7-post-license-accepted.png){: caption="IBM i accept license" caption-side="bottom"}

   **Tip**: To navigate through the license agreements:
   - **On Mac**: Use **Fn + Down Arrow** for Page Down and **Fn + Up Arrow** for Page Up
   - **On Windows**: Use **Page Down** and **Page Up** keys directly


##### 2.2.1.2 Enable SSH Access

SSH access is essential for remote management and automation. By default, SSH may not be enabled on newly provisioned IBM i systems. SSHD requires TCP/IP to be active first.

a. **Verify Network Interfaces and Configure DNS**
   
   Before enabling SSH, verify that network interfaces are properly configured and set up DNS:
   ```text
   CFGTCP
   ```
   
   ![IBM i config TCP/IP](../images/ibmi/ibmi-cfgtcp.png){: caption="IBM i config TCP/IP" caption-side="bottom"}

   - Select option **1** (Work with TCP/IP interfaces)

   ![IBM i config TCP/IP option 1](../images/ibmi/ibmi-cfgtcp-o1.png){: caption="IBM i config TCP/IP option 1" caption-side="bottom"}

   - Check if you see your IBM i LPAR IP address (e.g., `10.51.0.47`) in the list
   
   ![IBM i TCP/IP interface](../images/ibmi/ibmi-cfgtcp-o1-tcpip-interface.png){: caption="IBM i TCP/IP interface" caption-side="bottom"}

   **If you only see `127.0.0.1` (loopback):**
   - This indicates the network was not set up correctly during deployment
   - Rather than manually fixing the configuration for the tutorial, it may be easier to undeploy the Deployable Architecture and deploy it again, ensuring you wait for the IPL to fully complete before logging in
   - Press **F3** to return to the main [`CFGTCP`](tutorials/AI-with-IBMi.md:221) menu
   
   **If you see multiple interfaces including your LPAR IP:**
   - The network is properly configured, continue with DNS configuration
   - Press **F3** to return to the main CFGTCP menu
   - Select option **12** (Change TCP/IP domain information)
   - Verify the DNS configuration:
     - **Host name**: Should be set to your IBM i system hostname
     - **Domain name**: Should be set (e.g., `cloud.ibm.com`)
     - **Domain name server**: Cloud-init should have already configured IBM Cloud DNS servers (`161.26.0.10` and `161.26.0.11`)
     - **Optional**: You can add your private DNS server IP from the DA outputs (e.g., `10.30.40.4`) as an additional name server for internal hostname resolution
   - If you need to make changes, update the fields and press **Enter** to save
   - Press **F3** to exit CFGTCP
   
   **Note:** Cloud-init typically configures DNS automatically. You only need to add your private DNS server if you require internal hostname resolution within your PowerVS environment.

   ![IBM i DNS](../images/ibmi/ibmi-dns.png){: caption="IBM i DNS" caption-side="bottom"}


b. **Start SSHD**
   
   Start SSHD with:
   ```text
   STRTCPSVR SERVER(*SSHD)
   ```
   ![IBM i SSHD](../images/ibmi/ibmi-sshd.png){: caption="IBM i SSHD" caption-side="bottom"}
   
   If you receive a message indicating TCP/IP is not active, start TCP/IP first:
   ```text
   STRTCP
   ```
   
   Then run [`STRTCPSVR SERVER(*SSHD)`](tutorials/AI-with-IBMi.md:235) again.



c. **Configure SSH to Start Automatically** (Recommended)
   
   To ensure SSH starts after system restart:
   ```text
   CHGTCPSVR SVRSPCVAL(*SSHD) AUTOSTART(*YES)
   ```
   
   Note that this auto-start setting depends on TCP/IP being started during system startup.

   ![IBM i DNS autostart](../images/ibmi/ibmi-sshd-autostart.png){: caption="IBM i DNS autostart" caption-side="bottom"}



##### 2.2.1.3 Set Up Sample Database

The IBM i sample database provides realistic data for testing and demonstrating AI capabilities with the MCP server.

a. **Create the SQL Sample Schema**
   
   From an IBM i command line or SQL interface, execute:
   ```text
   STRSQL
   ```
   ![IBM i start SQL](../images/ibmi/ibmi-start-sql.png){: caption="IBM i start SQL" caption-side="bottom"}

   Enter the following command, and wait till `CALL statement complete.` shows up.
   ```sql
   CALL QSYS.CREATE_SQL_SAMPLE('SAMPLE')
   ```
   
   This creates a schema named `SAMPLE` with multiple tables including:
   - `EMPLOYEE` - Employee information
   - `DEPARTMENT` - Department details
   - `PROJECT` - Project data
   - `SALES` - Sales transactions
   - `CUSTOMER` - Customer records
   - `ORDERS` - Order information

   ![IBM i create sample database](../images/ibmi/ibmi-sample-db-setup.png){: caption="IBM i create sample database" caption-side="bottom"}



b. **Verify Sample Data Creation**
   
   Confirm the sample data was created successfully:
   ```sql
   SELECT * FROM SAMPLE.EMPLOYEE FETCH FIRST 5 ROWS ONLY
   ```
   
   ![IBM i query sample database](../images/ibmi/ibmi-sample-db-query.png){: caption="IBM i query sample database" caption-side="bottom"}

   You should see the following output:

   ![IBM i sample database query result](../images/ibmi/ibmi-sample-db-query-result.png){: caption="IBM i  sample database query result" caption-side="bottom"}

   You can also execute the following statement to list all tables in the SAMPLE schema:
   ```sql
   SELECT TABLE_NAME FROM QSYS2.SYSTABLES WHERE TABLE_SCHEMA = 'SAMPLE' ORDER BY TABLE_NAME
   ```

   ![IBM i sample database list tables](../images/ibmi/ibmi-sample-db-list-tables.png){: caption="IBM i sample database list tables" caption-side="bottom"}


##### 2.2.1.4 Create Test User

Creating a dedicated test user is recommended for SSH access and testing purposes, rather than using the `QSECOFR` administrative account for day-to-day operations. This follows security best practices by limiting the use of privileged accounts.

a. **Create User Profile**
   
   From the IBM i command line, create a new user profile with appropriate permissions:
   ```text
   CRTUSRPRF USRPRF(TESTER) PASSWORD(mynewsecretpwds) USRCLS(*SECOFR) HOMEDIR('/home/TESTER')
   ```
   
   This command creates a user named `TESTER` with:
   - A secure password (replace `mynewsecretpwds` with your own secure password of at least 8 characters)
   - Security officer class privileges (`*SECOFR`) for administrative tasks
   - A home directory path set to `/home/TESTER` (note: this only sets the path; the directory must be created separately in the next step)
   
   **Note:** Password requirements may vary based on your system's password policy. The example password `mynewsecretpwds` is 15 characters, but shorter passwords (typically 8+ characters) may also work depending on your configuration.

   ![IBM i create user](../images/ibmi/ibmi-user-create.png){: caption="IBM i create user" caption-side="bottom"}

b. **Create Home Directory**
   
   Create the home directory for the new user:
   ```text
   MKDIR DIR('/home/TESTER')
   ```
   
   ![IBM i create directory](../images/ibmi/ibmi-dir-create.png){: caption="IBM i create directory" caption-side="bottom"}

c. **Set Directory Ownership**
   
   Change the ownership of the home directory to the new user:
   ```text
   CHGOWN OBJ('/home/TESTER') NEWOWN(TESTER)
   ```
   
   ![IBM i directory change owner](../images/ibmi/ibmi-dir-change-owner.png){: caption="IBM i directory change owner" caption-side="bottom"}

d. **Grant Database Access**
   
   Grant the test user access to the SAMPLE schema. From the IBM i command line:
   ```text
   STRSQL
   ```
   
   Then execute:
   ```sql
   GRANT ALL ON SCHEMA SAMPLE TO TESTER
   ```
   
   Press `F3` to exit SQL.
   
   **Optional - Grant Full Library Access:** If you need to grant access to all objects in the SAMPLE library (not just the schema), you can use:
   ```text
   GRTOBJAUT OBJ(SAMPLE) OBJTYPE(*LIB) USER(TESTER) AUT(*ALL)
   ```
   
   This grants broader permissions to the entire SAMPLE library, but is not required for this tutorial.

   ![IBM i directory change owner](../images/ibmi/ibmi-user-grant-permission.png){: caption="IBM i directory change owner" caption-side="bottom"}

#### 2.2.2 Setup on Local Machine for SSH

Configure SSH on your local machine for seamless access to the IBM i LPAR through the jump server.

**Note:** The following instructions are for macOS/Linux. For Windows-specific instructions, please refer to [Access remote server via jump server from Windows](Access%20remote%20server%20via%20jump%20server%20from%20Windows.md).

##### 2.2.2.1 Configure SSH Config File

Create or edit your SSH configuration file to simplify access.

a. **Edit SSH Config**
   
   On your local machine (macOS/Linux), open the SSH config file (`~/.ssh/config`) with your preferred text editor. For example:
   ```bash
   nano ~/.ssh/config
   # or
   vim ~/.ssh/config
   # or
   open -e ~/.ssh/config  # Opens in TextEdit on macOS
   ```

b. **Add Configuration Entries**
   
   Replace placeholders with your actual values from the DA outputs:
   ```text
   # Jump Server (Bastion Host)
   Host powervs-jump
       HostName <access_host_or_ip>
       User root
       IdentityFile ~/.ssh/<your_private_key>
       ServerAliveInterval 60
       ServerAliveCountMax 3
   
   # IBM i LPAR with TESTER user (via Jump Server)
   Host ibmi-lpar
       HostName <powervs_instance_management_ip>
       User TESTER
       ProxyJump powervs-jump
       IdentityFile ~/.ssh/<your_private_key>
       ServerAliveInterval 60
       ServerAliveCountMax 3
   ```

c. **Set Proper Permissions**
   ```bash
   chmod 600 ~/.ssh/config
   chmod 600 ~/.ssh/<your_private_key>
   ```

##### 2.2.2.2 Test SSH Connections

Verify your SSH configuration works correctly.

a. **Test Jump Server Connection**
   
   From your local machine, connect to the jump server:
   ```bash
   ssh powervs-jump
   ```
   
   You should connect without specifying the full hostname or key path.

   ![IBM i ssh to jump server](../images/ibmi/ibmi-ssh-jump-server.png){: caption="IBM i ssh to jump server" caption-side="bottom"}
   
   Exit from the jump server to return to your local machine:
   ```bash
   exit
   ```

b. **Test IBM i LPAR Connection**
   
   From your local machine, connect to IBM i LPAR with the TESTER user:
   ```bash
   ssh ibmi-lpar
   ```
   
   This automatically proxies through the jump server and connects directly to IBM i.

   ![SSH to IBM i LPAR](../images/ibmi/ibmi-ssh.png){: caption="SSH to IBM i LPAR" caption-side="bottom"}

   
   Exit from IBM i to return to your local machine:
   ```bash
   exit
   ```

##### 2.2.2.3 Troubleshooting SSH Issues

If you encounter connection problems:

- **Connection Timeout**: Verify security group rules allow SSH (port 22) from your IP address
- **Permission Denied**: Ensure your SSH key matches the one specified during DA deployment
- **Host Key Verification Failed**: Remove old host keys with `ssh-keygen -R <hostname>`
- **Proxy Jump Fails**: Verify the jump server can reach the IBM i LPAR's private IP

Use verbose mode for debugging:
```bash
ssh -v ibmi-lpar
```

##### 2.2.2.4 Install and Configure Mapepire Server

Mapepire is a modern database access server for IBM i that provides secure, efficient connectivity to IBM i databases. For more information, visit the [official Mapepire documentation](https://mapepire-ibmi.github.io/) and the [IBM AI with IBM i Guide](https://ibm.github.io/AI-IBMi-guide/journeys/agentic/). In this tutorial, we'll use it to enable the MCP server to query IBM i data. Install it via SSH session.

a. **Connect to IBM i via SSH**
   
   From your local machine, connect to IBM i using the TESTER user:
   ```bash
   ssh ibmi-lpar
   ```

b. **Configure Environment Variables**
   
   Set up PATH for open source tools and TERM for proper terminal handling:
   ```bash
   PATH=/QOpenSys/pkgs/bin:$PATH
   export PATH
   TERM=xterm
   export TERM
   ```
   
   Verify the settings:
   ```bash
   echo $PATH
   echo $TERM
   ```
   
   To make these permanent, create or update your `.profile`:
   ```bash
   touch $HOME/.profile
   echo 'PATH=/QOpenSys/pkgs/bin:$PATH' >> $HOME/.profile
   echo 'export PATH' >> $HOME/.profile
   echo 'TERM=xterm' >> $HOME/.profile
   echo 'export TERM' >> $HOME/.profile
   ```

c. **Configure DNS for PASE Environment**
   
   The PASE environment (where yum and other open source tools run) uses `/QOpenSys/etc/resolv.conf` for DNS resolution.
   
   Add IBM Cloud DNS servers:
   ```bash
   echo 'nameserver 161.26.0.10' >> /QOpenSys/etc/resolv.conf
   echo 'nameserver 161.26.0.11' >> /QOpenSys/etc/resolv.conf
   ```

d. **Configure Proxy for External Access**
   
   The IBM i LPAR in PowerVS typically requires a proxy server to access external resources. Use the proxy server IP and port from your DA outputs (e.g., `10.30.40.4:3128`).
   
   Set proxy environment variables for the current session:
   ```bash
   http_proxy=http://10.30.40.4:3128
   https_proxy=http://10.30.40.4:3128
   export http_proxy https_proxy
   ```
   
   To make this permanent, add to your `.profile`:
   ```bash
   echo 'http_proxy=http://10.30.40.4:3128' >> $HOME/.profile
   echo 'https_proxy=http://10.30.40.4:3128' >> $HOME/.profile
   echo 'export http_proxy https_proxy' >> $HOME/.profile
   ```
   
   Your $HOME/.profile should have these entries:
   ![IBM i profile](../images/ibmi/ibmi-profile.png){: caption="IBM i profile" caption-side="bottom"}


   Test connectivity through the proxy:
   ```bash
   curl -I https://public.dhe.ibm.com
   ```

   ![IBM i connectivity test](../images/ibmi/ibmi-connectivity-test.png){: caption="IBM i connectivity test" caption-side="bottom"}


e. **Install Mapepire Server and Service Commander**
   
   Install Mapepire server and Service Commander using yum (this also installs Node.js and all required dependencies):
   ```bash
   yum install mapepire-server service-commander
   ```
   
   Service Commander is a tool for managing services on IBM i, similar to systemd on Linux.

f. **Start Mapepire Server as a Service**
   
   Start the Mapepire server using Service Commander:
   ```bash
   sc start mapepire
   ```
   
   Verify the service is running:
   ```bash
   sc status mapepire
   ```
   ![IBM i Mapepire status](../images/ibmi/ibmi-mapepire-status.png){: caption="IBM i Mapepire status" caption-side="bottom"}

   The Mapepire server will now run as a managed service and will automatically restart if it crashes.
   
   **Optional - Configure Mapepire:** By default, Mapepire runs with standard settings. If you need to customize the configuration (port, TLS, authentication), you can create a configuration file at `/QOpenSys/etc/mapepire/mapepire.json`. Refer to the [Mapepire documentation](https://mapepire-ibmi.github.io/) for configuration options.
   
   **Additional Service Commands:**
   ```bash
   # Stop the service
   sc stop mapepire
   
   # View service logs
   sc logs mapepire
   ```
   
   **Note:** The Mapepire server is now running on the IBM i LPAR and will be accessible to the MCP server through the Satellite Connector in later steps.

### 2.3 Quick Test on Jump Server

Before proceeding with the Satellite Connector setup, you can verify that Mapepire is working correctly by testing connectivity from the jump server.

#### 2.3.1 Prerequisites

The Mapepire Python client requires Python 3.10 or higher. The jump server comes with Python 3.9.21, so you'll need to install a newer Python version. Python 3.12 is available in the system repository.

#### 2.3.2 Install Python 3.12

SSH into the jump server:
```bash
ssh powervs-jump
```

Check the current Python version:
```bash
python3 --version
```

Install Python 3.12 from the system repository:
```bash
sudo yum install -y python3.12 python3.12-pip
```

Verify the installation:
```bash
python3.12 --version
```

#### 2.3.3 Create Test Directory and Files

Create a test directory:
```bash
mkdir -p ~/mapepire-test
cd ~/mapepire-test
```

Create a virtual environment using Python 3.12:
```bash
python3.12 -m venv venv
source venv/bin/activate
```

Install the Mapepire Python client:
```bash
pip install mapepire-python
```

#### 2.3.4 Create Configuration File

Create a `mapepire.ini` file with your IBM i connection details:
```bash
cat > mapepire.ini << 'EOF'
[mapepire]
host = <powervs-IP>
port = 8076
user = <powervs-user>
password = <powervs-password>
EOF
```

Replace the placeholders:
- `<powervs-IP>`: Your IBM i LPAR IP address (e.g., `10.51.0.37`)
- `<powervs-user>`: Your IBM i user (e.g., `TESTER`)
- `<powervs-password>`: Your IBM i user password

#### 2.3.5 Create Test Script

Create a `mapepire-test.py` file:
```bash
cat > mapepire-test.py << 'EOF'
from mapepire_python.client.sql_job import SQLJob

with SQLJob("./mapepire.ini", section="mapepire") as sql_job:
    with sql_job.query("select * from sample.employee") as query:
        result = query.run(rows_to_fetch=1)
        print(result['data'])
EOF
```

#### 2.3.6 Run the Test

Execute the test script:
```bash
python mapepire-test.py
```

**Note:** Once the virtual environment is activated, `python` will automatically use Python 3.12.

If successful, you should see employee data from the SAMPLE.EMPLOYEE table printed to the console. This confirms that:
- Mapepire server is running on IBM i
- Network connectivity between the jump server and IBM i is working
- Database access is properly configured

![Jump server test result](../images/ibmi/ibmi-jump-server-test.png){: caption="Jump server test result" caption-side="bottom"}


**Troubleshooting:**
- If you get a connection timeout, verify that the Mapepire service is running on IBM i: `sc status mapepire`
- If you get authentication errors, verify your IBM i credentials
- If you get "table not found" errors, ensure the SAMPLE schema was created in the earlier steps

---

## 3. Satellite Connector Setup

IBM Satellite Connector provides secure, bidirectional connectivity between IBM Cloud SaaS services and your on-premises or PowerVS resources. In this section, you'll create a Satellite Connector, deploy the connector agent on the jump server, and configure endpoints to enable communication between watsonx Orchestrate and your IBM i LPAR.

For more information, refer to the [IBM Satellite Connector Documentation](https://cloud.ibm.com/docs/satellite?topic=satellite-understand-connectors).

### 3.1 Create Satellite Connector

a. **Access Satellite Connector Service**
   
   - Log in to [IBM Cloud console](https://cloud.ibm.com/)
   - Click **navigation menu** (A)
   - Hover over **Satellite** (B)
   - Click **Connectors** (C)

   ![Satellite Connector navigation](../images/ibmi/sc-navigation.png){: caption="Satellite Connector navigation" caption-side="bottom"}



b. **Create New Connector**
   
   - Click **Create connector**

       ![Create Satellite Connector](../images/ibmi/sc-create.png){: caption="Create Satellite Connector" caption-side="bottom"}

   - Provide the following information:
     - **Connector name** (A): Enter a descriptive name (e.g., `powervs-ibmi-connector`)
     - **Tags** (optional)(B): Add tags for organization (e.g., `ibmi`, `powervs`)
     - **Resource group** (C): Select your resource group
     - **Managed from location** (D): Select the region closest to your PowerVS environment (e.g., `Dallas`)
   - Click **Create connector** (E)

      ![Create Satellite Connector](../images/ibmi/sc-create-2.png){: caption="Create Satellite Connector" caption-side="bottom"}


c. **Record Connector ID**
   
   Once the connector is created, record the connector ID from the connector details page. You'll need this for configuring the agent.
   
   ```bash
   SATELLITE_CONNECTOR_ID=<your_connector_id>
   ```

   ![Satellite Connector ID](../images/ibmi/sc-id.png){: caption="Satellite Connector ID" caption-side="bottom"}



### 3.2 Set Up Satellite Connector Agent

The Satellite Connector agent establishes the secure tunnel between IBM Cloud SaaS services and your private workloads. In this tutorial, you'll deploy the agent on the Linux jump server using Podman containers.

**Note:** The agent can also be deployed on Linux on PowerVS instances. Refer to the [IBM Cloud documentation](https://cloud.ibm.com/docs/satellite?topic=satellite-run-agent-locally) for alternative deployment options.

#### 3.2.1 Connect to Jump Server

From your local machine, SSH into the jump server:
```bash
ssh powervs-jump
```

#### 3.2.2 Install IBM Cloud CLI

Install the IBM Cloud CLI on the jump server:
```bash
curl -fsSL https://clis.cloud.ibm.com/install/linux | sh
```

Install the Container Registry plugin:
```bash
ibmcloud plugin install cr
```

![Jump server IBM Cloud CLI](../images/ibmi/jump-server-ibmcloud-cli.png){: caption="Jump server IBM Cloud CLI" caption-side="bottom"}


#### 3.2.3 Install Podman

Install Podman for running containers:
```bash
sudo dnf install podman -y
```

#### 3.2.4 Configure IBM Cloud CLI

Log in to IBM Cloud (replace with your API key):
```bash
API_KEY=<your_api_key>
ibmcloud login --apikey $API_KEY
```

Select your region when prompted.

Set the target resource group:
```bash
ibmcloud target -g <your_resource_group>
```

Set the container registry region to the global hostname:
```bash
ibmcloud cr region-set icr.io
```

Log in to the container registry:
```bash
ibmcloud cr login --client podman
```

![Jump server IBM Cloud Podman](../images/ibmi/jump-server-ibmcloud-podman.png){: caption="Jump server IBM Cloud Podman" caption-side="bottom"}



#### 3.2.5 Pull Connector Agent Image

Check available agent images:
```bash
ibmcloud cr images --include-ibm | grep connector-agent
```

The agent is available for multiple platforms (amd64, arm64, ppc64le, s390x).

Pull the latest agent image:
```bash
podman pull icr.io/ibm/satellite-connector/satellite-connector-agent:latest
```

![Jump server install agent](../images/ibmi/jump-server-install-agent.png){: caption="Jump server install agent" caption-side="bottom"}



#### 3.2.6 Configure Agent Environment

Create a directory for agent configuration files:
```bash
mkdir -p ~/agent/env-files
cd ~/agent/env-files
```

Create an API key file:
```bash
echo $API_KEY > apikey
```

Create the agent configuration file `env.txt`:
```bash
cat > env.txt << EOF
SATELLITE_CONNECTOR_ID=<your_connector_id>
SATELLITE_CONNECTOR_IAM_APIKEY=/agent-env-files/apikey
SATELLITE_CONNECTOR_TAGS=powervs-ibmi
SATELLITE_CONNECTOR_DIRECT_LINK_INGRESS=d-01-ws.private.us-south.link.satellite.cloud.ibm.com
EOF
```

Replace `<your_connector_id>` with your actual connector ID.

**Note:** The `SATELLITE_CONNECTOR_DIRECT_LINK_INGRESS` setting uses IBM's internal private network. The format is `d-{nn}-ws.private.{region}.link.satellite.cloud.ibm.com`. Update the region if your connector is not in `us-south`:
- **us-south**: `d-01-ws.private.us-south.link.satellite.cloud.ibm.com`
- **us-east**: `d-01-ws.private.us-east.link.satellite.cloud.ibm.com`
- **eu-de**: `d-01-ws.private.eu-de.link.satellite.cloud.ibm.com`

For more information, see [Satellite Connector Direct Link documentation](https://cloud.ibm.com/docs/satellite?topic=satellite-direct-link-vpe).

#### 3.2.7 Run the Agent

Start the connector agent:
```bash
podman run -d --env-file ~/agent/env-files/env.txt -v ~/agent/env-files:/agent-env-files icr.io/ibm/satellite-connector/satellite-connector-agent:latest
```

Verify the agent is running:
```bash
podman ps
```

Check the agent logs (replace `<container_id>` with your actual container ID):
```bash
podman logs <container_id>
```

![Jump server Podman ps](../images/ibmi/jump-server-podman-ps.png){: caption="Jump server Podman ps" caption-side="bottom"}


Ensure there are no errors in the logs. The agent should successfully connect to the Satellite Connector service.



#### 3.2.8 Verify Agent in IBM Cloud Console

1. Navigate to **Satellite** > **Connectors** in the IBM Cloud console

2. Click on your connector name
3. Under **Active agents**, you should see your agent listed
4. The agent name should match the container ID from the `podman ps` output

**Note:** If the agent stops, the connection path is broken. For production environments, multiple agents are recommended for high availability. Refer to the [IBM Cloud documentation](https://cloud.ibm.com/docs/satellite?topic=satellite-connector-ha) for high availability setup.

#### 3.2.9 Restart Agent (If Needed)

If you need to restart the agent:

```bash
# List running containers
podman ps

# Restart the container
podman restart <container_id>
```

### 3.3 Configure Connector User Endpoint

Connector endpoints define the destination resources that can be accessed through the Satellite Connector. You'll create an endpoint for the Mapepire server running on your IBM i LPAR.

**Note:** Some IBM Cloud services automatically create and manage connector endpoints. For this tutorial, you'll manually create the endpoint. For more information, see [Creating and managing Connector endpoints](https://cloud.ibm.com/docs/satellite?topic=satellite-connector-create-endpoints).

#### 3.3.1 Create Endpoint

a. In the IBM Cloud console, navigate to Satellite Connectors

   ![Satellite Connector navigation](../images/ibmi/sc-navigation.png){: caption="Satellite Connector navigation" caption-side="bottom"}

b. Click on your connector name (A)

   ![Satellite Connector instance](../images/ibmi/sc-connector-instance.png){: caption="Satellite Connector instance" caption-side="bottom"}

c. You should see your agent on **Active agents** tab

   ![Satellite Connector active agent](../images/ibmi/sc-active-agent.png){: caption="Satellite Connector active agent" caption-side="bottom"}

d. Click **User endpoints** tab (A), and click **Create endpoint** (B)

   ![Satellite Connector create user endpoint](../images/ibmi/sc-create-user-endpoint.png){: caption="Satellite Connector create user endpoint" caption-side="bottom"}


#### 3.3.2 Configure Endpoint Destination

a. Select **Agent location** as the destination resource (A), and click **Next** (B)

   ![Satellite Connector user endpoint agent location](../images/ibmi/sc-user-endpoint-agent-location.png){: caption="Satellite Connector user endpoint agent location" caption-side="bottom"}


b. Provide the following information:
   - **Endpoint name** (A): Enter a descriptive name (e.g., `ibmi-mapepire-endpoint`)
   - **Destination IP** (B): Enter your IBM i LPAR IP address (the `powervs_instance_management_ip` from DA outputs, e.g., `10.51.0.47`)
   - **Destination port** (C): Enter `8076` (default Mapepire server port)
c. Click **Next** (D)

   ![Satellite Connector user endpoint details](../images/ibmi/sc-user-endpoint-details.png){: caption="Satellite Connector user endpoint details" caption-side="bottom"}


#### 3.3.3 Configure Source Protocol

a. Select **TCP** as the source protocol (A) and click **Next** (B)

   ![Satellite Connector user endpoint protocol](../images/ibmi/sc-user-endpoint-protocol.png){: caption="Satellite Connector user endpoint protocol" caption-side="bottom"}

#### 3.3.4 Configure Access Control (Optional)

For this tutorial, you can skip access control rules and click **Next**.

**Note:** For production environments, it's recommended to configure access control rules to restrict which sources can access the endpoint. Refer to [Authenticating Connector endpoint traffic](https://cloud.ibm.com/docs/satellite?topic=satellite-connector_endpoint_auth) for more information.

   ![Satellite Connector user endpoint ACL](../images/ibmi/sc-user-endpoint-acl.png){: caption="Satellite Connector user endpoint ACL" caption-side="bottom"}


#### 3.3.5 Configure Timeout

a. Specify an inactivity timeout (A) based on your needs (default is typically sufficient), and click **Create endpoint** (B)

   ![Satellite Connector user endpoint timeout](../images/ibmi/sc-user-endpoint-timeout.png){: caption="Satellite Connector user endpoint timeout" caption-side="bottom"}


#### 3.3.6 Record Endpoint Information

a. Navigate to the **User endpoints** tab (A), and click on your newly created endpoint name (B)

   ![Satellite Connector user endpoint name](../images/ibmi/sc-user-endpoint-name.png){: caption="Satellite Connector user endpoint name" caption-side="bottom"}

b. Record the following information:
   - **Endpoint host** (A)
   - **Endpoint port** (B)

   ![Satellite Connector user endpoint host and port](../images/ibmi/sc-user-endpoint-hostport.png){: caption="Satellite Connector user endpoint host and port" caption-side="bottom"}


You'll use these values when configuring the MCP server to connect to your IBM i LPAR through the Satellite Connector.

Example:
```bash
ENDPOINT_HOST=c-01.private.us-south.link.satellite.cloud.ibm.com
ENDPOINT_PORT=34573
```

### 3.4 Test Satellite Connector Connectivity

Before proceeding to MCP server deployment, verify that the Satellite Connector is working correctly.

#### 3.4.1 Test from Jump Server

From the jump server, test connectivity to the IBM i LPAR through the Satellite Connector endpoint:

```bash
# Test TCP connectivity
nc -zv $ENDPOINT_HOST $ENDPOINT_PORT
```

**Note:** If `nc` (netcat) is not available on your RHEL jump server, install it first:
```bash
sudo yum install nc
```

If successful, you should see a message indicating the connection was successful.

#### 3.4.2 Test Mapepire Connection

You can also test the Mapepire connection through the Satellite Connector by updating your `mapepire.ini` file to use the endpoint address:

```bash
cd ~/mapepire-test
cat > mapepire-satellite.ini << EOF
[mapepire]
host = $ENDPOINT_HOST
port = $ENDPOINT_PORT
user = TESTER
password = <your_password>
EOF
```

Update the test script to use the new configuration:
```bash
python3.12 -c "
from mapepire_python.client.sql_job import SQLJob

with SQLJob('./mapepire-satellite.ini', section='mapepire') as sql_job:
    with sql_job.query('select * from sample.employee') as query:
        result = query.run(rows_to_fetch=1)
        print(result['data'])
"
```

If successful, you should see employee data, confirming that:
- The Satellite Connector agent is running correctly
- The endpoint is properly configured
- Network connectivity through the connector is working
- The Mapepire server is accessible through the secure tunnel

**Troubleshooting:**
- If you get connection timeouts, verify the agent is running: `podman ps`
- Check agent logs for errors: `podman logs <container_id>`
- Verify the endpoint configuration in the IBM Cloud console
- Ensure the destination IP and port are correct
- Confirm the Mapepire service is running on IBM i: `sc status mapepire`

---

## 4. MCP Server Deployment

### 4.1 Overview

IBM provides a comprehensive [IBM i MCP Server](https://ibm.github.io/AI-IBMi-guide/solutions/ibm/mcp_server/) that can be used as one of your tools to tackle many use cases with IBM i systems. The IBM i MCP server offers a wide range of capabilities for interacting with IBM i data, executing commands, and managing system resources.

In this tutorial, we demonstrate deploying a **sample database MCP server** as a practical example. This sample server focuses on accessing the IBM i sample database (SAMPLE schema) and provides a simplified set of tools for learning and demonstration purposes.

### 4.2 Deploy MCP Server to IBM Cloud Code Engine

This section covers deploying the IBM i Sample Database MCP Server to IBM Cloud Code Engine. The MCP server provides AI agents with secure, controlled access to IBM i data through the Model Context Protocol.

#### 4.2.1 Overview

The MCP server:
- Exposes IBM i sample database through standardized MCP tools
- Connects to IBM i via Mapepire server through Satellite Connector
- Runs as a containerized application in Code Engine
- Provides secure credential management using Code Engine secrets
- Scales automatically based on demand

#### 4.2.2 Prerequisites

Before deploying, ensure you have completed the previous sections:

1. **IBM i Environment Setup**
   - IBM i system with sample database: `CALL QSYS.CREATE_SQL_SAMPLE('SAMPLE')`
   - Mapepire server installed and running
   - Test user (TESTER) created with appropriate permissions

2. **Satellite Connector Configured**
   - Connector created and agent running on jump server
   - User endpoint configured for Mapepire access
   - Endpoint host and port recorded (e.g., `c-01.private.us-south.link.satellite.cloud.ibm.com:34573`)

3. **IBM Cloud Access**
   - IBM Cloud CLI installed locally
   - Code Engine plugin: `ibmcloud plugin install code-engine`
   - IBM Cloud API key with appropriate permissions

#### 4.2.3 Deployment Steps

##### 4.2.3.1 Clone the Repository

Clone the project repository to your local machine:

```bash
git clone https://github.ibm.com/yichong/ibm-powervs.git
cd ibm-powervs/src/mcp-ibmi-sample-db
```

##### 4.2.3.2 Create Configuration Files

Create your configuration files from the provided examples:

```bash
# Copy example files
cp .env.example .env
cp mapepire.ini.example mapepire.ini
```

##### 4.2.3.3 Configure Environment Variables

Edit `.env` with your IBM Cloud settings:

```bash
# IBM Cloud Container Registry Configuration
# Note: If you don't have a namespace, the deployment script will prompt you to create one
CR_NAMESPACE=your-container-registry-namespace

# IBM Cloud Configuration
RESOURCE_GROUP=your-resource-group
IBM_CLOUD_REGION=us-south

# Code Engine Configuration
CE_PROJECT=ibmi-sample-db-mcp
APP_NAME=ibmi-sample-db-mcp-server

# IBM Cloud API Key
IBM_CLOUD_API_KEY=your-ibm-cloud-api-key

# Database Configuration
DB_SCHEMA=SAMPLE
MAPEPIRE_SECTION=mapepire
LOG_LEVEL=INFO
```

**Configuration Notes:**
- **CR_NAMESPACE**: Your Container Registry namespace. If you don't have one, create it with:
  ```bash
  ibmcloud cr namespace-add your-namespace-name
  ```
- **RESOURCE_GROUP**: Your IBM Cloud resource group (check with `ibmcloud resource groups`)
- **IBM_CLOUD_API_KEY**: Create one with:
  ```bash
  ibmcloud iam api-key-create mcp-deployment-key -d "Key for MCP server deployment"
  ```

##### 4.2.3.4 Configure Mapepire Connection

Edit `mapepire.ini` with your Satellite Connector endpoint and IBM i credentials:

```ini
[mapepire]
# Use Satellite Connector endpoint from previous section
host = c-01.private.us-south.link.satellite.cloud.ibm.com
port = 34573

# IBM i credentials
user = TESTER
password = your-tester-password

# TLS settings
ignore_tls = false
verify = true
database = *LOCAL
```

**Important:**
- Use the **Satellite Connector endpoint** (not the direct IBM i IP)
- Use the **TESTER** user credentials you created earlier
- These files contain sensitive information - never commit them to Git

##### 4.2.3.5 Secure Configuration Files

Restrict file permissions to protect sensitive data:

```bash
chmod 600 .env mapepire.ini
```

##### 4.2.3.6 Run Deployment

Execute the deployment script:

```bash
# Make script executable
chmod +x deploy.sh

# Run deployment
./deploy.sh
```

The script will automatically:
1. Load configuration from `.env`
2. Login to IBM Cloud
3. Create Code Engine project (if it doesn't exist)
4. Create secrets for Mapepire configuration
5. Build container image from source (no Docker required!)
6. Deploy application to Code Engine
7. Verify deployment

**Deployment takes approximately 5-10 minutes** as Code Engine builds the container image from source.

Expected output:
```
[INFO] Starting IBM i Sample Database MCP Server deployment to Code Engine...
[INFO] Loading configuration from .env file...
[INFO] Configuration loaded successfully
[INFO] Logging in to IBM Cloud...
[INFO] Setting up Code Engine project...
[INFO] Creating Mapepire configuration secret...
[INFO] Deploying application to Code Engine...
[INFO] Creating application from source (this may take a few minutes)...
[INFO] Application deployed successfully!
[INFO] Application URL: https://ibmi-sample-db-mcp-server.xxx.us-south.codeengine.appdomain.cloud
[INFO] Health check passed!
[INFO] Deployment completed successfully!
```

#### 4.2.4 Get MCP Server URL

After successful deployment, you need to obtain the MCP server URL for use in watsonx Orchestrate.

##### 4.2.4.1 Method 1: From Deployment Output (Easiest)

The deployment script displays the URL at the end:

```
[INFO] Application URL: https://ibmi-sample-db-mcp-server.xxx.us-south.codeengine.appdomain.cloud
```

**Copy and save this URL** - you'll need it for the next section.

##### 4.2.4.2 Method 2: Using IBM Cloud Console

a. **Navigate to Code Engine**
   - Log in to [IBM Cloud Console](https://cloud.ibm.com/), click on **Navigation menu** (A), hover over **Containers** (B) and click on **Serverless Projects** (C).

      ![IBM Cloud Containers](../images/ibmi/code-engine-navigation.png){: caption="IBM Cloud Containers" caption-side="bottom"}

   - Click on project name (A)

      ![IBM Cloud Serverless project name](../images/ibmi/code-engine-project-name.png){: caption="IBM Cloud Serverless project name" caption-side="bottom"}


b. **Get Application URL**
   - Click on **Applications** tab (A) and click application name (B)

      ![IBM Cloud Serverless application name](../images/ibmi/code-engine-app-name.png){: caption="IBM Cloud Serverless application name" caption-side="bottom"}

   - Click on **Domain mappings** tab (A) and record the Public URL (B)

      ![IBM Cloud Serverless application URL](../images/ibmi/code-engine-app-url.png){: caption="IBM Cloud Serverless application URL" caption-side="bottom"}

   - Example: `https://ibmi-sample-db-mcp-server.29zce8q1e3uc.us-south.codeengine.appdomain.cloud`

##### 4.2.4.3 Method 3: Using IBM Cloud CLI

```bash
# Note: install plugin if you haven't done so already, ibmcloud plugin install ce
# Select code engine project
ibmcloud ce project select -n ibmi-sample-db-mcp
# Get the application URL
ibmcloud ce application get --name ibmi-sample-db-mcp-server --output url
```

   ![IBM Cloud Serverless application URL CLI](../images/ibmi/code-engine-app-url-cli.png){: caption="IBM Cloud Serverless application URL CLI" caption-side="bottom"}


**Important:** Save the MCP server URL - you'll use it to configure your AI agent in watsonx Orchestrate in the next section.

#### 4.2.5 Available MCP Tools

The deployed MCP server provides the following tools for AI agents:

| Tool Name | Description | Example Use Case |
|-----------|-------------|------------------|
| `health_check` | Validate Mapepire connectivity | Check if IBM i is accessible |
| `list_sample_tables` | List all tables in SAMPLE schema | Discover available data |
| `describe_table` | Get column metadata for a table | Understand table structure |
| `preview_table_rows` | Fetch sample rows from a table | Preview data content |
| `get_customer_orders` | Get orders for a specific customer | Customer order history |
| `get_order_details` | Get order header and line items | Detailed order information |
| `search_customers` | Search customers by name/state | Find customer records |
| `get_sales_summary_by_state` | Aggregate sales totals by state | Sales analytics |
| `run_sample_query` | Execute read-only SQL queries | Custom data queries |

**Note:** These tools will be used by AI agents in the next section. You can test them using an MCP client or by integrating with watsonx Orchestrate.

#### 4.2.6 Troubleshooting

##### 4.2.6.1 Application Shows "Failed" Status

a. **Check Application Logs** (IBM Cloud Console or CLI):
   ```bash
   ibmcloud ce application logs --name ibmi-sample-db-mcp-server --tail 100
   ```

b. **Common Issues:**
   - **Invalid Mapepire configuration**: Verify `mapepire.ini` settings
   - **Satellite Connector not active**: Check agent status on jump server
   - **Incorrect credentials**: Verify TESTER user password
   - **Network connectivity**: Test Satellite Connector endpoint

##### 4.2.6.2 Connection Timeout

- Verify Mapepire server is running on IBM i: `sc status mapepire`
- Check Satellite Connector endpoint configuration
- Ensure firewall rules allow traffic

#### 4.2.7 Update Deployment

To update the application after making changes:

```bash
# Simply run the deployment script again
./deploy.sh
```

The script automatically detects existing resources and updates them.

#### 4.2.8 Useful Commands

```bash
# View application details
ibmcloud ce application get --name ibmi-sample-db-mcp-server

# Follow logs in real-time
ibmcloud ce application logs --name ibmi-sample-db-mcp-server --follow

# Update environment variables
ibmcloud ce application update --name ibmi-sample-db-mcp-server \
  --env LOG_LEVEL=DEBUG

# Scale application
ibmcloud ce application update --name ibmi-sample-db-mcp-server \
  --min-scale 2 --max-scale 10

# Delete application
ibmcloud ce application delete --name ibmi-sample-db-mcp-server --force
```

#### 4.2.9 Security Reminders

- **Never commit** `.env` or `mapepire.ini` to version control
- Use **Satellite Connector** for production (not direct IBM i access)
- **Rotate credentials** regularly
- Use **dedicated IBM i user** with minimal permissions
- **Enable TLS** for all connections
- **Monitor access logs** regularly

For complete security guidelines, see [`src/mcp-ibmi-sample-db/SECURITY.md`](../src/mcp-ibmi-sample-db/SECURITY.md).

#### 4.2.10 Next Steps

With the MCP server successfully deployed:

a. **Record the Application URL** - You'll need this for watsonx Orchestrate integration
b. **Test the Tools** - Verify all MCP tools work correctly
c. **Proceed to Agent Deployment** - Build and deploy your AI agent in watsonx Orchestrate

---

## 5. Agent Deployment

### 5.1 Overview

In this section, you'll deploy an AI agent in watsonx Orchestrate that connects to your MCP server running on IBM Cloud Code Engine. The agent will be able to query IBM i data through the Satellite Connector and provide intelligent insights about customer orders, sales, and inventory.

### 5.2 Prerequisites

Before proceeding, ensure you have:

- ✅ Completed MCP Server deployment (previous section)
- ✅ MCP Server URL from Code Engine (e.g., `https://ibmi-sample-db-mcp-server.xxx.us-south.codeengine.appdomain.cloud`)
- ✅ IBM Cloud account with access to watsonx Orchestrate
- ✅ Sample database populated on IBM i

### 5.3 Deploy watsonx Orchestrate SaaS Instance

#### 5.3.1 Access IBM Cloud Catalog

a. Log in to [IBM Cloud Console](https://cloud.ibm.com/)
b. Click on **Catalog** (A) in the top navigation bar
c. In the search box, type **"watsonx Orchestrate"** (B)
d. Click on the **watsonx Orchestrate** tile (C)

   ![watsonx Orchestrate tile](../images/ibmi/wxo-catalog.png){: caption="watsonx Orchestrate tile" caption-side="bottom"}


#### 5.3.2 Configure Service Instance

a. **Select a region** (A): Choose the region closest to your Code Engine deployment (e.g., `us-south`)
b. **Select a pricing plan** (B):
   - For testing: Choose **Lite** (free tier with limitations)
   - For production: Choose **Standard** or **Enterprise**
c. **Service name** (C): Enter a descriptive name
d. **Resource group** (D): Select your resource group
e. Accept Terms (E)
f. Click **Create** (F)

   ![watsonx Orchestrate config](../images/ibmi/wxo-config-1.png){: caption="watsonx Orchestrate config" caption-side="bottom"}

   ![watsonx Orchestrate config](../images/ibmi/wxo-config-2.png){: caption="watsonx Orchestrate config" caption-side="bottom"}


#### 5.3.3 Wait for Provisioning

The service typically takes 2-5 minutes to provision. You'll see a notification when it's ready.

#### 5.3.4 Launch watsonx Orchestrate

a. Once provisioned, click **Launch watsonx Orchestrate** button (A)

   ![watsonx Orchestrate config](../images/ibmi/wxo-launch.png){: caption="watsonx Orchestrate config" caption-side="bottom"}


b. You'll be redirected to the watsonx Orchestrate web interface. Complete any first-time setup wizards if prompted.

### 5.4 Create an AI Agent

#### 5.4.1 Navigate to AI Assistants

a. In watsonx Orchestrate, click on **Create new agent** in the left navigation menu

   ![watsonx Orchestrate create new agent](../images/ibmi/wxo-new-agent.png){: caption="watsonx Orchestrate create new agent" caption-side="bottom"}

b. Click **Create from scratch** (A)

   ![watsonx Orchestrate create new agent from scratch](../images/ibmi/wxo-new-agent-scratch.png){: caption="watsonx Orchestrate create new agent from scratch" caption-side="bottom"}

#### 5.4.2 Configure Basic Settings

a. **Name** (A): Enter `IBM i Data Assistant`
b. **Description** (B): Enter:
   ```
   AI assistant for querying and analyzing IBM i sample database data including customers, orders, and sales information.
   ```
c. Click **Create** (C))

   ![watsonx Orchestrate create agent](../images/ibmi/wxo-create-agent.png){: caption="watsonx Orchestrate create agent" caption-side="bottom"}


#### 5.4.3 Connect MCP Server

a. In the agent configuration page, navigate to **Toolset** section (A)
b. Click **Add tool**

   ![watsonx Orchestrate add tool](../images/ibmi/wxo-add-tool.png){: caption="watsonx Orchestrate add tool" caption-side="bottom"}

c. Click **MCP server** (A)

   ![watsonx Orchestrate MCP server](../images/ibmi/wxo-mcp.png){: caption="watsonx Orchestrate MCP server" caption-side="bottom"}

d. Click **Add MCP server** (A)

   ![watsonx Orchestrate add MCP server](../images/ibmi/wxo-add-mcp.png){: caption="watsonx Orchestrate add MCP server" caption-side="bottom"}

e. Click **Remote MCP server** (A) and click **Next** (B)

   ![watsonx Orchestrate add remote MCP server](../images/ibmi/wxo-add-remote-mcp.png){: caption="watsonx Orchestrate add remote MCP server" caption-side="bottom"}

f. Enter the following information:
    - **Servver name** (A)
    - Optional **description** (B)
    - **MCP server URL** (C). **Make sure to append '/mcp' to the MCP URL recorded in the previous section**.
    - Select **Streamable HTTP** as transport type (D)
    - Click **Connect** (E)

   ![watsonx Orchestrate add MCP server](../images/ibmi/wxo-add-mcp-server.png){: caption="watsonx Orchestrate add MCP server" caption-side="bottom"}
   
g. Select all the tools from the MCP server (A) and click **Add to agent** (B)

   ![watsonx Orchestrate add MCP tools](../images/ibmi/wxo-add-mcp-tools.png){: caption="watsonx Orchestrate add MCP tools" caption-side="bottom"}


#### 5.4.4 Configure Agent Instructions

On the agent configuration page, scrool down to **Behavior** section, enter the following:

```text
**PURPOSE**
You are an IBM i Data Assistant specialized in querying and analyzing data from an IBM i system. You help users understand customer orders, sales trends, and inventory information from the SAMPLE database schema.

**CAPABILITIES**
You have access to the tools in the MCP server to query IBM i data.

**BEHAVIOR GUIDELINES**

a. **Be Proactive**: When users ask general questions, use appropriate tools to gather data before responding
b. **Provide Context**: Always explain what data you're showing and where it comes from
c. **Format Clearly**: Present data in easy-to-read tables or lists
d. **Offer Insights**: Don't just show raw data - provide analysis and insights
e. **Handle Errors Gracefully**: If a query fails, explain the issue and suggest alternatives
f. **Respect Data Scope**: Only query the SAMPLE schema - never attempt to access system tables or other schemas

**DATA HANDLING**

- Always validate inputs before making queries
- Use appropriate tools for the task (don't use run_sample_query when specific tools exist)
- Format currency values with $ symbol and 2 decimal places
- Format dates in a readable format (e.g., "January 15, 2024")
- When showing multiple records, limit to 10-20 unless user requests more

**EXAMPLE INTERACTIONS**

User: "Show me recent orders"
You should:
1. Use preview_table_rows on the ORDERS table to get recent orders
2. Format the results in a clear table
3. Provide a summary (e.g., "Here are the 10 most recent orders...")

User: "What are our top selling states?"
You should:
1. Use get_sales_summary_by_state to get aggregated data
2. Sort by total sales descending
3. Present top 5-10 states with sales figures
4. Provide insights about the data

User: "Find customer John Smith"
You should:
1. Use search_customers with name="John Smith"
2. Show matching customers with their details
3. Offer to show their order history if they want

**LIMITATIONS**

You can only:
- Read data from the SAMPLE schema
- Execute SELECT queries (read-only)
- Analyze and present existing data

You cannot:
- Modify, insert, or delete data
- Access system tables or other schemas
- Execute administrative commands
- Create or modify database objects

When users request actions beyond your capabilities, politely explain the limitation and suggest what you can do instead.

**CONVERSATION FLOW**

- Remember context from previous queries in the conversation
- Avoid redundant tool calls for data already retrieved
- Offer related queries based on user's apparent interests
- Ask clarifying questions when requests are ambiguous
```


   ![watsonx Orchestrate agent instructions](../images/ibmi/wxo-agent-instructions.png){: caption="watsonx Orchestrate agent instructions" caption-side="bottom"}



#### 5.4.5 Configure Welcome Message

  - In the **Welcome message** section (A), enter **welcome message** (B):

   ```text
   Hello! I'm your IBM i Data Assistant. I can help you explore and analyze data from IBM i.
   ```

  - Under **Quick start prompts** section (C), click on garbage bin icon to remove the default prompt. Click **Add prompt** (D) and enter the following prompts (D):
      - What tables are available in the SAMPLE database?
      - Show me the 10 most recent orders from the database
      - Show me total sales by state, sorted from highest to lowest

   ![watsonx Orchestrate agent welcome](../images/ibmi/wxo-agent-welcome.png){: caption="watsonx Orchestrate agent welcome" caption-side="bottom"}


#### 5.4.6 Save and Publish

1. Click **Deploy** to to make the agent available


### 5.5 Test Your Agent

#### 5.5.1 Test Prompt 1: List Available Tables

```
What tables are available in the SAMPLE database?
```

**Expected Response:**
The agent uses `list_sample_tables` to show tables like EMPLOYEE, DEPARTMENT, PROJECT, and others.

![watsonx Orchestrate agent test](../images/ibmi/wxo-prompt1.png){: caption="watsonx Orchestrate agent test" caption-side="bottom"}


#### 5.5.2 Test Prompt 2: Preview Employee Data

```
Show me 5 rows from the EMPLOYEE table
```

**Expected Response:**
The agent uses `preview_table_rows` to display employee records with columns like EMPNO, FIRSTNME, LASTNAME, WORKDEPT, JOB, and SALARY.

![watsonx Orchestrate agent test](../images/ibmi/wxo-prompt2.png){: caption="watsonx Orchestrate agent test" caption-side="bottom"}


#### 5.5.3 Test Prompt 3: Describe Table Structure

```
Describe the structure of the EMPLOYEE table
```

**Expected Response:**
The agent uses `describe_table` to show all columns with their data types (CHAR, VARCHAR, DECIMAL, DATE, etc.).

![watsonx Orchestrate agent test](../images/ibmi/wxo-prompt3.png){: caption="watsonx Orchestrate agent test" caption-side="bottom"}


#### 5.5.4 Test Prompt 4: View Departments

```
Show me all departments from the DEPARTMENT table
```

**Expected Response:**
The agent uses `preview_table_rows` to display department information including DEPTNO, DEPTNAME, and MGRNO.

![watsonx Orchestrate agent test](../images/ibmi/wxo-prompt4.png){: caption="watsonx Orchestrate agent test" caption-side="bottom"}


#### 5.5.5 Test Prompt 5: Count Employees

```
How many total employees are in the EMPLOYEE table?
```

**Expected Response:**
The agent uses `run_sample_query` with COUNT(*) to return the total number of employees.


![watsonx Orchestrate agent test](../images/ibmi/wxo-prompt5.png){: caption="watsonx Orchestrate agent test" caption-side="bottom"}

![watsonx Orchestrate agent test](../images/ibmi/wxo-prompt5-2.png){: caption="watsonx Orchestrate agent test" caption-side="bottom"}


#### 5.5.6 Test Prompt 6: Simple Analysis

```
Show me the first 3 employees sorted by employee number
```

**Expected Response:**
The agent uses `run_sample_query` with ORDER BY to display employees sorted by EMPNO.

![watsonx Orchestrate agent test](../images/ibmi/wxo-prompt6.png){: caption="watsonx Orchestrate agent test" caption-side="bottom"}

### 5.6 Troubleshooting

**If tests fail:**
- Verify SAMPLE database exists: `CALL QSYS.CREATE_SQL_SAMPLE('SAMPLE')` on IBM i
- Check Code Engine application logs for connection errors
- Verify Satellite Connector is running on jump server
- Test MCP server URL is accessible

**Common issues:**
- Connection timeout → Check Satellite Connector endpoint configuration
- Table not found → Create SAMPLE database on IBM i
- Tool errors → Review Code Engine application logs

### 5.7 Next Steps

- Customize agent instructions for your specific use cases
- Add more MCP tools for your business data
- Integrate with watsonx Orchestrate workflows
- Deploy to production with proper security controls

---

## 6. Conclusion

Congratulations! You've successfully built an agentic AI solution connecting watsonx Orchestrate to IBM i data through a secure, scalable architecture.

### 6.1 What You Built

- ✅ IBM i environment with sample database
- ✅ Secure connectivity via Satellite Connector
- ✅ MCP server on Code Engine
- ✅ AI agent in watsonx Orchestrate

### 6.2 Key Benefits

**Security**: Data stays in your network with no public internet exposure

**Scalability**: Auto-scaling serverless architecture

**Flexibility**: Works with any IBM i application

**Modern**: Built on open standards (MCP) for future compatibility

### 6.3 Production Readiness

For production deployment, consider:
- Authentication and access controls
- Monitoring and logging
- High availability setup
- Performance optimization

Thank you for following this tutorial!

---

## 7. Additional Resources

- [IBM Power Virtual Server Documentation](https://cloud.ibm.com/docs/power-iaas)
- [IBM Satellite Connector Documentation](https://cloud.ibm.com/docs/satellite)
- [IBM Code Engine Documentation](https://cloud.ibm.com/docs/codeengine)
- [watsonx Orchestrate Documentation](https://www.ibm.com/docs/en/watsonx/watson-orchestrate)
- [Model Context Protocol Specification](https://modelcontextprotocol.io/)