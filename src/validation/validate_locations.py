import logging

import pandas as pd


logger = logging.getLogger(__name__)


REQUIRED_COLUMNS = {
    "id_localidad",
    "nombre",
    "provincia",
    "latitud",
    "longitud",
}


ALLOWED_PROVINCES = {
    "Corrientes",
    "Chaco",
}


def validate_locations(df: pd.DataFrame) -> None:
    """
    Valida la estructura y calidad del dataset.

    Genera una excepcion si alguna regla falla.
    """

    logger.info("Starting data validation")

    errors = []

    # 1. Verificar que existan registros
    if df.empty:
        raise ValueError("Dataset is empty")

    # 2. Verificar columnas obligatorias
    missing_columns = REQUIRED_COLUMNS - set(df.columns)

    if missing_columns:
        raise ValueError(
            "Missing columns: "
            + ", ".join(sorted(missing_columns))
        )

    # 3. Verificar valores nulos
    null_values = df[list(REQUIRED_COLUMNS)].isna().sum()

    for column, total in null_values.items():

        if total > 0:
            errors.append(
                f"{column}: {total} null values"
            )

    # 4. Verificar identificadores duplicados
    duplicated_ids = df["id_localidad"].duplicated().sum()

    if duplicated_ids > 0:
        errors.append(
            f"Duplicated IDs: {duplicated_ids}"
        )

    # 5. Verificar localidades duplicadas
    duplicated_locations = df.duplicated(
        subset=["nombre", "provincia"]
    ).sum()

    if duplicated_locations > 0:
        errors.append(
            f"Duplicated locations: {duplicated_locations}"
        )

    # 6. Verificar latitud
    latitude = pd.to_numeric(
        df["latitud"],
        errors="coerce",
    )

    invalid_latitudes = (
        ~latitude.between(-90, 90)
    ).sum()

    if invalid_latitudes > 0:
        errors.append(
            f"Invalid latitudes: {invalid_latitudes}"
        )

    # 7. Verificar longitud
    longitude = pd.to_numeric(
        df["longitud"],
        errors="coerce",
    )

    invalid_longitudes = (
        ~longitude.between(-180, 180)
    ).sum()

    if invalid_longitudes > 0:
        errors.append(
            f"Invalid longitudes: {invalid_longitudes}"
        )

    # 8. Verificar provincias permitidas
    invalid_provinces = (
        ~df["provincia"].isin(ALLOWED_PROVINCES)
    ).sum()

    if invalid_provinces > 0:
        errors.append(
            f"Invalid provinces: {invalid_provinces}"
        )

    # 9. Verificar nombres vacios
    empty_names = (
        df["nombre"]
        .astype("string")
        .str.strip()
        .eq("")
        .sum()
    )

    if empty_names > 0:
        errors.append(
            f"Empty location names: {empty_names}"
        )

    # 10. Evaluar resultado
    if errors:

        for error in errors:
            logger.error(error)

        raise ValueError(
            f"Data validation failed: {len(errors)} rules"
        )

    logger.info(
        "Data validation completed successfully: %s rows",
        len(df),
    )
