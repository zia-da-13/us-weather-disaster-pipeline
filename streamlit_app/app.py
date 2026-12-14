import psycopg
import streamlit as st
from database import execute_query

st.set_page_config(
    page_title="U.S. Weather & Disaster Intelligence",
    page_icon="🌎",
    layout="wide",
)


def get_record_counts():
    query = """
        SELECT
            (SELECT COUNT(*) FROM earthquakes) AS earthquakes,
            (SELECT COUNT(*) FROM noaa_storms) AS noaa_storms,
            (SELECT COUNT(*) FROM fema_disasters) AS fema_disasters,
            (SELECT COUNT(*) FROM weather_forecasts) AS weather_forecasts;
    """

    records = execute_query(query)

    return records.iloc[0]


st.title("🌎 U.S. Weather & Disaster Intelligence Platform")

st.markdown(
    """
    An integrated data engineering and analytics platform for monitoring
    weather conditions, natural disasters, and severe weather events.
    """
)

st.sidebar.title("Intelligence Platform")
st.sidebar.write("U.S. Weather & Disaster Analytics")
st.sidebar.caption("Version 0.2.0")

st.divider()

st.header("Database Overview")

try:
    record_counts = get_record_counts()

    earthquake_count = int(record_counts["earthquakes"])
    storm_count = int(record_counts["noaa_storms"])
    disaster_count = int(record_counts["fema_disasters"])
    weather_count = int(record_counts["weather_forecasts"])

    total_records = (
        earthquake_count
        + storm_count
        + disaster_count
        + weather_count
    )

    column1, column2, column3, column4 = st.columns(4)

    column1.metric("🌎 Earthquakes", f"{earthquake_count:,}")
    column2.metric("⛈️ Storm Events", f"{storm_count:,}")
    column3.metric("🚨 Disaster Records", f"{disaster_count:,}")
    column4.metric("🌤️ Forecast Records", f"{weather_count:,}")

    st.metric("Total Database Records", f"{total_records:,}")

    st.success("PostgreSQL database connected successfully.")

except psycopg.Error:
    st.error("Unable to retrieve data from PostgreSQL.")

if st.button("Refresh Database Statistics"):
    st.rerun()

st.divider()

st.header("Data Sources")

column1, column2, column3, column4 = st.columns(4)

with column1:
    st.subheader("🌎 USGS")
    st.write("Earthquake monitoring and analysis.")

with column2:
    st.subheader("⛈️ NOAA")
    st.write("Severe weather and storm event analysis.")

with column3:
    st.subheader("🚨 FEMA")
    st.write("Federal disaster declaration analysis.")

with column4:
    st.subheader("🌤️ NWS")
    st.write("Nashville weather forecast analysis.")

st.divider()

st.header("Platform Architecture")

st.markdown(
    """
    - Data extraction from government data sources
    - Python-based data transformation
    - PostgreSQL database storage
    - Automated ETL pipeline execution
    - Centralized logging and data quality validation
    - Interactive Streamlit analytics
    """
)

st.caption("U.S. Weather & Disaster Intelligence Platform")