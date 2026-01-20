# NYC Taxi Trip Analytics Platform

End-to-end data pipeline for analyzing NYC Yellow Taxi trip data. Built as a capstone project demonstrating data architecture across ingestion, processing, and analytics layers.

## Dataset

**NYC TLC Yellow Taxi Trip Records (January 2023)**

- Source: [NYC Taxi & Limousine Commission](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)
- Direct URL: https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2023-01.parquet
- Size: ~3 million records
- Format: Parquet (converted to CSV during ingestion)

The dataset contains trip-level records with pickup/dropoff times, distances, fares, and payment information.

## Technology Stack

| Category | Tool | Purpose |
|----------|------|---------|
| Orchestration | **Kedro** | Pipeline framework for data ingestion |
| Processing | **Apache Spark** | Distributed data transformations |
| Analytics | **dbt + DuckDB** | SQL-based analytics modeling |

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         DATA FLOW                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│    NYC TLC API (Parquet)                                        │
│           │                                                     │
│           ▼                                                     │
│    ┌─────────────┐                                              │
│    │   KEDRO     │  - Download raw data                         │
│    │  Ingestion  │  - Validate row count & columns              │
│    │  Pipeline   │  - Save to CSV                               │
│    └──────┬──────┘                                              │
│           │                                                     │
│           ▼                                                     │
│    data/raw/taxi_trips.csv                                      │
│           │                                                     │
│           ▼                                                     │
│    ┌─────────────┐                                              │
│    │   SPARK     │  - Filter invalid fares                      │
│    │  Transform  │  - Cast timestamps                           │
│    │    Job      │  - Calculate trip duration                   │
│    └──────┬──────┘  - Aggregate metrics                         │
│           │                                                     │
│           ▼                                                     │
│    data/intermediate/trips_cleaned.parquet                      │
│           │                                                     │
│           ▼                                                     │
│    ┌─────────────┐                                              │
│    │    dbt      │  - Payment type metrics                      │
│    │   Models    │  - Trip summary stats                        │
│    └──────┬──────┘                                              │
│           │                                                     │
│           ▼                                                     │
│    data/analytics/taxi.duckdb                                   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

## Project Structure

```
.
├── conf/
│   ├── base/
│   │   ├── catalog.yml       # Data catalog definitions
│   │   └── parameters.yml    # Pipeline parameters
│   └── local/
│       └── credentials.yml   # (empty - no auth needed)
├── data/
│   ├── raw/                  # Kedro output
│   ├── intermediate/         # Spark output
│   └── analytics/            # dbt output (DuckDB)
├── dbt/
│   ├── dbt_project.yml
│   ├── profiles.yml
│   └── models/
│       ├── stg_trips.sql           # Staging layer
│       ├── payment_type_metrics.sql # Payment analysis
│       └── trip_summary.sql         # Overall KPIs
├── results/
│   ├── 01_kedro_execution.md # Kedro pipeline logs
│   ├── 02_spark_execution.md # Spark job output
│   └── 03_dbt_execution.md   # dbt results
├── spark/
│   └── transform.py          # PySpark transformation script
├── src/
│   └── capstone/
│       ├── pipelines/
│       │   └── ingestion/    # Kedro ingestion pipeline
│       └── pipeline_registry.py
├── requirements.txt
└── pyproject.toml
```

## Setup

### Prerequisites

- Python 3.9+
- Java 8+ (for Spark)

### Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install the project package
pip install -e .
```

## Running the Pipeline

### Step 1: Ingest Data (Kedro)

```bash
kedro run --pipeline ingestion
```

This downloads the NYC taxi data, validates it (checks row count and required columns), and saves it to `data/raw/taxi_trips.csv`.

**Expected output:**
- Downloads ~3 million records
- Validates minimum 50,000 rows exist
- Confirms all required columns present
- Saves filtered columns to CSV

### Step 2: Transform Data (Spark)

```bash
python spark/transform.py
```

Spark reads the raw CSV and applies these transformations:
1. **Filtering**: Removes trips with fare_amount <= 0
2. **Type casting**: Converts datetime strings to timestamps
3. **Derived column**: Calculates `trip_duration_minutes`
4. **Aggregation**: Groups by payment type with summary stats

**Expected output:**
- Cleaned trip data: `data/intermediate/trips_cleaned.parquet`
- Aggregated metrics: `data/intermediate/trip_metrics.parquet`

### Step 3: Build Analytics (dbt)

```bash
cd dbt
dbt run --profiles-dir .
```

dbt creates the final analytics tables in DuckDB:
- `stg_trips`: Staging view over parquet data
- `payment_type_metrics`: Metrics by payment method
- `trip_summary`: Overall dataset KPIs

To query results:
```bash
dbt show --select payment_type_metrics --profiles-dir .
```

## Final Analytics

### Metrics Produced

The pipeline produces these business-level metrics:

**Payment Type Analysis** (`payment_type_metrics`):
- Total trips per payment method
- Total revenue by payment type
- Average fare, distance, and duration
- Passenger count averages

**Overall Summary** (`trip_summary`):
- Total trips processed
- Total and average revenue
- Distance and duration statistics
- Passenger totals

### Sample Output

Payment type breakdown:
```
| payment_type | payment_method | total_trips | total_revenue  | avg_fare |
|--------------|----------------|-------------|----------------|----------|
| 1            | Credit card    | 2,411,051   | $44,991,747.27 | $18.66   |
| 2            | Cash           | 525,168     | $9,738,023.20  | $18.54   |
| 0            | Other          | 71,657      | $1,495,518.64  | $20.87   |
| 4            | Dispute        | 18,361      | $348,051.31    | $18.96   |
| 3            | No charge      | 13,313      | $212,889.05    | $15.99   |
```

Overall summary:
```
| total_trips | total_revenue  | average_fare | avg_distance | avg_duration |
|-------------|----------------|--------------|--------------|--------------|
| 3,039,550   | $56,786,229.47 | $18.68       | 3.84 miles   | 15.69 mins   |
```

## Execution Results

Detailed execution logs for each pipeline stage are available in the `results/` folder:

| Stage | Log File | Description |
|-------|----------|-------------|
| Kedro | [01_kedro_execution.md](results/01_kedro_execution.md) | Ingestion pipeline logs |
| Spark | [02_spark_execution.md](results/02_spark_execution.md) | Transformation job output |
| dbt | [03_dbt_execution.md](results/03_dbt_execution.md) | Analytics model results |

### Key Execution Metrics

| Stage | Records In | Records Out | Duration |
|-------|------------|-------------|----------|
| Kedro Ingestion | - | 3,066,766 | 17 sec |
| Spark Transform | 3,066,766 | 3,039,550 | ~30 sec |
| dbt Analytics | 3,039,550 | 3 models | 0.5 sec |

## Notes

- All processing runs locally (no cloud services required)
- DuckDB is used as the analytics database for simplicity
- The pipeline is idempotent - running it multiple times produces the same results
