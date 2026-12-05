
"""
DengueWatch NEA
PostgreSQL and PostGIS infrastructure health check.

Exit codes:
    0: Infrastructure is healthy.
    1: Infrastructure is unhealthy.
"""

import sys
import time
import logging

from sqlalchemy import text
from sqlalchemy.exc import OperationalError, SQLAlchemyError

from src.utils.database import (
    get_database_url,
    get_engine,
    close_engine,
)


# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)


# Required database schemas
REQUIRED_SCHEMAS = {
    "bronze",
    "silver",
    "gold",
    "audit",
}


def main() -> int:
    """Execute PostgreSQL infrastructure health checks."""

    start_time = time.perf_counter()
    current_check = "Initialization"

    logger.info("=" * 65)
    logger.info("DENGUEWATCH NEA - DATABASE HEALTH CHECK")
    logger.info("=" * 65)

    try:

        # 1. Database configuration
        current_check = "Database configuration"

        database_url = get_database_url()

        logger.info(
            "Database URL: %s",
            database_url.render_as_string(
                hide_password=True
            ),
        )

        logger.info("[OK] Database configuration")

        # 2. SQLAlchemy connection
        current_check = "Database connection"

        engine = get_engine()

        with engine.connect() as connection:

            logger.info("[OK] Database connection established")

            # 3. Basic SQL query
            current_check = "Basic SQL query"

            result = connection.execute(
                text("SELECT 1")
            ).scalar_one()

            if result != 1:
                raise RuntimeError(
                    "Unexpected SELECT 1 result"
                )

            logger.info("[OK] SELECT 1")

            # 4. Database identity
            current_check = "Database identity"

            current_database = connection.execute(
                text("SELECT current_database()")
            ).scalar_one()

            if current_database != database_url.database:
                raise RuntimeError(
                    "Connected to an unexpected database"
                )

            logger.info(
                "[OK] Database: %s",
                current_database,
            )

            # 5. Database user
            current_check = "Database user"

            current_user = connection.execute(
                text("SELECT current_user")
            ).scalar_one()

            if current_user != database_url.username:
                raise RuntimeError(
                    "Connected with an unexpected user"
                )

            logger.info(
                "[OK] Database user: %s",
                current_user,
            )

            # 6. PostgreSQL version
            current_check = "PostgreSQL version"

            postgres_version = connection.execute(
                text("SHOW server_version")
            ).scalar_one()

            logger.info(
                "[OK] PostgreSQL: %s",
                postgres_version,
            )

            # 7. PostGIS extension
            current_check = "PostGIS extension"

            postgis_version = connection.execute(
                text("SELECT PostGIS_Version()")
            ).scalar_one()

            logger.info(
                "[OK] PostGIS: %s",
                postgis_version,
            )

            # 8. Required schemas
            current_check = "Required schemas"

            schemas = set(
                connection.execute(
                    text(
                        """
                        SELECT schema_name
                        FROM information_schema.schemata
                        """
                    )
                ).scalars().all()
            )

            missing_schemas = REQUIRED_SCHEMAS - schemas

            if missing_schemas:
                raise RuntimeError(
                    "Missing schemas: "
                    + ", ".join(sorted(missing_schemas))
                )

            for schema in sorted(REQUIRED_SCHEMAS):
                logger.info(
                    "[OK] Schema: %s",
                    schema,
                )

            # 9. PostGIS spatial query
            current_check = "Spatial query"

            spatial_result = connection.execute(
                text(
                    """
                    SELECT ST_AsText(
                        ST_SetSRID(
                            ST_MakePoint(
                                -58.8341,
                                -27.4692
                            ),
                            4326
                        )
                    )
                    """
                )
            ).scalar_one()

            expected_result = "POINT(-58.8341 -27.4692)"

            if spatial_result != expected_result:
                raise RuntimeError(
                    "Unexpected spatial query result"
                )

            logger.info(
                "[OK] Spatial query: %s",
                spatial_result,
            )

        elapsed = time.perf_counter() - start_time

        logger.info("=" * 65)
        logger.info("STATUS: HEALTHY")
        logger.info("Execution time: %.3f seconds", elapsed)
        logger.info("=" * 65)

        return 0

    except OperationalError:
        logger.error(
            "[FAILED] %s: Database connection error",
            current_check,
        )

        logger.error(
            "Verify Docker, PostgreSQL, network and credentials."
        )

        return 1

    except SQLAlchemyError as error:
        logger.error(
            "[FAILED] %s: %s",
            current_check,
            type(error).__name__,
        )

        return 1

    except RuntimeError as error:
        logger.error(
            "[FAILED] %s: %s",
            current_check,
            error,
        )

        return 1

    except Exception as error:
        logger.error(
            "[FAILED] %s: %s",
            current_check,
            type(error).__name__,
        )

        return 1

    finally:
        close_engine()


if __name__ == "__main__":

    exit_code = main()

    if exit_code != 0:
        logger.error("STATUS: UNHEALTHY")

    sys.exit(exit_code)
