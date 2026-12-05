import logging

from pathlib import Path

import pandas as pd


logger = logging.getLogger(__name__)


BASE_DIR = Path(__file__).resolve().parents[2]

OUTPUT_DIR = BASE_DIR / "data" / "sandbox"


def export_locations(df: pd.DataFrame) -> dict:
    """
    Exporta el dataset a CSV y Parquet.
    """

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    csv_path = OUTPUT_DIR / "localidades_demo.csv"

    parquet_path = (
        OUTPUT_DIR / "localidades_demo.parquet"
    )

    # Exportar CSV
    df.to_csv(
        csv_path,
        index=False,
        encoding="utf-8",
    )

    logger.info(
        "CSV exported: %s",
        csv_path.name,
    )

    # Exportar Parquet
    df.to_parquet(
        parquet_path,
        engine="pyarrow",
        compression="snappy",
        index=False,
    )

    logger.info(
        "Parquet exported: %s",
        parquet_path.name,
    )

    return {
        "csv": csv_path,
        "parquet": parquet_path,
    }
