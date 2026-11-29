
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent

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


def run_script(script_path):
    """Execute an individual ETL script."""

    print(f"\nRunning: {script_path}", flush=True)

    subprocess.run(
        [sys.executable, str(PROJECT_ROOT / script_path)],
        cwd=PROJECT_ROOT,
        check=True
    )


def main():
    """Run all data pipelines in sequence."""

    print("=" * 60)
    print("U.S. WEATHER & DISASTER INTELLIGENCE PIPELINE")
    print("=" * 60, flush=True)

    try:
        for pipeline_name, scripts in PIPELINES.items():

            print(f"\nStarting pipeline: {pipeline_name}")
            print("-" * 60, flush=True)

            for script in scripts:
                run_script(script)

            print(f"\nFinished running: {pipeline_name}")

        print("\n" + "=" * 60)
        print("ALL PIPELINE SCRIPTS FINISHED")
        print("=" * 60)

    except (subprocess.CalledProcessError, OSError) as error:
        print(f"\nPipeline execution failed: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
