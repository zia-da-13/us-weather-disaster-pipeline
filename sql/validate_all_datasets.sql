
-- =====================================================
-- U.S. Weather & Disaster Intelligence Pipeline
-- Consolidated Database Validation
-- =====================================================

BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;


-- =====================================================
-- 1. Total records by dataset
-- =====================================================

SELECT 'USGS Earthquakes' AS dataset,
       COUNT(*) AS total_records
FROM public.earthquakes

UNION ALL

SELECT 'NOAA Storm Events',
       COUNT(*)
FROM public.noaa_storms

UNION ALL

SELECT 'FEMA Disasters',
       COUNT(*)
FROM public.fema_disasters

UNION ALL

SELECT 'NWS Weather Forecasts',
       COUNT(*)
FROM public.weather_forecasts;


-- =====================================================
-- 2. Total records across all datasets
-- =====================================================

SELECT
    (SELECT COUNT(*) FROM public.earthquakes) +
    (SELECT COUNT(*) FROM public.noaa_storms) +
    (SELECT COUNT(*) FROM public.fema_disasters) +
    (SELECT COUNT(*) FROM public.weather_forecasts)
    AS total_database_records;


-- =====================================================
-- 3. Duplicate key validation
-- =====================================================

SELECT 'USGS Earthquakes' AS dataset,
       COUNT(*) AS duplicate_key_groups
FROM (
    SELECT earthquake_id
    FROM public.earthquakes
    GROUP BY earthquake_id
    HAVING COUNT(*) > 1
) AS duplicates

UNION ALL

SELECT 'NOAA Storm Events',
       COUNT(*)
FROM (
    SELECT event_id
    FROM public.noaa_storms
    GROUP BY event_id
    HAVING COUNT(*) > 1
) AS duplicates

UNION ALL

SELECT 'FEMA Disasters',
       COUNT(*)
FROM (
    SELECT disaster_number, state, place_code
    FROM public.fema_disasters
    GROUP BY disaster_number, state, place_code
    HAVING COUNT(*) > 1
) AS duplicates

UNION ALL

SELECT 'NWS Weather Forecasts',
       COUNT(*)
FROM (
    SELECT location, start_time
    FROM public.weather_forecasts
    GROUP BY location, start_time
    HAVING COUNT(*) > 1
) AS duplicates;


-- =====================================================
-- 4. Missing key validation
-- =====================================================

SELECT 'USGS Earthquakes' AS dataset,
       COUNT(*) AS missing_key_records
FROM public.earthquakes
WHERE earthquake_id IS NULL
   OR TRIM(earthquake_id) = ''

UNION ALL

SELECT 'NOAA Storm Events',
       COUNT(*)
FROM public.noaa_storms
WHERE event_id IS NULL

UNION ALL

SELECT 'FEMA Disasters',
       COUNT(*)
FROM public.fema_disasters
WHERE disaster_number IS NULL
   OR state IS NULL
   OR TRIM(state) = ''
   OR place_code IS NULL
   OR TRIM(place_code) = ''

UNION ALL

SELECT 'NWS Weather Forecasts',
       COUNT(*)
FROM public.weather_forecasts
WHERE location IS NULL
   OR TRIM(location) = ''
   OR start_time IS NULL;


-- =====================================================
-- 5. Earthquake data quality validation
-- =====================================================

SELECT
    COUNT(*) FILTER (
        WHERE event_time IS NULL
    ) AS missing_event_times,

    COUNT(*) FILTER (
        WHERE magnitude IS NULL
    ) AS missing_magnitudes,

    COUNT(*) FILTER (
        WHERE latitude NOT BETWEEN -90 AND 90
           OR longitude NOT BETWEEN -180 AND 180
    ) AS invalid_coordinates,

    COUNT(*) FILTER (
        WHERE latitude IS NULL
           OR longitude IS NULL
    ) AS missing_coordinates

FROM public.earthquakes;


-- =====================================================
-- 6. NOAA data quality validation
-- =====================================================

SELECT
    COUNT(*) FILTER (
        WHERE begin_date_time IS NULL
           OR end_date_time IS NULL
    ) AS missing_timestamps,

    COUNT(*) FILTER (
        WHERE end_date_time < begin_date_time
    ) AS invalid_date_ranges,

    COUNT(*) FILTER (
        WHERE property_damage_usd < 0
           OR crop_damage_usd < 0
    ) AS negative_damage_records,

    COUNT(*) FILTER (
        WHERE injuries_direct < 0
           OR injuries_indirect < 0
           OR deaths_direct < 0
           OR deaths_indirect < 0
    ) AS negative_casualty_records

FROM public.noaa_storms;


-- =====================================================
-- 7. FEMA data quality validation
-- =====================================================

SELECT
    COUNT(*) FILTER (
        WHERE declaration_date IS NULL
    ) AS missing_declaration_dates,

    COUNT(*) FILTER (
        WHERE incident_end_date < incident_begin_date
    ) AS invalid_incident_date_ranges,

    COUNT(*) FILTER (
        WHERE incident_type IS NULL
           OR TRIM(incident_type) = ''
    ) AS missing_incident_types

FROM public.fema_disasters;


-- =====================================================
-- 8. Weather data quality validation
-- =====================================================

SELECT
    COUNT(*) FILTER (
        WHERE temperature IS NULL
    ) AS missing_temperatures,

    COUNT(*) FILTER (
        WHERE precipitation_chance NOT BETWEEN 0 AND 100
    ) AS invalid_precipitation_values,

    COUNT(*) FILTER (
        WHERE end_time IS NULL
    ) AS missing_end_times,

    COUNT(*) FILTER (
        WHERE end_time <= start_time
    ) AS invalid_forecast_date_ranges

FROM public.weather_forecasts;


-- =====================================================
-- 9. Compare current records with November 29 baseline
-- =====================================================

WITH dataset_counts AS (

    SELECT 'USGS Earthquakes' AS dataset,
           698 AS baseline_records,
           COUNT(*) AS current_records
    FROM public.earthquakes

    UNION ALL

    SELECT 'NOAA Storm Events',
           63151,
           COUNT(*)
    FROM public.noaa_storms

    UNION ALL

    SELECT 'FEMA Disasters',
           1054,
           COUNT(*)
    FROM public.fema_disasters

    UNION ALL

    SELECT 'NWS Weather Forecasts',
           37,
           COUNT(*)
    FROM public.weather_forecasts

)

SELECT
    dataset,
    baseline_records,
    current_records,
    current_records - baseline_records AS record_change
FROM dataset_counts;


-- =====================================================
-- 10. Overall database growth
-- =====================================================

WITH database_total AS (

    SELECT
        (SELECT COUNT(*) FROM public.earthquakes) +
        (SELECT COUNT(*) FROM public.noaa_storms) +
        (SELECT COUNT(*) FROM public.fema_disasters) +
        (SELECT COUNT(*) FROM public.weather_forecasts)
        AS current_records

)

SELECT
    64940 AS baseline_records,
    current_records,
    current_records - 64940 AS record_change,
    ROUND(
        (current_records - 64940) * 100.0 / 64940,
        2
    ) AS percentage_change
FROM database_total;


COMMIT;

-- =====================================================
-- End of consolidated database validation
-- =====================================================
