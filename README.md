
# U.S. Weather & Disaster Intelligence Pipeline

## Project Overview

The U.S. Weather & Disaster Intelligence Pipeline is a data
engineering project designed to collect, transform, store, and
prepare weather and natural disaster data for analytics and
visualization.

The project integrates four public data sources into a centralized
PostgreSQL database using automated ETL pipelines.

## Project Objectives

- Collect weather and natural disaster data from public sources.
- Clean, transform, and standardize extracted data.
- Store structured data in PostgreSQL.
- Maintain data quality and prevent duplicate records.
- Automate pipeline execution.
- Monitor pipeline execution through logging.
- Prepare data for Power BI analytics and visualization.

## Technologies

- Python
- REST APIs
- PostgreSQL
- SQL
- PowerShell
- Windows Task Scheduler
- Power BI (analytics and visualization target)
- Visual Studio Code
- Git
- GitHub

## Data Sources

| Data Source | Description |
|---|---|
| USGS | Earthquake data |
| FEMA | Disaster declaration data |
| NOAA | Historical storm event data |
| National Weather Service | Weather forecast data |

## Pipeline Architecture

Public Data Sources
        |
        v
Data Extraction
        |
        v
Data Transformation
        |
        v
Data Loading
        |
        v
PostgreSQL Database
        |
        v
Power BI Analytics (Planned)

## Project Structure

```text
us-weather-disaster-pipeline/
|
|-- data/
|   `-- processed/
|
|-- scripts/
|   `-- schedule_pipeline.ps1
|
|-- sql/
|   |-- earthquakes.sql
|   |-- fema_disasters.sql
|   |-- noaa_storms.sql
|   |-- validate_noaa_storms.sql
|   `-- weather_forecasts.sql
|
|-- src/
|   |-- extract/
|   |   |-- earthquake_api.py
|   |   |-- fema_api.py
|   |   |-- noaa_storm_extract.py
|   |   `-- weather_api.py
|   |
|   |-- transform/
|   |   |-- earthquake_transform.py
|   |   |-- fema_transform.py
|   |   |-- noaa_storm_transform.py
|   |   `-- weather_transform.py
|   |
|   `-- load/
|       |-- earthquake_load.py
|       |-- fema_load.py
|       |-- noaa_storms_load.py
|       `-- weather_load.py
|
|-- .gitignore
|-- README.md
|-- requirements.txt
`-- run_pipeline.py
```

## Environment Setup

Create a Python virtual environment:

```powershell
python -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the required Python packages:

```powershell
pip install -r requirements.txt
```

Configure the PostgreSQL database and required connection
settings before executing the pipeline.

Database credentials must not be committed to GitHub.

## Manual Pipeline Execution

Run the complete ETL pipeline from the project root:

```powershell
python run_pipeline.py
```

The pipeline orchestrator executes four ETL pipelines containing
a total of twelve extraction, transformation, and loading scripts.

## Automated Pipeline Execution

Windows Task Scheduler is used to automate pipeline execution
every six hours.

### Execution Schedule

| Execution | Local Time |
|---|---|
| Run 1 | 12:00 AM |
| Run 2 | 6:00 AM |
| Run 3 | 12:00 PM |
| Run 4 | 6:00 PM |

### Register the Scheduled Task

Run the following PowerShell script from the project root:

```powershell
.\scripts\schedule_pipeline.ps1
```

The scheduling script validates the Python virtual environment
and pipeline entry point before registering the scheduled task.

If the scheduled task already exists, its existing configuration
is preserved.

### Scheduled Task Configuration

| Setting | Value |
|---|---|
| Task Name | US Weather Disaster Intelligence Pipeline |
| Frequency | Every six hours |
| Execution Mode | Logged-in Windows user |
| Maximum Execution Time | One hour |
| Restart Attempts | Three |
| Restart Interval | Five minutes |
| Multiple Instances | IgnoreNew |
| Start When Available | Enabled |
| Battery Operation | Allowed |
| Privileges | Limited |

The computer must be awake and the Windows user must be logged
in for normal scheduled execution.

Visual Studio Code does not need to remain open.

### Check Scheduled Task Status

```powershell
Get-ScheduledTask -TaskName "US Weather Disaster Intelligence Pipeline"
```

### Check Scheduled Task Execution Information

```powershell
Get-ScheduledTaskInfo -TaskName "US Weather Disaster Intelligence Pipeline"
```

### Start the Scheduled Task Manually

```powershell
Start-ScheduledTask -TaskName "US Weather Disaster Intelligence Pipeline"
```

## Pipeline Monitoring

The pipeline orchestrator provides execution logging to monitor:

- Pipeline execution status.
- Individual script execution.
- Successful scripts.
- Failed scripts.
- Skipped scripts.
- Total execution duration.

## Data Quality and Validation

Database validation includes record counts and duplicate checks
across all four data sources.

### Verified Database Baseline

Validation date: November 29, 2026.

| Data Source | Records | Duplicates |
|---|---:|---:|
| USGS Earthquakes | 698 | 0 |
| NOAA Storm Events | 63,151 | 0 |
| FEMA Disasters | 1,054 | 0 |
| Weather Forecasts | 37 | 0 |
| Total | 64,940 | 0 |

These counts represent a historical validation baseline and may
change as new data is collected.

## Pipeline Execution Validation

The manual scheduled task execution on November 29, 2026,
produced the following results:

| Metric | Result |
|---|---|
| Pipelines Completed | 4 of 4 |
| Scripts Completed | 12 of 12 |
| Failed Scripts | 0 |
| Skipped Scripts | 0 |
| Execution Duration | 16.00 seconds |
| Exit Code | 0 |

Automatic time-triggered execution and fresh scheduled task
registration remain pending verification.

## Project Status

- [x] Data source integration
- [x] Data extraction
- [x] Data transformation
- [x] PostgreSQL data loading
- [x] Database validation
- [x] Duplicate prevention
- [x] Pipeline orchestration
- [x] Pipeline logging
- [x] Windows Task Scheduler configuration
- [x] Manual scheduled task execution
- [x] PowerShell scheduling script
- [ ] Fresh scheduled task registration testing
- [ ] Automatic scheduled execution verification
- [ ] Post-automation database validation
- [ ] Power BI dashboard development

## Future Enhancements

- Power BI interactive dashboards.
- Geographic weather and disaster visualization.
- Historical trend analysis.
- Automated data quality reporting.
- Enhanced pipeline failure notifications.
- Unattended execution without an active Windows login.
