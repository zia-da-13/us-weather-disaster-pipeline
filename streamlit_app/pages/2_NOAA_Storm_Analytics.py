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
            COUNT(*) - COUNT(injuries_direct) AS missing_direct_injuries,
            COUNT(*) - COUNT(injuries_indirect) AS missing_indirect_injuries,
            COUNT(*) - COUNT(deaths_direct) AS missing_direct_deaths,
            COUNT(*) - COUNT(deaths_indirect) AS missing_indirect_deaths,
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


def get_daily_storm_activity():
    query = """
        SELECT
            CAST(begin_date_time AT TIME ZONE 'UTC' AS DATE) AS event_date,
            COUNT(*) AS total_events
        FROM public.noaa_storms
        WHERE begin_date_time IS NOT NULL
        GROUP BY event_date
        ORDER BY event_date;
    """

    return execute_query(query)


def get_monthly_storm_activity():
    query = """
        SELECT year, month, COUNT(*) AS total_events
        FROM public.noaa_storms
        WHERE year IS NOT NULL AND month IS NOT NULL
        GROUP BY year, month
        ORDER BY MIN(begin_date_time);
    """

    return execute_query(query)


def get_damage_by_event_type():
    query = """
        SELECT event_type,
            SUM(property_damage_usd) AS property_damage,
            SUM(crop_damage_usd) AS crop_damage,
            SUM(COALESCE(property_damage_usd, 0)
                + COALESCE(crop_damage_usd, 0)) AS reported_total_damage
        FROM public.noaa_storms
        WHERE event_type IS NOT NULL
            AND (property_damage_usd IS NOT NULL OR crop_damage_usd IS NOT NULL)
        GROUP BY event_type
        ORDER BY reported_total_damage DESC, event_type;
    """
    return execute_query(query)


def get_damage_by_geographic_area():
    query = """
        SELECT state,
            SUM(property_damage_usd) AS property_damage,
            SUM(crop_damage_usd) AS crop_damage,
            SUM(COALESCE(property_damage_usd, 0)
                + COALESCE(crop_damage_usd, 0)) AS reported_total_damage
        FROM public.noaa_storms
        WHERE state IS NOT NULL
            AND (property_damage_usd IS NOT NULL OR crop_damage_usd IS NOT NULL)
        GROUP BY state
        ORDER BY reported_total_damage DESC, state
        LIMIT 15;
    """
    return execute_query(query)


def show_damage_ranking(records, damage_column, title, color):
    ranking = (
        records.dropna(subset=[damage_column])
        .sort_values([damage_column, "event_type"], ascending=[False, True])
        .head(15)
    )
    if ranking.empty:
        st.warning("No reported damage values are available for this category.")
        return

    chart = px.bar(
        ranking,
        x=damage_column,
        y="event_type",
        orientation="h",
        title=title,
        labels={damage_column: "Reported Damage (USD)", "event_type": "Event Type"},
        color_discrete_sequence=[color],
    )
    chart.update_yaxes(categoryorder="total ascending")
    chart.update_layout(height=650, xaxis_tickprefix="$")
    chart.update_traces(hovertemplate="%{y}<br>$%{x:,.2f}<extra></extra>")
    st.plotly_chart(chart, width="stretch")


def get_human_impact(group_column):
    if group_column not in ("event_type", "state"):
        raise ValueError("Unsupported human impact grouping.")

    query = f"""
        SELECT {group_column},
            SUM(injuries_direct) AS direct_injuries,
            SUM(injuries_indirect) AS indirect_injuries,
            SUM(deaths_direct) AS direct_deaths,
            SUM(deaths_indirect) AS indirect_deaths,
            SUM(COALESCE(injuries_direct, 0)
                + COALESCE(injuries_indirect, 0)) AS total_injuries,
            SUM(COALESCE(deaths_direct, 0)
                + COALESCE(deaths_indirect, 0)) AS total_fatalities
        FROM public.noaa_storms
        WHERE {group_column} IS NOT NULL
        GROUP BY {group_column};
    """
    return execute_query(query)


def show_casualty_composition(direct, indirect, title, colors):
    composition = pd.DataFrame(
        {"impact_type": ["Direct", "Indirect"], "reported_count": [direct, indirect]}
    ).dropna(subset=["reported_count"])
    if composition.empty or composition["reported_count"].sum() <= 0:
        st.info("No positive reported counts are available for this chart.")
        return

    chart = px.pie(
        composition,
        names="impact_type",
        values="reported_count",
        color="impact_type",
        color_discrete_map=colors,
        hole=0.55,
        title=title,
    )
    chart.update_traces(
        textinfo="label+percent",
        hovertemplate="%{label}<br>Reported count: %{value:,}<extra></extra>",
    )
    st.plotly_chart(chart, width="stretch")


