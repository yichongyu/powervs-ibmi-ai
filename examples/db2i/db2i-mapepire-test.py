# Test to pull sample data from DB2 on i
from mapepire_python.client.sql_job import SQLJob

# Configuration for mapepire
env_section = "mapepire"
# Configuration for mapepire via Satellite Connector
env_section_sc = "mapepire-sc"

current_env = env_section

with SQLJob("./my-db2i.ini", section=current_env) as sql_job:
    with sql_job.query("select * from sample.employee") as query:
        result = query.run(rows_to_fetch=1)
        print(result['data'])