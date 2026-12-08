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
- Ruff (Python linting and formatting)
- REST APIs
- PostgreSQL (verified command-line client version 18.4)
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

```text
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
Data Quality Validation
        |
        v
Power BI Analytics (Planned)
```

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
|   |-- validate_all_datasets.sql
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
|-- pyproject.toml
|-- requirements-dev.txt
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

## Python Code Quality and Development Dependencies

Ruff is used to maintain consistent Python code quality,
import organization, and formatting across the project.

### Install Development Dependencies

```powershell
python -m pip install -r requirements-dev.txt
```

The development requirements file includes the existing
production dependencies and Ruff version 0.17.6.

Production dependencies remain separately maintained in
requirements.txt.

### Ruff Configuration

Ruff is configured through pyproject.toml.

| Setting | Value |
|---|---|
| Ruff Version | 0.17.6 |
| Maximum Line Length | 88 |
| Indentation Width | 4 spaces |
| Quote Style | Double |
| Linting Rules | E, F, W, I |
| Excluded Directories | .venv, data, logs |

### Check Python Code Quality

```powershell
python -m ruff check .
```

### Apply Safe Linting Corrections

```powershell
python -m ruff check . --fix
```

### Check Python Formatting

```powershell
python -m ruff format --check .
```

### Apply Python Formatting

```powershell
python -m ruff format .
```

### Validate Python Syntax

```powershell
python -m compileall -f run_pipeline.py src
```

### Verify Dependency Compatibility

```powershell
python -m pip check
```

### Verified Code Quality Results

Validation date: December 7, 2026.

| Validation | Result |
|---|---|
| Initial Linting Issues | 6 |
| Automatically Corrected Issues | 6 |
| Remaining Linting Issues | 0 |
| Files Checked for Formatting | 14 |
| Files Reformatted | 13 |
| Files Already Formatted After Corrections | 14 |
| Python Scripts Compiled | 13 |
| Python Compilation Errors | 0 |
| Dependency Conflicts | 0 |
| Git Whitespace Validation | Passed |

All configured linting, formatting, compilation, and
dependency compatibility checks passed successfully.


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
| Wake To Run | Disabled |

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

Windows Task Scheduler operational event history is enabled
to support verification of automatic time-triggered execution.

## Data Quality and Validation

Database validation is performed across all four data sources
using SQL validation scripts.

### Validation Scripts

| Script | Purpose |
|---|---|
| validate_noaa_storms.sql | Detailed NOAA storm event validation |
| validate_all_datasets.sql | Consolidated validation across all four datasets |

The consolidated validation script performs:

- Individual dataset record counts.
- Total database record counts.
- Duplicate key detection.
- Missing primary and business key detection.
- Earthquake data quality validation.
- NOAA storm event data quality validation.
- FEMA disaster data quality validation.
- Weather forecast data quality validation.
- Historical baseline comparison.
- Overall database growth calculation.

The consolidated script uses a read-only transaction with
repeatable read isolation to provide a consistent database
snapshot without modifying stored records.

### Execute Consolidated Database Validation

Verify the PostgreSQL command-line client:

```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" --version
```

Execute the validation script from the project root:

```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" `
    -h 127.0.0.1 `
    -p 5432 `
    -U postgres `
    -d weather_disaster_db `
    -W `
    -v ON_ERROR_STOP=1 `
    -P pager=off `
    -f ".\sql\validate_all_datasets.sql"
```

Adjust the PostgreSQL installation path and connection settings
if using a different local environment.

Enter the database password when prompted.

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

### Latest Database Validation

Validation date: December 7, 2026.

| Data Source | Baseline Records | Current Records | Record Change |
|---|---:|---:|---:|
| USGS Earthquakes | 698 | 1,720 | +1,022 |
| NOAA Storm Events | 63,151 | 63,151 | 0 |
| FEMA Disasters | 1,054 | 1,143 | +89 |
| Weather Forecasts | 37 | 57 | +20 |
| Total | 64,940 | 66,071 | +1,131 |

### Database Growth Summary

| Metric | Result |
|---|---:|
| Baseline Records | 64,940 |
| Current Records | 66,071 |
| Additional Records | 1,131 |
| Database Growth | 1.74% |
| Duplicate Key Groups | 0 |
| Missing Key Records | 0 |
| Detected Data Quality Issues | 0 |

### Data Quality Validation Results

