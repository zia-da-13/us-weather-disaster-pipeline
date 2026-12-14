import streamlit as st

st.set_page_config(
    page_title="U.S. Weather & Disaster Intelligence",
    page_icon="🌎",
    layout="wide",
)

st.title("U.S. Weather & Disaster Intelligence Platform")

st.markdown(
    """
    An integrated data engineering and analytics platform for monitoring
    weather conditions, natural disasters, and severe weather events.
    """
)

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

st.info("Initial Streamlit application setup completed.")

st.sidebar.title("Intelligence Platform")
st.sidebar.write("U.S. Weather & Disaster Analytics")
st.sidebar.caption("Version 0.1.0")
