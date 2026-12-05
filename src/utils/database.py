import os
import logging

from pathlib import Path
from functools import lru_cache

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL, Engine


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")

logger = logging.getLogger(__name__)


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

def get_database_url() -> URL:
    """
    Construye la URL de conexión a PostgreSQL
    utilizando variables de entorno.
    """

    required_variables = [
        "POSTGRES_DB",
        "POSTGRES_USER",
        "POSTGRES_PASSWORD",
    ]

    missing_variables = [
        variable
        for variable in required_variables
        if not os.getenv(variable)
    ]

    if missing_variables:
        raise RuntimeError(
            "Faltan variables de entorno: "
            + ", ".join(missing_variables)
        )

    return URL.create(
        drivername="postgresql+psycopg",
        username=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        host=os.getenv("POSTGRES_HOST", "127.0.0.1"),
        port=int(os.getenv("POSTGRES_PORT", "5433")),
        database=os.environ["POSTGRES_DB"],
    )


# ==========================================
# DATABASE ENGINE
# ==========================================

@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """
    Crea y reutiliza un motor SQLAlchemy
    dentro del proceso actual.
    """

    database_url = get_database_url()

    logger.info(
        "Configurando PostgreSQL: %s:%s/%s",
        database_url.host,
        database_url.port,
        database_url.database,
    )

    return create_engine(
        database_url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=5,
        pool_timeout=30,
        pool_recycle=1800,
        connect_args={
            "connect_timeout": 5,
        },
    )


# ==========================================
# DATABASE CLEANUP
# ==========================================

def close_engine() -> None:
    """
    Libera el pool del motor y limpia la cache.
    Ejecutar cuando ya no se necesiten conexiones.
    """

    if get_engine.cache_info().currsize > 0:
        engine = get_engine()
        engine.dispose()
        get_engine.cache_clear()
