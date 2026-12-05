import pandas as pd
import pytest

from scripts.run_locations_pipeline import main

from src.load import export_files


pytestmark = pytest.mark.e2e


def test_complete_pipeline(
    tmp_path,
    monkeypatch,
):

    monkeypatch.setattr(
        export_files,
        "OUTPUT_DIR",
        tmp_path,
    )

    exit_code = main()

    assert exit_code == 0

    csv_path = (
        tmp_path / "localidades_demo.csv"
    )

    parquet_path = (
        tmp_path / "localidades_demo.parquet"
    )

    assert csv_path.exists()
    assert parquet_path.exists()

    csv_df = pd.read_csv(
        csv_path,
        dtype={"codigo_provincia": "string"},
        parse_dates=["fecha_procesamiento"],
    )

    parquet_df = pd.read_parquet(
        parquet_path
    )

    assert csv_df.shape == (10, 10)
    assert parquet_df.shape == (10, 10)

    assert not parquet_df.isna().any().any()

    pd.testing.assert_frame_equal(
        csv_df,
        parquet_df,
        check_dtype=False,
        check_exact=False,
        rtol=1e-9,
        atol=1e-9,
    )
