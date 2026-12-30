import pandas as pd
import psycopg
import streamlit as st
from database import execute_query

st.set_page_config(
    page_title="NOAA Storm Analytics",
    page_icon="\u26c8",
    layout="wide",
)


def get_storm_statistics():
    query = """
        SELECT
            COUNT(*) AS total_events,
            COUNT(DISTINCT episode_id) AS unique_episodes,
            COUNT(DISTINCT event_type) AS event_types,
            COUNT(DISTINCT state) AS geographic_areas,
            SUM(injuries_direct) AS direct_injuries,
            SUM(injuries_indirect) AS indirect_injuries,
            SUM(deaths_direct) AS direct_deaths,
            SUM(deaths_indirect) AS indirect_deaths,
            SUM(property_damage_usd) AS property_damage,
            SUM(crop_damage_usd) AS crop_damage,
            COUNT(*) - COUNT(property_damage_usd)
                AS missing_property_damage,
            COUNT(*) - COUNT(crop_damage_usd)
                AS missing_crop_damage,
            MIN(begin_date_time) AS earliest_event,
            MAX(begin_date_time) AS latest_event
        FROM public.noaa_storms;
    """

    return execute_query(query)


def format_count(value):
    if pd.isna(value):
        return "N/A"

    return f"{int(value):,}"


def format_currency(value):
    if pd.isna(value):
        return "N/A"

    return f"${value:,.2f}"


def format_timestamp(value):
    if pd.isna(value):
        return "N/A"

    return pd.to_datetime(value, utc=True).strftime("%Y-%m-%d %H:%M UTC")


st.title("\u26c8 NOAA Storm Analytics")

st.write(
    "Historical severe weather and storm event analysis using "
    "National Oceanic and Atmospheric Administration data."
)

st.button("Refresh Storm Data")

st.divider()

try:
    storm_statistics = get_storm_statistics()

except psycopg.Error:
    st.error("Unable to retrieve NOAA storm data from PostgreSQL.")
    st.stop()

statistics = storm_statistics.iloc[0]

if statistics["total_events"] == 0:
    st.warning("No NOAA storm event records are available.")
    st.stop()

total_injuries = statistics["direct_injuries"] + statistics["indirect_injuries"]

total_fatalities = statistics["direct_deaths"] + statistics["indirect_deaths"]

st.header("Storm Event Overview")

column1, column2, column3, column4 = st.columns(4)

column1.metric(
    "Total Storm Events",
    format_count(statistics["total_events"]),
)

column2.metric(
    "Unique Storm Episodes",
    format_count(statistics["unique_episodes"]),
)

column3.metric(
    "Distinct Event Types",
    format_count(statistics["event_types"]),
)

column4.metric(
    "Geographic Areas",
    format_count(statistics["geographic_areas"]),
)

st.divider()

st.header("Human and Economic Impact")

column1, column2, column3, column4 = st.columns(4)

column1.metric(
    "Total Reported Injuries",
    format_count(total_injuries),
)

column2.metric(
    "Total Reported Fatalities",
    format_count(total_fatalities),
)

column3.metric(
    "Reported Property Damage",
    format_currency(statistics["property_damage"]),
)

column4.metric(
    "Reported Crop Damage",
    format_currency(statistics["crop_damage"]),
)

st.caption(
    "Injury and fatality totals include both direct and indirect reported impacts."
)

st.divider()

st.header("Dataset Coverage")

column1, column2 = st.columns(2)

column1.metric(
    "Earliest Recorded Event",
    format_timestamp(statistics["earliest_event"]),
)

column2.metric(
    "Latest Recorded Event",
    format_timestamp(statistics["latest_event"]),
)

st.divider()

st.header("Data Quality Overview")

column1, column2 = st.columns(2)

column1.metric(
    "Missing Property Damage Records",
    format_count(statistics["missing_property_damage"]),
)

column2.metric(
    "Missing Crop Damage Records",
    format_count(statistics["missing_crop_damage"]),
)

st.caption(
    "Damage totals include available reported values only. "
    "Missing damage values are unknown and are not treated as zero."
)

st.caption(
    "Geographic areas include states, territories, and other NOAA reporting areas."
)

st.success("NOAA storm data retrieved successfully from PostgreSQL.")

st.divider()

st.caption(
    "Data source: National Oceanic and Atmospheric Administration "
    "(NOAA) Storm Events Database."
)
