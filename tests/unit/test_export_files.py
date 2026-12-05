import pandas as pd
import pytest

from src.load import export_files

from src.transform.transform_locations import (
    transform_locations,
)


pytestmark = pytest.mark.unit


def test_export_creates_files(
    sample_locations,
    tmp_path,
    monkeypatch,
):

    monkeypatch.setattr(
        export_files,
        "OUTPUT_DIR",
        tmp_path,
    )

    df = transform_locations(
        sample_locations
    )

    files = export_files.export_locations(df)

    assert files["csv"].exists()
    assert files["parquet"].exists()

    assert files["csv"].stat().st_size > 0
    assert files["parquet"].stat().st_size > 0


def test_csv_content(
    sample_locations,
    tmp_path,
    monkeypatch,
):

    monkeypatch.setattr(
        export_files,
        "OUTPUT_DIR",
        tmp_path,
    )

    original = transform_locations(
        sample_locations
    )

    files = export_files.export_locations(
        original
    )

    result = pd.read_csv(
        files["csv"],
        dtype={"codigo_provincia": "string"},
        parse_dates=["fecha_procesamiento"],
    )

    pd.testing.assert_frame_equal(
        original,
        result,
        check_dtype=False,
        check_exact=False,
        rtol=1e-9,
        atol=1e-9,
    )


def test_parquet_content(
    sample_locations,
    tmp_path,
    monkeypatch,
):

    monkeypatch.setattr(
        export_files,
        "OUTPUT_DIR",
        tmp_path,
    )

    original = transform_locations(
        sample_locations
    )

    files = export_files.export_locations(
        original
    )

    result = pd.read_parquet(
        files["parquet"]
    )

    pd.testing.assert_frame_equal(
        original,
        result,
    )


def test_csv_and_parquet_are_equivalent(
    sample_locations,
    tmp_path,
    monkeypatch,
):

    monkeypatch.setattr(
        export_files,
        "OUTPUT_DIR",
        tmp_path,
    )

    original = transform_locations(
        sample_locations
    )

    files = export_files.export_locations(
        original
    )

    csv_df = pd.read_csv(
        files["csv"],
        dtype={"codigo_provincia": "string"},
        parse_dates=["fecha_procesamiento"],
    )

    parquet_df = pd.read_parquet(
        files["parquet"]
    )

    pd.testing.assert_frame_equal(
        csv_df,
        parquet_df,
        check_dtype=False,
        check_exact=False,
        rtol=1e-9,
        atol=1e-9,
    )
