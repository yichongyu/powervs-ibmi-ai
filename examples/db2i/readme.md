# Running db2i-odbc.py (Linux Jump Server → IBM i via ODBC)

## Prerequisites

### 1 — Install unixODBC (fixes `libodbc.so.2: cannot open shared object file`)

**RHEL / CentOS / Fedora:**
```bash
sudo yum install unixODBC
```

**Ubuntu / Debian:**
```bash
sudo apt-get install unixodbc unixodbc-dev
```

### 2 — Install IBM i Access ODBC Driver

Go to (requires IBMid):
https://www.ibm.com/support/pages/ibm-i-access-client-solutions

Click 'Downloads for IBM i Access Client Solutions'.

On the download page, look for the section **"Linux Application Package Version"**, and click Download. Download the file named something like IBMiAccess_v1r1_LinuxAP.zip. You can download the file locally and scp to the remote jump server.

Unzip the file. Under directory x86-64, you should see a file with name similar to this:

```
ibm-iaccess-1.1.0.x-x.x86_64.rpm
```

Extract and install:
```bash
# RPM-based (RHEL/SUSE)
sudo rpm -ivh ibm-iaccess-1.1.0.29-1.0.x86_64.rpm

# Debian/Ubuntu
sudo dpkg -i ibm-iaccess-*.deb
```

Verify the driver is registered:
```bash
odbcinst -q -d
# Expected: [IBM i Access ODBC Driver]
```

If not listed, register manually:
```bash
sudo odbcinst -i -d -f /opt/ibm/iaccess/lib64/ibm-iaccess-odbc.ini
```

### 3 — Install Python dependency

```bash
pip3 install pyodbc
```

## Configuration

Create `examples/db2i/my-db2i.ini` in the same directory as the script:

```ini
[db2]
host     = <IBM i hostname or IP>
port     = <IBM i DB2 port>
user     = <IBM i DB2 username>
password = <IBM i DB2 password>
```

## Run

```bash
cd examples/db2i
python3 db2i-odbc.py
```

Expected output:
```
Connecting to <host> as <user> ...
{'EMPNO': '000010', 'FIRSTNME': 'CHRISTINE', ...}
Done.
```

## Troubleshooting

| Error | Cause | Fix |
|---|---|---|
| `libodbc.so.2: cannot open shared object file` | unixODBC not installed | `yum install unixODBC` |
| `Data source name not found` | ODBC driver not registered | run `odbcinst -q -d` and re-register |
| `Communication link failure` | IBM i host servers not running | see IBM i setup below |
| `Password authentication failed` | wrong credentials or password level mismatch | check `QPWDLVL` below |

---

# IBM i Setup

To start the DRDA/DDM listener on IBM i, run this command from a 5250 session or SSH into the IBM i:

STRHOSTSVR SERVER(*DATABASE)

Or start all host servers at once:

STRHOSTSVR SERVER(*ALL)

Verify it's listening on port 446
After starting, confirm port 446 is in LISTEN state:

NETSTAT *CNN

Then press F14 to filter — look for local port 446 with state Listen.

Or from a Linux/jump server:

nc -zv 10.51.0.219 446

Make it start automatically on IPL
To ensure the host server starts automatically after every reboot, add it to the startup program or use:

CHGHOSTSVRA SERVER(*DATABASE) AUTOSTART(*YES)
Note: this command gave error: String beginning 'CHGHOSTSVR' not valid command name


Quickest check from the jump server
nc -zv 10.51.0.219 446 && echo "Port open" || echo "Port closed"



