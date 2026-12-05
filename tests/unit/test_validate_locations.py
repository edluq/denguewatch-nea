import pytest

from src.validation.validate_locations import (
    validate_locations,
)


pytestmark = pytest.mark.unit


def test_valid_dataset(sample_locations):

    validate_locations(sample_locations)


def test_empty_dataset(sample_locations):

    df = sample_locations.iloc[0:0].copy()

    with pytest.raises(
        ValueError,
        match="Dataset is empty",
    ):
        validate_locations(df)


@pytest.mark.parametrize(
    "column",
    [
        "id_localidad",
        "nombre",
        "provincia",
        "latitud",
        "longitud",
    ],
)
def test_missing_column(
    sample_locations,
    column,
):

    df = sample_locations.drop(
        columns=[column]
    )

    with pytest.raises(
        ValueError,
        match="Missing columns",
    ):
        validate_locations(df)


def test_duplicate_ids(sample_locations):

    df = sample_locations.copy()

    df.loc[1, "id_localidad"] = (
        df.loc[0, "id_localidad"]
    )

    with pytest.raises(
        ValueError,
        match="Data validation failed",
    ):
        validate_locations(df)


def test_duplicate_locations(sample_locations):

    df = sample_locations.copy()

    df.loc[1, "nombre"] = df.loc[0, "nombre"]
    df.loc[1, "provincia"] = df.loc[0, "provincia"]

    with pytest.raises(ValueError):
        validate_locations(df)


@pytest.mark.parametrize(
    "latitude",
    [-91, 91, 150],
)
def test_invalid_latitude(
    sample_locations,
    latitude,
):

    df = sample_locations.copy()

    df.loc[0, "latitud"] = latitude

    with pytest.raises(ValueError):
        validate_locations(df)


@pytest.mark.parametrize(
    "longitude",
    [-181, 181, 250],
)
def test_invalid_longitude(
    sample_locations,
    longitude,
):

    df = sample_locations.copy()

    df.loc[0, "longitud"] = longitude

    with pytest.raises(ValueError):
        validate_locations(df)


def test_invalid_province(sample_locations):

    df = sample_locations.copy()

    df.loc[0, "provincia"] = "Buenos Aires"

    with pytest.raises(ValueError):
        validate_locations(df)


def test_empty_name(sample_locations):

    df = sample_locations.copy()

    df.loc[0, "nombre"] = "   "

    with pytest.raises(ValueError):
        validate_locations(df)


def test_null_value(sample_locations):

    df = sample_locations.copy()

    df.loc[0, "latitud"] = None

    with pytest.raises(ValueError):
        validate_locations(df)
