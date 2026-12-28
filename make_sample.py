import duckdb

duckdb.sql("""
    COPY (
        SELECT * FROM read_parquet('/data/yellow_tripdata_2025-01.parquet')
        USING SAMPLE 50000 ROWS
    ) TO 'sample/yellow_tripdata_2025-01.parquet' (FORMAT parquet)
""")
