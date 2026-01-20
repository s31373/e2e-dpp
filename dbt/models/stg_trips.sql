-- Staging model: load parquet data from Spark output
-- This reads the cleaned trip data produced by the Spark job

{{ config(materialized='view') }}

select
    payment_type,
    fare_amount,
    trip_distance,
    trip_duration_minutes,
    passenger_count
from read_parquet('../data/intermediate/trips_cleaned.parquet')
