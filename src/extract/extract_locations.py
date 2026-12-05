import logging

import pandas as pd

from sqlalchemy import text
from src.utils.database import get_engine


logger = logging.getLogger(__name__)


def extract_locations() -> pd.DataFrame:
    """
    Extrae las localidades del laboratorio PostGIS.
    """

    logger.info("Starting locations extraction")

    engine = get_engine()

    query = text("""
        SELECT
            id_localidad,
            nombre,
            provincia,
            ST_Y(ubicacion) AS latitud,
            ST_X(ubicacion) AS longitud
        FROM sandbox.localidades
        ORDER BY provincia, nombre
    """)

    with engine.connect() as connection:

        df = pd.read_sql_query(
            query,
            connection,
        )

    logger.info(
        "Extraction completed: %s rows, %s columns",
        df.shape[0],
        df.shape[1],
    )

    return df
