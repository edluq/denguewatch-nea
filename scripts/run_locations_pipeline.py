import sys
import time
import logging

from src.extract.extract_locations import (
    extract_locations,
)

from src.validation.validate_locations import (
    validate_locations,
)

from src.transform.transform_locations import (
    transform_locations,
)

from src.load.export_files import (
    export_locations,
)

from src.utils.database import close_engine


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)


def main() -> int:

    start_time = time.perf_counter()

    current_stage = "initialization"

    logger.info("=" * 60)
    logger.info("DENGUEWATCH NEA - LOCATIONS PIPELINE")
    logger.info("=" * 60)

    try:

        # EXTRACT
        current_stage = "extract"

        df = extract_locations()

        # VALIDATE
        current_stage = "validation"

        validate_locations(df)

        # TRANSFORM
        current_stage = "transform"

        transformed_df = transform_locations(df)

        # VALIDATE TRANSFORMED DATA
        current_stage = "post-transform validation"

        validate_locations(transformed_df)

        # LOAD
        current_stage = "load"

        exported_files = export_locations(
            transformed_df
        )

        # SUMMARY
        logger.info(
            "Processed rows: %s",
            len(transformed_df),
        )

        for file_type, path in exported_files.items():

            logger.info(
                "%s file size: %s bytes",
                file_type.upper(),
                path.stat().st_size,
            )

        elapsed = time.perf_counter() - start_time

        logger.info(
            "Execution time: %.3f seconds",
            elapsed,
        )

        logger.info("PIPELINE STATUS: SUCCESS")

        return 0

    except Exception as error:

        logger.error(
            "Pipeline failed during %s: %s",
            current_stage,
            type(error).__name__,
        )

        logger.error("PIPELINE STATUS: FAILED")

        return 1

    finally:

        close_engine()

        logger.info("Database resources released")


if __name__ == "__main__":

    sys.exit(main())