| Validation Check | Detected Issues | Status |
|---|---:|---|
| Duplicate Key Groups | 0 | Passed |
| Missing Key Records | 0 | Passed |
| Missing Earthquake Event Times | 0 | Passed |
| Missing Earthquake Magnitudes | 0 | Passed |
| Invalid Earthquake Coordinates | 0 | Passed |
| Missing Earthquake Coordinates | 0 | Passed |
| Missing NOAA Timestamps | 0 | Passed |
| Invalid NOAA Date Ranges | 0 | Passed |
| Negative Damage Records | 0 | Passed |
| Negative Casualty Records | 0 | Passed |
| Missing FEMA Declaration Dates | 0 | Passed |
| Invalid FEMA Incident Date Ranges | 0 | Passed |
| Missing FEMA Incident Types | 0 | Passed |
| Missing Weather Temperatures | 0 | Passed |
| Invalid Precipitation Values | 0 | Passed |
| Missing Weather End Times | 0 | Passed |
| Invalid Forecast Date Ranges | 0 | Passed |

All consolidated validation checks passed successfully.

These results confirm that the tested database integrity
conditions were satisfied at the time of validation.

Record counts may change during subsequent pipeline executions.

## Pipeline Execution Validation

### Initial Manual Scheduled Task Execution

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

### Latest Verified Successful Pipeline Execution

Execution date: December 7, 2026.

| Metric | Result |
|---|---|
| Pipelines Completed | 4 of 4 |
| Scripts Completed | 12 of 12 |
| Failed Scripts | 0 |
| Skipped Scripts | 0 |
| Execution Duration | 32.66 seconds |
| Scheduled Task Last Result | 0 |

The execution log confirms successful completion of all four
ETL pipelines and all twelve scripts.

An earlier execution log dated December 4, 2026, ended without
a final completion summary. The exact cause was not established.
Subsequent successful executions were verified.

### Scheduled Task Configuration and Registration Testing

The production scheduled task was inspected and verified against
the intended configuration.

| Validation | Result |
|---|---|
| Python executable, pipeline arguments, and working directory | Passed |
| Four enabled daily triggers | Passed |
| Restart policy and execution time limit | Passed |
| Multiple-instance protection and Start When Available | Passed |
| Battery operation | Passed |
| Interactive user and limited privileges | Passed |
| Isolated fresh task registration | Passed |
| Temporary task cleanup | Passed |
| Production task enabled after cleanup | Passed |

Fresh registration was tested using equivalent PowerShell registration
logic with a separate disabled temporary task. The temporary task was
successfully registered and removed without changing the production
task. The original scheduling script's fresh-registration branch was
not directly executed.

Formal automatic time-triggered execution verification is deferred.
Successful scheduled task execution and correct trigger configuration
have been verified, but the automatic trigger itself has not yet been
confirmed through operational event history.

The consolidated database validation was completed successfully
on December 7, 2026. Additional validation following a confirmed
automatic time-triggered execution remains pending.

### Post-Ruff Pipeline Execution Validation

Following Python linting and formatting corrections,
the complete ETL pipeline was manually executed on
December 7, 2026.

| Metric | Result |
|---|---|
| Execution Status | Success |
| Pipelines Completed | 4 of 4 |
| Scripts Completed | 12 of 12 |
| Failed Scripts | 0 |
| Skipped Scripts | 0 |
| Records Processed | 64,410 |
| Execution Duration | 16.06 seconds |
| Total Database Records | 66,071 |
| Duplicate Key Groups | 0 |
| Missing Key Records | 0 |
| Dataset-Specific Quality Checks Passed | 15 of 15 |
| Detected Data Quality Issues | 0 |
| SQL Transaction | Committed |

The successful manual execution and subsequent database
validation confirm that the tested pipeline functionality
remained operational after the Ruff corrections.

Processed records include existing records that may have
been updated and do not represent only newly inserted records.

This manual execution does not independently confirm
automatic time-triggered execution.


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
- [x] Windows Task Scheduler operational history enabled
- [x] Consolidated database validation script
- [x] Consolidated database validation execution
- [x] Historical baseline comparison
- [x] Registered task action, triggers, reliability, and user configuration verification
- [x] Isolated fresh scheduled task registration testing (equivalent logic)
- [x] Temporary task cleanup and production task preservation
- [ ] Direct fresh registration through the original scheduling script (deferred)
- [ ] Automatic scheduled execution verification (deferred)
- [ ] Database validation after confirmed automatic execution (deferred)
- [x] Ruff installation and configuration
- [x] Python linting validation
- [x] Python formatting standardization
- [x] Python syntax compilation
- [x] Development dependency management
- [x] Dependency compatibility validation
- [x] Post-Ruff complete ETL execution
- [x] Post-Ruff PostgreSQL data quality validation
- [ ] Power BI dashboard development

## Future Enhancements

- Power BI interactive dashboards.
- Geographic weather and disaster visualization.
- Historical trend analysis.
- Automated data quality reporting.
- Enhanced pipeline failure notifications.
- Unattended execution without an active Windows login.
