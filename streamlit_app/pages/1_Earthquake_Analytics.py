import pandas as pd
import plotly.express as px
import psycopg
import streamlit as st
from database import execute_query

st.set_page_config(
    page_title="Earthquake Analytics",
    page_icon="\U0001f30e",
    layout="wide",
)


def get_earthquake_records():
    query = """
        SELECT *
        FROM public.earthquakes
        ORDER BY event_time DESC NULLS LAST;
    """

    return execute_query(query)


def format_metric(value):
    if pd.isna(value):
        return "N/A"

    return f"{value:.2f}"


st.title("\U0001f30e Earthquake Analytics")

st.write(
    "Global earthquake monitoring and analysis using "
    "United States Geological Survey data."
)

st.button("Refresh Earthquake Data")

st.divider()

try:
    earthquake_records = get_earthquake_records()

except psycopg.Error:
    st.error("Unable to retrieve earthquake data from PostgreSQL.")
    st.stop()

if earthquake_records.empty:
    st.warning("No USGS event records are available.")
    st.stop()

earthquake_data = earthquake_records[
    earthquake_records["event_type"] == "earthquake"
].copy()

if earthquake_data.empty:
    st.warning("No records classified as earthquakes are available.")
    st.stop()

earthquake_data["magnitude"] = pd.to_numeric(
    earthquake_data["magnitude"],
    errors="coerce",
)

earthquake_data["depth_km"] = pd.to_numeric(
    earthquake_data["depth_km"],
    errors="coerce",
)

earthquake_data["event_time"] = pd.to_datetime(
    earthquake_data["event_time"],
    errors="coerce",
    utc=True,
)

total_earthquakes = len(earthquake_data)
average_magnitude = earthquake_data["magnitude"].mean()
maximum_magnitude = earthquake_data["magnitude"].max()
average_depth = earthquake_data["depth_km"].mean()

st.header("Earthquake Overview")

column1, column2, column3, column4 = st.columns(4)

column1.metric(
    "Total Earthquakes",
    f"{total_earthquakes:,}",
)

column2.metric(
    "Average Magnitude",
    format_metric(average_magnitude),
)

column3.metric(
    "Maximum Magnitude",
    format_metric(maximum_magnitude),
)

column4.metric(
    "Average Depth (km)",
    format_metric(average_depth),
)

st.caption(f"Total USGS event records: {len(earthquake_records):,}")

st.success("Earthquake data retrieved successfully from PostgreSQL.")

st.divider()

st.header("Earthquake Magnitude Distribution")

st.write("Explore the frequency and distribution of recorded earthquake magnitudes.")

magnitude_data = earthquake_data.dropna(
    subset=["magnitude"],
)

if magnitude_data.empty:
    st.warning("No valid earthquake magnitude values are available.")

else:
    magnitude_chart = px.histogram(
        magnitude_data,
        x="magnitude",
        nbins=30,
        title="Distribution of Earthquake Magnitudes",
        labels={
            "magnitude": "Earthquake Magnitude",
        },
        color_discrete_sequence=["#2563EB"],
    )

    magnitude_chart.update_layout(
        xaxis_title="Earthquake Magnitude",
        yaxis_title="Number of Earthquakes",
        bargap=0.05,
        showlegend=False,
        height=450,
    )

    st.plotly_chart(
        magnitude_chart,
        width="stretch",
    )

    st.caption(f"Earthquakes with valid magnitude values: {len(magnitude_data):,}")

st.divider()

st.header("Earthquake Activity Over Time")

st.write("Explore daily earthquake activity based on recorded event timestamps.")

activity_data = earthquake_data.dropna(
    subset=["event_time"],
).copy()

if activity_data.empty:
    st.warning("No valid earthquake timestamps are available.")

else:
    activity_data["event_date"] = activity_data["event_time"].dt.floor("D")

    daily_activity = (
        activity_data.groupby("event_date")
        .size()
        .reset_index(name="earthquake_count")
        .sort_values("event_date")
    )

    activity_chart = px.line(
        daily_activity,
        x="event_date",
        y="earthquake_count",
        title="Daily Recorded Earthquake Activity",
        markers=True,
        labels={
            "event_date": "Date (UTC)",
            "earthquake_count": "Number of Earthquakes",
        },
        color_discrete_sequence=["#059669"],
    )

    activity_chart.update_layout(
        xaxis_title="Date (UTC)",
        yaxis_title="Number of Earthquakes",
        showlegend=False,
        height=450,
        hovermode="x unified",
    )

    activity_chart.update_traces(
        connectgaps=False,
    )

    st.plotly_chart(
        activity_chart,
        width="stretch",
    )

    st.caption(f"Earthquakes with valid timestamps: {len(activity_data):,}")

    st.caption(
        "Counts represent stored earthquake records. "
        "Dates without records do not necessarily indicate "
        "zero earthquake activity."
    )

