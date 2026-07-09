# Test to pull sample data from DB2 on i via odbc

import configparser
import pyodbc

# Read connection details from the same ini file
config = configparser.ConfigParser()
config.read("./my-db2i.ini")
section = "db2"

host     = config[section]["host"]
user     = config[section]["user"]
password = config[section]["password"]

conn_str = (
    "DRIVER={IBM i Access ODBC Driver};"
    f"SYSTEM={host};"
    f"UID={user};"
    f"PWD={password};"
    "TRANSLATE=1;"
)

print(f"Connecting to {host} as {user} ...")
conn = pyodbc.connect(conn_str)

sql = "SELECT * FROM SAMPLE.EMPLOYEE FETCH FIRST 1 ROWS ONLY"
cursor = conn.cursor()
cursor.execute(sql)

columns = [col[0] for col in cursor.description]
for row in cursor.fetchall():
    print(dict(zip(columns, row)))

conn.close()
print("Done.")
