# dbt Analytics Execution Log

## Command
```bash
cd dbt
dbt run --profiles-dir .
```

## Execution Output

```
Running with dbt=1.11.2
Registered adapter: duckdb=1.10.0
Found 3 models, 1 source, 472 macros

Concurrency: 4 threads (target='dev')

1 of 3 START sql view model main.stg_trips ..................................... [RUN]
1 of 3 OK created sql view model main.stg_trips ................................ [OK in 0.04s]
2 of 3 START sql table model main.payment_type_metrics ......................... [RUN]
3 of 3 START sql table model main.trip_summary ................................. [RUN]
2 of 3 OK created sql table model main.payment_type_metrics .................... [OK in 0.32s]
3 of 3 OK created sql table model main.trip_summary ............................ [OK in 0.32s]

Finished running 2 table models, 1 view model in 0 hours 0 minutes and 0.47 seconds (0.47s).

Completed successfully

Done. PASS=3 WARN=0 ERROR=0 SKIP=0 NO-OP=0 TOTAL=3
```

## Models Created

| Model | Type | Description |
|-------|------|-------------|
| stg_trips | View | Staging layer - reads cleaned parquet from Spark |
| payment_type_metrics | Table | Aggregated metrics by payment method |
| trip_summary | Table | Overall trip statistics and KPIs |

## Final Analytics Results

### Payment Type Metrics

```
| payment_type | payment_method | total_trips | total_revenue  | avg_fare | avg_distance_miles | avg_duration_mins | avg_passengers |
|--------------|----------------|-------------|----------------|----------|--------------------| ------------------|----------------|
| 1            | Credit card    | 2,411,051   | $44,991,747.27 | $18.66   | 3.44               | 15.63             | 1.38           |
| 2            | Cash           | 525,168     | $9,738,023.20  | $18.54   | 3.41               | 16.11             | 1.42           |
| 0            | Other          | 71,657      | $1,495,518.64  | $20.87   | 20.98              | 16.79             | 1.29           |
| 4            | Dispute        | 18,361      | $348,051.31    | $18.96   | 2.94               | 11.67             | 1.37           |
| 3            | No charge      | 13,313      | $212,889.05    | $15.99   | 2.31               | 9.61              | 1.43           |
```

### Trip Summary (Overall KPIs)

```
| total_trips | total_revenue  | average_fare | min_fare | max_fare  | total_distance_miles | avg_distance_miles | avg_trip_duration_mins | total_passengers | avg_passengers_per_trip |
|-------------|----------------|--------------|----------|-----------|----------------------|--------------------|------------------------|------------------|-------------------------|
| 3,039,550   | $56,786,229.47 | $18.68       | $0.01    | $1,160.10 | 11,660,776.46        | 3.84               | 15.69                  | 4,199,794        | 1.38                    |
```

## Business Metrics Produced

### Revenue Metrics
1. **Total Revenue**: $56,786,229.47
2. **Average Fare**: $18.68
3. **Revenue by Payment Type**: Credit card dominates with $45M (79%)

### Trip Metrics
4. **Total Trips**: 3,039,550
5. **Average Trip Distance**: 3.84 miles
6. **Average Trip Duration**: 15.69 minutes

### Category Analysis (Top-N)
7. **Top Payment Method by Volume**: Credit card (2.4M trips, 79%)
8. **Top Payment Method by Revenue**: Credit card ($45M, 79%)

## Output Location

- Database: `data/analytics/taxi.duckdb`
- Tables: `main.stg_trips`, `main.payment_type_metrics`, `main.trip_summary`
