import streamlit as st

st.set_page_config(
    page_title="Nashville Weather Forecast",
    page_icon="🌤️",
    layout="wide",
)

st.title("🌤️ Nashville Weather Forecast")

st.write("National Weather Service forecast analysis for Nashville.")

st.divider()

st.header("Weather Intelligence")

st.markdown(
    """
    This dashboard will provide:

    - Latest available weather forecast
    - Temperature forecast analysis
    - Precipitation probability
    - Wind speed and direction
    - Daytime and nighttime forecasts
    - Forecast temperature trends
    """
)

st.info("Nashville weather dashboard is under development.")
