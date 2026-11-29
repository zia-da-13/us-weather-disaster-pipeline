import logging
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
LOG_DIRECTORY = PROJECT_ROOT / "logs"

PIPELINES = {
    "USGS Earthquakes": [
        "src/extract/earthquake_api.py",
        "src/transform/earthquake_transform.py",
        "src/load/earthquake_load.py"
    ],
    "NOAA Storm Events": [
        "src/extract/noaa_storm_extract.py",
        "src/transform/noaa_storm_transform.py",
        "src/load/noaa_storms_load.py"
    ],
    "FEMA Disasters": [
        "src/extract/fema_api.py",
        "src/transform/fema_transform.py",
        "src/load/fema_load.py"
    ],
    "NWS Weather Forecasts": [
        "src/extract/weather_api.py",
        "src/transform/weather_transform.py",
        "src/load/weather_load.py"
    ]
}


def setup_logging():
    """Configure terminal and file logging."""

    LOG_DIRECTORY.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    log_file = LOG_DIRECTORY / f"pipeline_{timestamp}.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout)
        ],
        force=True
    )

    return log_file


def run_script(script_path):
    """Execute an individual ETL script and capture its output."""

    script_start_time = time.perf_counter()

    logging.info(f"Running: {script_path}")

    try:
        result = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / script_path)],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True
        )

        if result.stdout:
            for line in result.stdout.splitlines():
                logging.info(line)

        if result.stderr:
            for line in result.stderr.splitlines():
                logging.warning(line)

        logging.info(f"Script completed successfully: {script_path}")

    except subprocess.CalledProcessError as error:

        if error.stdout:
            for line in error.stdout.splitlines():
                logging.info(line)

        if error.stderr:
            for line in error.stderr.splitlines():
                logging.error(line)

        logging.error(f"Script failed: {script_path}")

        raise

    except OSError as error:

        logging.error(f"Unable to execute script: {script_path}")
        logging.error(str(error))

        raise

    finally:

        script_duration = time.perf_counter() - script_start_time

        logging.info(
            f"Script execution duration: {script_duration:.2f} seconds"
        )


def main():
    """Run all data pipelines and generate an execution summary."""

    total_start_time = time.perf_counter()

    total_pipelines = len(PIPELINES)

    total_scripts = sum(
        len(scripts) for scripts in PIPELINES.values()
    )

    successful_pipelines = 0
    successful_scripts = 0
    failed_pipelines = 0
    failed_scripts = 0

    execution_status = "FAILED"
    log_file = None

    try:
        log_file = setup_logging()

        logging.info("=" * 60)
        logging.info("U.S. WEATHER & DISASTER INTELLIGENCE PIPELINE")
        logging.info("=" * 60)
        logging.info(f"Log file: {log_file}")

        for pipeline_name, scripts in PIPELINES.items():

            pipeline_start_time = time.perf_counter()

            logging.info(f"Starting pipeline: {pipeline_name}")
            logging.info("-" * 60)

            try:
                for script in scripts:

                    try:
                        run_script(script)

                        successful_scripts += 1

                    except (subprocess.CalledProcessError, OSError):

                        failed_scripts += 1

                        raise

                successful_pipelines += 1

                logging.info(f"Finished running: {pipeline_name}")

            except (subprocess.CalledProcessError, OSError):

                failed_pipelines += 1

                logging.error(f"Pipeline failed: {pipeline_name}")

                raise

            finally:

                pipeline_duration = (
                    time.perf_counter() - pipeline_start_time
                )

                logging.info(
                    f"{pipeline_name} execution duration: "
                    f"{pipeline_duration:.2f} seconds"
                )

        execution_status = "SUCCESS"

        logging.info("=" * 60)
        logging.info("ALL PIPELINE SCRIPTS FINISHED")
        logging.info("=" * 60)

    except (subprocess.CalledProcessError, OSError) as error:

        logging.error(f"Pipeline execution failed: {error}")

    finally:

        total_duration = time.perf_counter() - total_start_time

        skipped_pipelines = (
            total_pipelines - successful_pipelines - failed_pipelines
        )

        skipped_scripts = (
            total_scripts - successful_scripts - failed_scripts
        )

        logging.info("=" * 60)
        logging.info("PIPELINE EXECUTION SUMMARY")
        logging.info("=" * 60)

        logging.info(f"Execution status: {execution_status}")

        logging.info(f"Total pipelines: {total_pipelines}")
        logging.info(f"Successful pipelines: {successful_pipelines}")
        logging.info(f"Failed pipelines: {failed_pipelines}")
        logging.info(f"Skipped pipelines: {skipped_pipelines}")

        logging.info("-" * 60)

        logging.info(f"Total scripts: {total_scripts}")
        logging.info(f"Successful scripts: {successful_scripts}")
        logging.info(f"Failed scripts: {failed_scripts}")
        logging.info(f"Skipped scripts: {skipped_scripts}")

        logging.info("-" * 60)

        logging.info(
            f"Total execution duration: {total_duration:.2f} seconds"
        )

        if log_file is not None:
            logging.info(f"Log file: {log_file}")

        logging.info("=" * 60)

    if execution_status == "FAILED":
        sys.exit(1)


if __name__ == "__main__":
    main()