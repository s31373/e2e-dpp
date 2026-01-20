"""
Ingestion pipeline nodes for NYC taxi data.
"""
import logging
from typing import List

import pandas as pd
import requests
from io import BytesIO

logger = logging.getLogger(__name__)


def download_taxi_data(url: str) -> pd.DataFrame:
    """
    Download taxi trip data from NYC TLC public dataset.

    Args:
        url: URL to the parquet file

    Returns:
        DataFrame with taxi trip records
    """
    logger.info(f"Downloading data from {url}")

    response = requests.get(url, timeout=120)
    response.raise_for_status()

    # NYC TLC provides parquet files, read directly
    df = pd.read_parquet(BytesIO(response.content))

    logger.info(f"Downloaded {len(df)} records")
    return df


def validate_data(
    df: pd.DataFrame,
    min_rows: int,
    required_cols: List[str]
) -> pd.DataFrame:
    """
    Validate that the data meets minimum requirements.

    Checks:
    - Row count above threshold
    - Required columns present

    Args:
        df: Input dataframe
        min_rows: Minimum required rows
        required_cols: List of columns that must exist

    Returns:
        Validated dataframe (unchanged if validation passes)

    Raises:
        ValueError: If validation fails
    """
    # Check row count
    row_count = len(df)
    if row_count < min_rows:
        raise ValueError(
            f"Data has only {row_count} rows, need at least {min_rows}"
        )
    logger.info(f"Row count check passed: {row_count} >= {min_rows}")

    # Check columns
    missing = set(required_cols) - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    logger.info(f"Column check passed: all {len(required_cols)} required columns present")

    return df


def save_as_csv(df: pd.DataFrame, output_path: str) -> None:
    """
    Save validated data to CSV for downstream processing.

    Args:
        df: Validated dataframe
        output_path: Path to save CSV file
    """
    # Select only the columns we need for the analysis
    cols_to_keep = [
        'tpep_pickup_datetime',
        'tpep_dropoff_datetime',
        'passenger_count',
        'trip_distance',
        'fare_amount',
        'payment_type'
    ]

    df_subset = df[cols_to_keep].copy()
    df_subset.to_csv(output_path, index=False)
    logger.info(f"Saved {len(df_subset)} records to {output_path}")
