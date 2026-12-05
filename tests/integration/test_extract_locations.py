import pandas as pd
import pytest

from src.extract.extract_locations import (
    extract_locations,
)

from src.validation.validate_locations import (
    validate_locations,
)

from src.utils.database import close_engine


pytestmark = pytest.mark.integration


@pytest.fixture
def locations():

    try:
        yield extract_locations()

    finally:
        close_engine()


def test_extraction_returns_dataframe(locations):

    assert isinstance(
        locations,
        pd.DataFrame,
    )


def test_expected_number_of_rows(locations):

    assert len(locations) == 10


def test_expected_columns(locations):

    expected = {
        "id_localidad",
        "nombre",
        "provincia",
        "latitud",
        "longitud",
    }

    assert set(locations.columns) == expected


def test_extracted_data_is_valid(locations):

    validate_locations(locations)


def test_province_distribution(locations):

    distribution = (
        locations.groupby("provincia")
        .size()
        .to_dict()
    )

    assert distribution == {
        "Chaco": 5,
        "Corrientes": 5,
    }
