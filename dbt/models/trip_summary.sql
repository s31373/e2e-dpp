-- Overall trip summary statistics
-- High-level KPIs for the taxi dataset

{{ config(materialized='table') }}

with trip_data as (
    select * from {{ ref('stg_trips') }}
)

select
    -- Total trips processed
    count(*) as total_trips,

    -- Revenue metrics
    round(sum(fare_amount), 2) as total_revenue,
    round(avg(fare_amount), 2) as average_fare,
    round(min(fare_amount), 2) as min_fare,
    round(max(fare_amount), 2) as max_fare,

    -- Distance metrics
    round(sum(trip_distance), 2) as total_distance_miles,
    round(avg(trip_distance), 2) as avg_distance_miles,

    -- Duration metrics
    round(avg(trip_duration_minutes), 2) as avg_trip_duration_mins,

    -- Passenger metrics
    sum(passenger_count) as total_passengers,
    round(avg(passenger_count), 2) as avg_passengers_per_trip

from trip_data
