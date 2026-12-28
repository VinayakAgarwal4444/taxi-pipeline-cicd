select distinct vendor_id from {{ ref('stg_trips') }}
except
select distinct vendor_id from {{ ref('fct_trips') }}