def show_casualty_ranking(records, group_column, impact, colors):
    if impact == "injuries":
        direct_column = "direct_injuries"
        indirect_column = "indirect_injuries"
    else:
        direct_column = "direct_deaths"
        indirect_column = "indirect_deaths"

    total_column = f"total_{impact}"
    group_label = "Event Type" if group_column == "event_type" else "Geographic Area"
    ranking = (
        records.loc[records[total_column] > 0]
        .sort_values([total_column, group_column], ascending=[False, True])
        .head(15)
    )
    if ranking.empty:
        st.info(f"No positive reported {impact} are available for this ranking.")
        return

    chart_data = ranking.melt(
        id_vars=[group_column],
        value_vars=[direct_column, indirect_column],
        var_name="impact_type",
        value_name="reported_count",
    ).dropna(subset=["reported_count"])
    chart_data["impact_type"] = chart_data["impact_type"].map(
        {direct_column: "Direct", indirect_column: "Indirect"}
    )
    chart = px.bar(
        chart_data,
        x="reported_count",
        y=group_column,
        color="impact_type",
        orientation="h",
        barmode="stack",
        title=f"Top 15 {group_label}s by Reported {impact.title()}",
        labels={
            group_column: group_label,
            "reported_count": "Reported Count",
            "impact_type": "Impact Type",
        },
        color_discrete_map=colors,
    )
    chart.update_yaxes(
        categoryorder="array", categoryarray=ranking[group_column].tolist()[::-1]
    )
    chart.update_layout(height=650)
    chart.update_traces(hovertemplate="%{y}<br>Reported count: %{x:,}")
    st.plotly_chart(chart, width="stretch")

    leading = ranking.iloc[0]
    column1, column2 = st.columns(2)
    column1.metric(
        f"{group_label} with Most Reported {impact.title()}", leading[group_column]
    )
    column2.metric(f"Reported {impact.title()}", format_count(leading[total_column]))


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
    daily_activity = get_daily_storm_activity()
    monthly_activity = get_monthly_storm_activity()
    damage_by_event_type = get_damage_by_event_type()
    damage_by_area = get_damage_by_geographic_area()
    impact_by_event_type = get_human_impact("event_type")
    impact_by_area = get_human_impact("state")

except psycopg.Error:
    st.error("Unable to retrieve NOAA storm data from PostgreSQL.")
    st.stop()

statistics = storm_statistics.iloc[0]

if statistics["total_events"] == 0:
    st.warning("No NOAA storm event records are available.")
    st.stop()

total_injuries = statistics[["direct_injuries", "indirect_injuries"]].sum(min_count=1)

total_fatalities = statistics[["direct_deaths", "indirect_deaths"]].sum(min_count=1)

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

st.header("Storm Activity Trends")

st.subheader("Daily Storm Activity (UTC)")

if daily_activity.empty:
    st.warning("No valid daily storm activity records are available.")
else:
    daily_activity["event_date"] = pd.to_datetime(daily_activity["event_date"])
    peak_day = daily_activity.loc[daily_activity["total_events"].idxmax()]

    daily_chart_data = daily_activity.set_index("event_date").asfreq("D").reset_index()

    daily_chart = px.line(
        daily_chart_data,
        x="event_date",
        y="total_events",
        title="Daily Recorded Storm Events (UTC)",
        markers=True,
        labels={"event_date": "UTC Date", "total_events": "Recorded Events"},
        color_discrete_sequence=["#7C3AED"],
    )
    daily_chart.update_layout(height=450, hovermode="x unified")
    daily_chart.update_traces(connectgaps=False)
    st.plotly_chart(daily_chart, width="stretch")

    column1, column2 = st.columns(2)
    column1.metric(
        "Peak Activity Day (UTC)", peak_day["event_date"].strftime("%Y-%m-%d")
    )
    column2.metric("Events on Peak Day", format_count(peak_day["total_events"]))

    st.caption(
        "Counts are grouped by event start date in UTC. "
        "Dates without records are left as gaps, not assumed to be zero. "
        "Long-duration events may contribute to peaks on their start dates."
    )

st.divider()

st.subheader("Monthly Storm Activity (NOAA Reporting Months)")

if monthly_activity.empty:
    st.warning("No valid monthly storm activity records are available.")
