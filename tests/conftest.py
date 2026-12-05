import pandas as pd
import pytest


@pytest.fixture
def sample_locations():
    """
    Dataset valido de localidades para pruebas.
    """

    return pd.DataFrame({
        "id_localidad": [1, 2, 3, 4],

        "nombre": [
            "Corrientes Capital",
            "Goya",
            "Resistencia",
            "Charata",
        ],

        "provincia": [
            "Corrientes",
            "Corrientes",
            "Chaco",
            "Chaco",
        ],

        "latitud": [
            -27.4692,
            -29.1400,
            -27.4514,
            -27.2144,
        ],

        "longitud": [
            -58.8341,
            -59.2626,
            -58.9867,
            -61.1870,
        ],
    })


@pytest.fixture
def database_environment(monkeypatch):
    """
    Configuracion ficticia para pruebas unitarias.
    No utiliza credenciales reales.
    """

    monkeypatch.setenv(
        "POSTGRES_DB", "test_database"
    )

    monkeypatch.setenv(
        "POSTGRES_USER", "test_user"
    )

    monkeypatch.setenv(
        "POSTGRES_PASSWORD", "test_password"
    )

    monkeypatch.setenv(
        "POSTGRES_HOST", "localhost"
    )

    monkeypatch.setenv(
        "POSTGRES_PORT", "5433"
    )
