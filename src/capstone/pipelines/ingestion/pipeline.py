"""
Ingestion pipeline definition.
Wires together the ingestion nodes into a Kedro pipeline.
"""
from kedro.pipeline import Pipeline, node, pipeline

from .nodes import download_taxi_data, validate_data, save_as_csv


def create_pipeline(**kwargs) -> Pipeline:
    """Create the ingestion pipeline."""
    return pipeline([
        node(
            func=download_taxi_data,
            inputs="params:taxi_data_url",
            outputs="downloaded_data",
            name="download_data",
        ),
        node(
            func=validate_data,
            inputs=[
                "downloaded_data",
                "params:min_row_count",
                "params:required_columns",
            ],
            outputs="validated_data",
            name="validate_data",
        ),
        node(
            func=save_as_csv,
            inputs={
                "df": "validated_data",
                "output_path": "params:output_csv_path",
            },
            outputs=None,
            name="save_raw_csv",
        ),
    ])
