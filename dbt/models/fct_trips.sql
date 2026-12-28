{{ config(materialized='table') }}

select
    *,
    case
        when dropoff_at > pickup_at
        then date_diff('minute', pickup_at, dropoff_at)
    end as trip_minutes
from {{ ref('stg_trips') }}
where total_amount > 0
AND dropoff_at >= pickup_at
AND strftime(pickup_at, '%Y-%m') = source_month