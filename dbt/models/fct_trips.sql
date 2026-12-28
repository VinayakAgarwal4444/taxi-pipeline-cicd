{{ config(materialized='table') }}

select
    *,
    date_diff('minute', pickup_at, dropoff_at) as trip_minutes
from {{ ref('stg_trips') }}
where total_amount > 0
AND dropoff_at > pickup_at
AND strftime(pickup_at, '%Y-%m') = source_month