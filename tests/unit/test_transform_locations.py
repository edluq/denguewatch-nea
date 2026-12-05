import pandas as pd
import pytest

from src.transform.transform_locations import (
    transform_locations,
)


pytestmark = pytest.mark.unit


def test_row_count_is_preserved(sample_locations):

    result = transform_locations(
        sample_locations
    )

    assert len(result) == len(sample_locations)


def test_expected_columns(sample_locations):

    result = transform_locations(
        sample_locations
    )

    expected_columns = {
        "id_localidad",
        "nombre",
        "provincia",
        "latitud",
        "longitud",
        "codigo_provincia",
        "region",
        "pais",
        "fuente",
        "fecha_procesamiento",
    }

    assert set(result.columns) == expected_columns


def test_province_codes(sample_locations):

    result = transform_locations(
        sample_locations
    )

    expected = {
        "Corrientes": "18",
        "Chaco": "22",
    }

    for province, code in expected.items():

        values = result.loc[
            result["provincia"] == province,
            "codigo_provincia",
        ]

        assert not values.empty
        assert values.eq(code).all()


def test_geographic_metadata(sample_locations):

    result = transform_locations(
        sample_locations
    )

    assert result["region"].eq("NEA").all()
    assert result["pais"].eq("Argentina").all()


def test_source_metadata(sample_locations):

    result = transform_locations(
        sample_locations
    )

    assert result["fuente"].eq(
        "sandbox.postgis_lab"
    ).all()


def test_processing_timestamp(sample_locations):

    result = transform_locations(
        sample_locations
    )

    assert result[
        "fecha_procesamiento"
    ].notna().all()

    assert str(
        result["fecha_procesamiento"].dt.tz
    ) == "UTC"


def test_original_dataframe_is_not_modified(
    sample_locations,
):

    original = sample_locations.copy(deep=True)

    transform_locations(sample_locations)

    pd.testing.assert_frame_equal(
        sample_locations,
        original,
    )


def test_names_are_trimmed(sample_locations):

    df = sample_locations.copy()

    df.loc[0, "nombre"] = (
        "  Corrientes Capital  "
    )

    result = transform_locations(df)

    name = result.loc[
        result["id_localidad"] == 1,
        "nombre",
    ].iloc[0]

    assert name == "Corrientes Capital"


def test_coordinates_are_numeric(
    sample_locations,
):

    df = sample_locations.copy()

    df["latitud"] = df["latitud"].astype(str)
    df["longitud"] = df["longitud"].astype(str)

    result = transform_locations(df)

    assert pd.api.types.is_numeric_dtype(
        result["latitud"]
    )

    assert pd.api.types.is_numeric_dtype(
        result["longitud"]
    )