else:
    monthly_activity["reporting_month"] = pd.to_datetime(
        monthly_activity["month"] + " " + monthly_activity["year"].astype(str),
        format="%B %Y",
        errors="coerce",
    )
    monthly_activity = monthly_activity.dropna(subset=["reporting_month"])
    monthly_activity = monthly_activity.sort_values("reporting_month")

    if monthly_activity.empty:
        st.warning("No recognizable NOAA reporting months are available.")
    else:
        peak_month = monthly_activity.loc[monthly_activity["total_events"].idxmax()]
        monthly_chart = px.bar(
            monthly_activity,
            x="reporting_month",
            y="total_events",
            title="Monthly Recorded Storm Events",
            text="total_events",
            labels={
                "reporting_month": "NOAA Reporting Month",
                "total_events": "Recorded Events",
            },
            color_discrete_sequence=["#EA580C"],
        )
        monthly_chart.update_layout(height=450, margin={"t": 70})
        monthly_chart.update_xaxes(dtick="M1", tickformat="%b %Y")
        monthly_chart.update_traces(
            texttemplate="%{y:,}",
            textposition="outside",
            cliponaxis=False,
            hovertemplate="%{x|%B %Y}<br>Recorded Events: %{y:,}<extra></extra>",
        )
        st.plotly_chart(monthly_chart, width="stretch")

        column1, column2, column3 = st.columns(3)
        column1.metric(
            "Peak Reporting Month", peak_month["reporting_month"].strftime("%B %Y")
        )
        column2.metric("Events in Peak Month", format_count(peak_month["total_events"]))
        column3.metric(
            "Average Events per Represented Month",
            f"{monthly_activity['total_events'].mean():,.0f}",
        )

        st.caption(
            "Monthly counts use NOAA reporting months rather than UTC months. "
            "Reporting periods may be incomplete, especially the latest month. "
            "Unrepresented months are not assumed to have zero events."
        )

st.divider()

st.header("Economic Damage Analysis")

reported_damage = pd.Series(
    [statistics["property_damage"], statistics["crop_damage"]],
    index=["Property Damage", "Crop Damage"],
)
total_reported_damage = reported_damage.sum(min_count=1)

st.metric("Total Reported Economic Damage", format_currency(total_reported_damage))

composition = (
    reported_damage.dropna().rename_axis("damage_type").reset_index(name="damage_usd")
)
composition["damage_usd"] = pd.to_numeric(composition["damage_usd"])

if not composition.empty and composition["damage_usd"].sum() > 0:
    damage_chart = px.pie(
        composition,
        names="damage_type",
        values="damage_usd",
        hole=0.55,
        title="Reported Property and Crop Damage Composition",
        color="damage_type",
        color_discrete_map={
            "Property Damage": "#2563EB",
            "Crop Damage": "#059669",
        },
    )
    damage_chart.update_traces(
        textinfo="label+percent",
        hovertemplate="%{label}<br>$%{value:,.2f}<extra></extra>",
    )
    st.plotly_chart(damage_chart, width="stretch")
else:
    st.info("No positive reported damage total is available for composition.")

st.subheader("Damage Data Completeness")
column1, column2 = st.columns(2)
for column, label, missing_key in [
    (column1, "Property Damage", "missing_property_damage"),
    (column2, "Crop Damage", "missing_crop_damage"),
]:
    missing = statistics[missing_key]
    available = statistics["total_events"] - missing
    available_percentage = available / statistics["total_events"] * 100
    column.metric(f"{label} Available", f"{available_percentage:.2f}%")
    column.caption(f"{available:,} available records; {missing:,} missing records.")

st.caption(
    "Reported totals include available estimates only. "
    "Missing values remain unknown; available values may include reported zeros."
)

st.subheader("Economic Damage by Storm Event Type")

if damage_by_event_type.empty:
    st.warning("No reported economic damage by event type is available.")
else:
    for damage_column in ["property_damage", "crop_damage", "reported_total_damage"]:
        damage_by_event_type[damage_column] = pd.to_numeric(
            damage_by_event_type[damage_column]
        )
    highest_damage_event = damage_by_event_type.iloc[0]
    column1, column2 = st.columns(2)
    column1.metric("Highest Damage Event Type", highest_damage_event["event_type"])
    column2.metric(
        "Combined Reported Damage",
        format_currency(highest_damage_event["reported_total_damage"]),
    )
    show_damage_ranking(
        damage_by_event_type,
        "property_damage",
        "Top 15 Event Types by Reported Property Damage",
        "#2563EB",
    )
    show_damage_ranking(
        damage_by_event_type,
        "crop_damage",
        "Top 15 Event Types by Reported Crop Damage",
        "#059669",
    )

