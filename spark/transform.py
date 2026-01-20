"""
Spark transformation script for NYC taxi trip data.

Run from project root:
    python spark/transform.py
"""
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import TimestampType


def create_spark_session():
    """Initialize local Spark session."""
    return (
        SparkSession.builder
        .appName("TaxiTripTransform")
        .master("local[*]")
        .config("spark.driver.memory", "4g")
        .getOrCreate()
    )


def load_raw_data(spark, input_path):
    """Load raw CSV data."""
    df = spark.read.csv(
        input_path,
        header=True,
        inferSchema=True
    )
    print(f"Loaded {df.count()} raw records")
    return df


def apply_transformations(df):
    """
    Apply required transformations:
    1. Filter invalid fares
    2. Cast datetime columns
    3. Create derived columns
    """
    # 1. FILTERING: remove invalid fare amounts
    df_clean = df.filter(F.col("fare_amount") > 0)
    print(f"After filtering invalid fares: {df_clean.count()} records")

    # 2. TYPE CASTING: ensure datetime columns are proper timestamps
    df_typed = df_clean.withColumn(
        "pickup_ts",
        F.col("tpep_pickup_datetime").cast(TimestampType())
    ).withColumn(
        "dropoff_ts",
        F.col("tpep_dropoff_datetime").cast(TimestampType())
    )

    # 3. DERIVED COLUMN: calculate trip duration in minutes
    df_with_duration = df_typed.withColumn(
        "trip_duration_minutes",
        (F.unix_timestamp("dropoff_ts") - F.unix_timestamp("pickup_ts")) / 60
    )

    # Filter out trips with unrealistic durations (negative or > 24 hours)
    df_final = df_with_duration.filter(
        (F.col("trip_duration_minutes") > 0) &
        (F.col("trip_duration_minutes") < 1440)
    )

    print(f"After duration filter: {df_final.count()} records")
    return df_final


def compute_aggregations(df):
    """
    Aggregate by payment type:
    - total_trips
    - avg_fare
    - avg_distance
    - avg_duration
    """
    metrics = df.groupBy("payment_type").agg(
        F.count("*").alias("total_trips"),
        F.round(F.avg("fare_amount"), 2).alias("avg_fare"),
        F.round(F.avg("trip_distance"), 2).alias("avg_distance"),
        F.round(F.avg("trip_duration_minutes"), 2).alias("avg_duration_mins")
    ).orderBy("payment_type")

    return metrics


def main():
    """Run the transformation pipeline."""
    input_path = "data/raw/taxi_trips.csv"
    output_path = "data/intermediate/trip_metrics.parquet"

    spark = create_spark_session()

    try:
        # Load
        raw_df = load_raw_data(spark, input_path)

        # Transform
        transformed_df = apply_transformations(raw_df)

        # Aggregate
        metrics_df = compute_aggregations(transformed_df)

        # Show results
        print("\n=== Trip Metrics by Payment Type ===")
        metrics_df.show(truncate=False)

        # Save
        metrics_df.write.mode("overwrite").parquet(output_path)
        print(f"\nMetrics saved to {output_path}")

        # Also save detailed trips for dbt
        detail_output = "data/intermediate/trips_cleaned.parquet"
        transformed_df.select(
            "payment_type",
            "fare_amount",
            "trip_distance",
            "trip_duration_minutes",
            "passenger_count"
        ).write.mode("overwrite").parquet(detail_output)
        print(f"Detailed data saved to {detail_output}")

    finally:
        spark.stop()


if __name__ == "__main__":
    main()
