-- models/stg_trips.sql: clean the raw data
SELECT
    VendorID as vendor_id,
    tpep_pickup_datetime AS pickup_at,
    tpep_dropoff_datetime AS dropoff_at,
    trip_distance,
    fare_amount,
    total_amount,
    source_month
FROM {{ source('raw', 'raw_trips') }}