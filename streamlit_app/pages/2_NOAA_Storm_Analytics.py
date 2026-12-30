import pandas as pd
import plotly.express as px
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


def get_event_type_distribution():
    query = """
        SELECT
            event_type,
            COUNT(*) AS total_events
        FROM public.noaa_storms
        WHERE event_type IS NOT NULL
        GROUP BY event_type
        ORDER BY total_events DESC, event_type
        LIMIT 15;
    """

    return execute_query(query)


def get_geographic_distribution():
    query = """
        SELECT
            state,
            COUNT(*) AS total_events
        FROM public.noaa_storms
        WHERE state IS NOT NULL
        GROUP BY state
        ORDER BY total_events DESC, state
        LIMIT 15;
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
    event_type_distribution = get_event_type_distribution()
    geographic_distribution = get_geographic_distribution()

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

st.header("Storm Event Type Distribution")

st.write(
    "Explore the 15 most frequently recorded storm event types "
    "in the NOAA Storm Events Database."
)

if event_type_distribution.empty:
    st.warning("No valid storm event classifications are available.")

else:
    event_type_distribution["percentage"] = (
        event_type_distribution["total_events"] / statistics["total_events"] * 100
    )

    event_type_chart = px.bar(
        event_type_distribution,
        x="total_events",
        y="event_type",
        orientation="h",
        title="Top 15 NOAA Storm Event Types",
        text="total_events",
        hover_data={
            "total_events": ":,",
            "percentage": ":.2f",
        },
        labels={
            "event_type": "Storm Event Type",
            "total_events": "Number of Events",
            "percentage": "Percentage of All Events (%)",
        },
        color_discrete_sequence=["#2563EB"],
    )

    event_type_chart.update_layout(
        xaxis_title="Number of Storm Events",
        yaxis_title="Storm Event Type",
        height=650,
        showlegend=False,
        margin={"r": 70},
    )

    event_type_chart.update_yaxes(
        categoryorder="total ascending",
    )

    event_type_chart.update_traces(
        texttemplate="%{x:,}",
        textposition="outside",
        cliponaxis=False,
    )

    st.plotly_chart(
        event_type_chart,
        width="stretch",
    )

    most_frequent_event = event_type_distribution.iloc[0]

    column1, column2, column3 = st.columns(3)

    column1.metric(
        "Most Frequent Event Type",
        most_frequent_event["event_type"],
    )

    column2.metric(
        "Recorded Events",
        format_count(most_frequent_event["total_events"]),
    )

    column3.metric(
        "Percentage of All Events",
        f"{most_frequent_event['percentage']:.2f}%",
    )

    displayed_events = event_type_distribution["total_events"].sum()

    displayed_percentage = displayed_events / statistics["total_events"] * 100

    st.caption(
        f"Displaying {len(event_type_distribution)} event types "
        f"representing {displayed_events:,} storm events "
        f"({displayed_percentage:.2f}% of all stored events)."
    )

st.divider()

st.header("Geographic Distribution of Storm Events")

st.write(
    "Explore the 15 geographic areas with the highest recorded storm event counts."
)

if geographic_distribution.empty:
    st.warning("No valid geographic information is available.")

else:
    geographic_distribution["percentage"] = (
        geographic_distribution["total_events"] / statistics["total_events"] * 100
    )

    geographic_chart = px.bar(
        geographic_distribution,
        x="total_events",
        y="state",
        orientation="h",
        title="Top 15 Geographic Areas by Storm Events",
        text="total_events",
        hover_data={
            "total_events": ":,",
            "percentage": ":.2f",
        },
        labels={
            "state": "Geographic Area",
            "total_events": "Number of Events",
            "percentage": "Percentage of All Events (%)",
        },
        color_discrete_sequence=["#059669"],
    )

    geographic_chart.update_layout(
        xaxis_title="Number of Storm Events",
        yaxis_title="Geographic Area",
        height=650,
        showlegend=False,
        margin={"r": 70},
    )

    geographic_chart.update_yaxes(
        categoryorder="total ascending",
    )

    geographic_chart.update_traces(
        texttemplate="%{x:,}",
        textposition="outside",
        cliponaxis=False,
    )

    st.plotly_chart(
        geographic_chart,
        width="stretch",
    )

    highest_geographic_area = geographic_distribution.iloc[0]

    column1, column2, column3 = st.columns(3)

    column1.metric(
        "Area with Most Recorded Events",
        highest_geographic_area["state"],
    )

    column2.metric(
        "Recorded Events",
        format_count(highest_geographic_area["total_events"]),
    )

    column3.metric(
        "Percentage of All Events",
        f"{highest_geographic_area['percentage']:.2f}%",
    )

    displayed_geographic_events = geographic_distribution["total_events"].sum()

    geographic_percentage = (
        displayed_geographic_events / statistics["total_events"] * 100
    )

    st.caption(
        f"Displaying {len(geographic_distribution)} geographic areas "
        f"representing {displayed_geographic_events:,} storm events "
        f"({geographic_percentage:.2f}% of all stored events)."
    )

    st.caption(
        "Recorded event counts do not necessarily represent "
        "storm severity or overall geographic disaster risk."
    )

st.divider()

st.caption(
    "Data source: National Oceanic and Atmospheric Administration "
    "(NOAA) Storm Events Database."
)
