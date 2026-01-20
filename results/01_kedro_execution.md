# Kedro Pipeline Execution Log

## Command
```bash
kedro run --pipeline ingestion
```

## Execution Output

```
[01/20/26 12:43:07] INFO     Kedro project e2e-dpp

INFO     Using synchronous mode for loading and saving data.

INFO     Loading data from params:taxi_data_url (MemoryDataset)...
INFO     Running node: download_data: download_taxi_data() ->
INFO     Downloading data from https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2023-01.parquet

[01/20/26 12:43:19] INFO     Downloaded 3066766 records
INFO     Saving data to downloaded_data (MemoryDataset)...
INFO     Completed node: download_data
INFO     Completed 1 out of 3 tasks

INFO     Loading data from downloaded_data (MemoryDataset)...
INFO     Loading data from params:min_row_count (MemoryDataset)...
INFO     Loading data from params:required_columns (MemoryDataset)...
INFO     Running node: validate_data: validate_data() ->
INFO     Row count check passed: 3066766 >= 50000
INFO     Column check passed: all 6 required columns present
INFO     Saving data to validated_data (MemoryDataset)...
INFO     Completed node: validate_data
INFO     Completed 2 out of 3 tasks

INFO     Loading data from validated_data (MemoryDataset)...
INFO     Loading data from params:output_csv_path (MemoryDataset)...
INFO     Running node: save_raw_csv: save_as_csv() -> None

[01/20/26 12:43:30] INFO     Saved 3066766 records to data/raw/taxi_trips.csv
INFO     Completed node: save_raw_csv
INFO     Completed 3 out of 3 tasks
INFO     Pipeline execution completed successfully in 17.0 sec.
```

## Summary

| Metric | Value |
|--------|-------|
| Records downloaded | 3,066,766 |
| Validation: Row count | PASSED (3,066,766 >= 50,000) |
| Validation: Required columns | PASSED (6/6 columns present) |
| Output file | data/raw/taxi_trips.csv |
| Output size | 162 MB |
| Execution time | 17.0 seconds |

## Pipeline Nodes Executed

1. **download_data** - Downloaded parquet from NYC TLC public dataset
2. **validate_data** - Validated row count and required columns
3. **save_raw_csv** - Saved subset of columns to CSV for Spark processing