st.subheader("Economic Damage by Geographic Area")

if damage_by_area.empty:
    st.warning("No reported geographic economic damage is available.")
else:
    highest_damage_area = damage_by_area.iloc[0]
    column1, column2 = st.columns(2)
    column1.metric("Highest Damage Geographic Area", highest_damage_area["state"])
    column2.metric(
        "Combined Reported Damage",
        format_currency(highest_damage_area["reported_total_damage"]),
    )
    geographic_damage = damage_by_area.melt(
        id_vars=["state"],
        value_vars=["property_damage", "crop_damage"],
        var_name="damage_type",
        value_name="damage_usd",
    ).dropna(subset=["damage_usd"])
    geographic_damage["damage_usd"] = pd.to_numeric(geographic_damage["damage_usd"])
    geographic_damage["damage_type"] = geographic_damage["damage_type"].map(
        {"property_damage": "Property Damage", "crop_damage": "Crop Damage"}
    )
    geographic_damage_chart = px.bar(
        geographic_damage,
        x="damage_usd",
        y="state",
        color="damage_type",
        orientation="h",
        barmode="stack",
        title="Top 15 Geographic Areas by Combined Reported Damage",
        labels={
            "state": "Geographic Area",
            "damage_usd": "Reported Damage (USD)",
            "damage_type": "Damage Type",
        },
        color_discrete_map={
            "Property Damage": "#2563EB",
            "Crop Damage": "#059669",
        },
    )
    geographic_damage_chart.update_yaxes(
        categoryorder="array",
        categoryarray=damage_by_area["state"].tolist()[::-1],
    )
    geographic_damage_chart.update_layout(height=650, xaxis_tickprefix="$")
    geographic_damage_chart.update_traces(hovertemplate="%{y}<br>$%{x:,.2f}")
    st.plotly_chart(geographic_damage_chart, width="stretch")

st.caption(
    "Rankings reflect available reported estimates, not complete economic losses. "
    "Unknown damage components are omitted from chart bars and reported subtotals."
)

st.divider()

st.header("Injury and Fatality Analysis")

column1, column2 = st.columns(2)
column1.metric("Total Reported Injuries", format_count(total_injuries))
column2.metric("Total Reported Fatalities", format_count(total_fatalities))

injury_colors = {"Direct": "#2563EB", "Indirect": "#EA580C"}
fatality_colors = {"Direct": "#B91C1C", "Indirect": "#F59E0B"}

column1, column2 = st.columns(2)
with column1:
    show_casualty_composition(
        statistics["direct_injuries"],
        statistics["indirect_injuries"],
        "Reported Injury Composition",
        injury_colors,
    )
with column2:
    show_casualty_composition(
        statistics["direct_deaths"],
        statistics["indirect_deaths"],
        "Reported Fatality Composition",
        fatality_colors,
    )

st.subheader("Casualty Data Completeness")
for column, (label, missing_key) in zip(
    st.columns(4),
    [
        ("Direct Injuries", "missing_direct_injuries"),
        ("Indirect Injuries", "missing_indirect_injuries"),
        ("Direct Fatalities", "missing_direct_deaths"),
        ("Indirect Fatalities", "missing_indirect_deaths"),
    ],
    strict=True,
):
    missing = statistics[missing_key]
    available = statistics["total_events"] - missing
    percentage = available / statistics["total_events"] * 100
    column.metric(f"{label} Available", f"{percentage:.2f}%")
    column.caption(f"{missing:,} missing records")

st.subheader("Human Impact by Storm Event Type")
show_casualty_ranking(impact_by_event_type, "event_type", "injuries", injury_colors)
show_casualty_ranking(impact_by_event_type, "event_type", "fatalities", fatality_colors)

st.subheader("Human Impact by Geographic Area")
show_casualty_ranking(impact_by_area, "state", "injuries", injury_colors)
show_casualty_ranking(impact_by_area, "state", "fatalities", fatality_colors)

st.caption(
    "Counts reflect available reported impacts, not population-adjusted risk. "
    "Missing components are unknown and omitted from reported subtotals. "
    "Rankings exclude unclassified groups and groups without positive totals."
)

st.divider()

st.caption(
    "Data source: National Oceanic and Atmospheric Administration "
    "(NOAA) Storm Events Database."
)
