# Spark Transformation Execution Log

## Command
```bash
python spark/transform.py
```

## Execution Output

```
Using Spark's default log4j profile: org/apache/spark/log4j2-defaults.properties
Setting default log level to "WARN".

Loaded 3066766 raw records
After filtering invalid fares: 3040607 records
After duration filter: 3039550 records

=== Trip Metrics by Payment Type ===
+------------+-----------+--------+------------+-----------------+
|payment_type|total_trips|avg_fare|avg_distance|avg_duration_mins|
+------------+-----------+--------+------------+-----------------+
|0           |71657      |20.87   |20.98       |16.79            |
|1           |2411051    |18.66   |3.44        |15.63            |
|2           |525168     |18.54   |3.41        |16.11            |
|3           |13313      |15.99   |2.31        |9.61             |
|4           |18361      |18.96   |2.94        |11.67            |
+------------+-----------+--------+------------+-----------------+

Metrics saved to data/intermediate/trip_metrics.parquet
Detailed data saved to data/intermediate/trips_cleaned.parquet
```

## Transformations Applied

### 1. Filtering (Data Cleaning)
- **Operation**: Remove rows where `fare_amount <= 0`
- **Records before**: 3,066,766
- **Records after**: 3,040,607
- **Records removed**: 26,159 (0.85%)

### 2. Type Casting
- **Operation**: Cast `tpep_pickup_datetime` and `tpep_dropoff_datetime` to TimestampType
- **New columns**: `pickup_ts`, `dropoff_ts`

### 3. Derived Column
- **Operation**: Calculate trip duration in minutes
- **Formula**: `(unix_timestamp(dropoff_ts) - unix_timestamp(pickup_ts)) / 60`
- **New column**: `trip_duration_minutes`
- **Additional filter**: Remove trips with duration <= 0 or >= 1440 minutes (24 hours)
- **Final record count**: 3,039,550

### 4. Aggregation
- **Group by**: `payment_type`
- **Metrics computed**:
  - `total_trips`: COUNT(*)
  - `avg_fare`: AVG(fare_amount)
  - `avg_distance`: AVG(trip_distance)
  - `avg_duration_mins`: AVG(trip_duration_minutes)

## Output Files

| File | Location | Format |
|------|----------|--------|
| Aggregated metrics | data/intermediate/trip_metrics.parquet | Parquet |
| Cleaned trip data | data/intermediate/trips_cleaned.parquet | Parquet |

## Payment Type Reference

| Code | Description |
|------|-------------|
| 0 | Unknown/Other |
| 1 | Credit card |
| 2 | Cash |
| 3 | No charge |
| 4 | Dispute |
