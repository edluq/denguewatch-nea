import pytest

from sqlalchemy import text

from src.utils.database import (
    get_engine,
    close_engine,
    get_database_url,
)


pytestmark = pytest.mark.integration


@pytest.fixture
def connection():

    engine = get_engine()

    try:
        with engine.connect() as conn:
            yield conn

    finally:
        close_engine()


def test_database_connection(connection):

    result = connection.execute(
        text("SELECT 1")
    ).scalar_one()

    assert result == 1


def test_current_database(connection):

    database = connection.execute(
        text("SELECT current_database()")
    ).scalar_one()

    assert database == get_database_url().database


def test_current_user(connection):

    user = connection.execute(
        text("SELECT current_user")
    ).scalar_one()

    assert user == get_database_url().username


def test_postgis_extension(connection):

    installed = connection.execute(
        text("""
            SELECT EXISTS (
                SELECT 1
                FROM pg_extension
                WHERE extname = 'postgis'
            )
        """)
    ).scalar_one()

    assert installed is True


def test_required_schemas(connection):

    required = {
        "bronze",
        "silver",
        "gold",
        "audit",
    }

    schemas = set(
        connection.execute(
            text("""
                SELECT schema_name
                FROM information_schema.schemata
            """)
        ).scalars().all()
    )

    assert required.issubset(schemas)


def test_spatial_query(connection):

    distance = connection.execute(
        text("""
            SELECT ST_Distance(
                ST_SetSRID(
                    ST_MakePoint(-58.8341, -27.4692),
                    4326
                )::geography,

                ST_SetSRID(
                    ST_MakePoint(-58.9867, -27.4514),
                    4326
                )::geography
            ) / 1000
        """)
    ).scalar_one()

    assert 14 < distance < 17
