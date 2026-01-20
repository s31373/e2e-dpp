"""Project pipelines registry."""
from typing import Dict
from kedro.pipeline import Pipeline

from capstone.pipelines.ingestion import create_pipeline as ingestion_pipeline


def register_pipelines() -> Dict[str, Pipeline]:
    """Register the project pipelines.

    Returns:
        A mapping from pipeline names to Pipeline objects.
    """
    ingestion = ingestion_pipeline()

    return {
        "ingestion": ingestion,
        "__default__": ingestion,
    }
