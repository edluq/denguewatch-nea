import logging

import pandas as pd


logger = logging.getLogger(__name__)


PROVINCE_CODES = {
    "Corrientes": "18",
    "Chaco": "22",
}


def transform_locations(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Limpia y enriquece los datos geograficos.
    """

    logger.info("Starting data transformation")

    # Evitar modificar el DataFrame original
    result = df.copy()

    # Normalizar cadenas de texto
    result["nombre"] = (
        result["nombre"]
        .astype("string")
        .str.strip()
    )

    result["provincia"] = (
        result["provincia"]
        .astype("string")
        .str.strip()
    )

    # Convertir coordenadas a valores numericos
    result["latitud"] = pd.to_numeric(
        result["latitud"],
        errors="raise",
    )

    result["longitud"] = pd.to_numeric(
        result["longitud"],
        errors="raise",
    )

    # Agregar codigo provincial
    result["codigo_provincia"] = (
        result["provincia"]
        .map(PROVINCE_CODES)
        .astype("string")
    )

    # Agregar informacion geografica
    result["region"] = "NEA"
    result["pais"] = "Argentina"

    # Agregar metadata del procesamiento
    result["fuente"] = "sandbox.postgis_lab"

    result["fecha_procesamiento"] = (
        pd.Timestamp.now(tz="UTC")
    )

    # Ordenar registros
    result = result.sort_values(
        by=["provincia", "nombre"]
    ).reset_index(drop=True)

    logger.info(
        "Transformation completed: %s rows, %s columns",
        result.shape[0],
        result.shape[1],
    )

    return result
