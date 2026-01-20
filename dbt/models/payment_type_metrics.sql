-- Final analytics model: metrics by payment type
-- Business metrics for taxi trip analysis

{{ config(materialized='table') }}

with trip_data as (
    select * from {{ ref('stg_trips') }}
),

aggregated as (
    select
        payment_type,

        -- Metric 1: Total number of trips
        count(*) as total_trips,

        -- Metric 2: Total revenue (fare amount)
        round(sum(fare_amount), 2) as total_revenue,

        -- Metric 3: Average fare per trip
        round(avg(fare_amount), 2) as avg_fare,

        -- Metric 4: Average trip distance
        round(avg(trip_distance), 2) as avg_distance_miles,

        -- Metric 5: Average trip duration
        round(avg(trip_duration_minutes), 2) as avg_duration_mins,

        -- Metric 6: Average passengers per trip
        round(avg(passenger_count), 2) as avg_passengers

    from trip_data
    group by payment_type
)

select
    payment_type,
    -- Map payment type codes to readable names
    case payment_type
        when 1 then 'Credit card'
        when 2 then 'Cash'
        when 3 then 'No charge'
        when 4 then 'Dispute'
        when 5 then 'Unknown'
        when 6 then 'Voided trip'
        else 'Other'
    end as payment_method,
    total_trips,
    total_revenue,
    avg_fare,
    avg_distance_miles,
    avg_duration_mins,
    avg_passengers
from aggregated
order by total_trips desc
