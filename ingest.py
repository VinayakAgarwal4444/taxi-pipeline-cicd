import urllib.request
from pathlib import Path
import os
import duckdb

BASE_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data"
DATA_DIR = Path("/data")
MONTHS = os.environ.get("MONTHS", "2024-12,2025-01,2025-02").split(",")
FORCE = os.environ.get("FORCE") == "1"

DATA_DIR.mkdir(parents=True, exist_ok=True)
con = duckdb.connect("/data/taxi.duckdb")

for month in MONTHS:
    name = f"yellow_tripdata_{month}.parquet"
    file = DATA_DIR / name

    if not file.exists() or FORCE:
        print(f"Downloading {name}...")
        tmp = file.with_suffix(".part")
        urllib.request.urlretrieve(f"{BASE_URL}/{name}", tmp)
        tmp.rename(file)

    query = f"SELECT *, '{month}' AS source_month FROM read_parquet('{file}')"

    # To remove reloading if the data is already in duck db
    con.execute(f"CREATE TABLE IF NOT EXISTS raw_trips AS {query} LIMIT 0")
    loaded = con.execute(
        "SELECT COUNT(*) FROM raw_trips WHERE source_month = ?", [month]
    ).fetchall()[0][0]
    
    if loaded and not FORCE:
        print(f"{month} already loaded, skipping")
        continue
    
    # TO load data as data not in duck db
    con.execute("BEGIN")
    try:
        con.execute("DELETE FROM raw_trips WHERE source_month = ?", [month])
        con.execute(f"INSERT INTO raw_trips BY NAME {query}")
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK")
        raise

con.sql("""
    SELECT source_month, COUNT(*) AS trips
    FROM raw_trips GROUP BY source_month ORDER BY source_month
""").show()

con.close()