st.divider()

st.header("Earthquake Depth Analysis")

st.write(
    "Explore earthquake depth distribution and the "
    "relationship between earthquake magnitude and depth."
)

depth_data = earthquake_data.dropna(
    subset=["depth_km"],
).copy()

if depth_data.empty:
    st.warning("No valid earthquake depth values are available.")

else:
    depth_chart = px.histogram(
        depth_data,
        x="depth_km",
        nbins=30,
        title="Distribution of Earthquake Depths",
        labels={
            "depth_km": "Earthquake Depth (km)",
        },
        color_discrete_sequence=["#7C3AED"],
    )

    depth_chart.update_layout(
        xaxis_title="Earthquake Depth (km)",
        yaxis_title="Number of Earthquakes",
        bargap=0.05,
        showlegend=False,
        height=450,
    )

    st.plotly_chart(
        depth_chart,
        width="stretch",
    )

    st.caption(f"Earthquakes with valid depth values: {len(depth_data):,}")

st.subheader("Magnitude vs. Depth")

magnitude_depth_data = earthquake_data.dropna(
    subset=["magnitude", "depth_km"],
).copy()

if magnitude_depth_data.empty:
    st.warning("No earthquake records contain both valid magnitude and depth values.")

else:
    magnitude_depth_chart = px.scatter(
        magnitude_depth_data,
        x="magnitude",
        y="depth_km",
        color="magnitude",
        hover_name="location",
        hover_data={
            "earthquake_id": True,
            "magnitude": ":.2f",
            "depth_km": ":.2f",
            "event_time": True,
        },
        title="Relationship Between Earthquake Magnitude and Depth",
        labels={
            "magnitude": "Earthquake Magnitude",
            "depth_km": "Earthquake Depth (km)",
            "earthquake_id": "Earthquake ID",
            "event_time": "Event Time (UTC)",
        },
        color_continuous_scale="Viridis",
    )

    magnitude_depth_chart.update_layout(
        xaxis_title="Earthquake Magnitude",
        yaxis_title="Earthquake Depth (km)",
        height=500,
    )

    magnitude_depth_chart.update_yaxes(
        autorange="reversed",
    )

    magnitude_depth_chart.update_traces(
        marker={
            "size": 7,
            "opacity": 0.7,
        },
    )

    st.plotly_chart(
        magnitude_depth_chart,
        width="stretch",
    )

    st.caption(
        f"Earthquakes with valid magnitude and depth values: "
        f"{len(magnitude_depth_data):,}"
    )

st.divider()

st.header("Detailed Earthquake Records")

st.write(
    "Explore individual earthquake records stored in PostgreSQL. "
    "Select a column heading to sort the records."
)

record_columns = [
    "earthquake_id",
    "event_time",
    "location",
    "magnitude",
    "depth_km",
    "latitude",
    "longitude",
    "tsunami",
    "significance",
    "status",
    "detail_url",
]

detailed_records = earthquake_data[record_columns].copy()

detailed_records = detailed_records.sort_values(
    by="event_time",
    ascending=False,
    na_position="last",
)

st.metric(
    "Total Earthquake Records Available",
    f"{len(detailed_records):,}",
)

st.dataframe(
    detailed_records,
    width="stretch",
    height=500,
    hide_index=True,
    column_config={
        "earthquake_id": st.column_config.TextColumn(
            "Earthquake ID",
        ),
        "event_time": st.column_config.DatetimeColumn(
            "Event Time (UTC)",
            format="YYYY-MM-DD HH:mm:ss",
            timezone="UTC",
        ),
        "location": st.column_config.TextColumn(
            "Location",
            width="large",
        ),
        "magnitude": st.column_config.NumberColumn(
            "Magnitude",
            format="%.2f",
        ),
        "depth_km": st.column_config.NumberColumn(
            "Depth (km)",
            format="%.2f",
        ),
        "latitude": st.column_config.NumberColumn(
            "Latitude",
            format="%.4f",
        ),
        "longitude": st.column_config.NumberColumn(
            "Longitude",
            format="%.4f",
        ),
        "tsunami": st.column_config.NumberColumn(
            "Tsunami Indicator",
            format="%d",
        ),
        "significance": st.column_config.NumberColumn(
            "Significance",
            format="%d",
        ),
        "status": st.column_config.TextColumn(
            "Event Status",
        ),
        "detail_url": st.column_config.LinkColumn(
            "USGS Details",
            display_text="View Event",
        ),
    },
)

st.caption(
    f"Displaying {len(detailed_records):,} earthquake records, "
    "ordered from newest to oldest by default."
)

st.caption(
    "The tsunami indicator represents the USGS tsunami flag "
    "and does not confirm that a tsunami occurred."
)

st.divider()

st.caption("Data source: United States Geological Survey (USGS)")
