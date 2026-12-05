import pytest

from src.utils.database import (
    get_database_url,
    get_engine,
    close_engine,
)


pytestmark = pytest.mark.unit


def test_database_url(database_environment):

    url = get_database_url()

    assert url.drivername == "postgresql+psycopg"
    assert url.username == "test_user"
    assert url.database == "test_database"
    assert url.host == "localhost"
    assert url.port == 5433


def test_password_is_hidden(database_environment):

    url = get_database_url()

    safe_url = url.render_as_string(
        hide_password=True
    )

    assert "test_password" not in safe_url
    assert "***" in safe_url


@pytest.mark.parametrize(
    "variable",
    [
        "POSTGRES_DB",
        "POSTGRES_USER",
        "POSTGRES_PASSWORD",
    ],
)
def test_missing_required_variable(
    database_environment,
    monkeypatch,
    variable,
):

    monkeypatch.delenv(
        variable,
        raising=False,
    )

    with pytest.raises(
        RuntimeError,
        match=variable,
    ):
        get_database_url()


def test_invalid_port(
    database_environment,
    monkeypatch,
):

    monkeypatch.setenv(
        "POSTGRES_PORT",
        "invalid_port",
    )

    with pytest.raises(ValueError):
        get_database_url()


def test_engine_is_reused(database_environment):

    close_engine()

    try:
        engine_a = get_engine()
        engine_b = get_engine()

        assert engine_a is engine_b

    finally:
        close_engine()


def test_close_engine_clears_cache(
    database_environment,
):

    close_engine()

    try:
        engine_a = get_engine()

        close_engine()

        engine_b = get_engine()

        assert engine_a is not engine_b

    finally:
        close_engine()
