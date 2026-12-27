import os
import duckdb
import urllib.request
from pathlib import Path

URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2025-01.parquet"
DATA_DIR = Path("/data")
FILE = DATA_DIR / "yellow_tripdata_2025-01.parquet"

DATA_DIR.mkdir(parents=True, exist_ok=True)   # create /data if missing

if FILE.exists():
    print("Already downloaded, skipping")
else:
    print("Downloading...")
    urllib.request.urlretrieve(URL, FILE)
    print(f"Done: {FILE.stat().st_size / 1e6:.0f} MB")


con = duckdb.connect("/data/taxi.duckdb")
con.execute(f"""
    CREATE OR REPLACE TABLE raw_trips AS
    SELECT * FROM read_parquet('{FILE}')
""")

count = con.execute("SELECT COUNT(*) FROM raw_trips").fetchone()[0]
print(f"Loaded {count:,} rows into raw_trips")

con.close()