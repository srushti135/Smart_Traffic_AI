import pandas as pd
import plotly.express as px
import streamlit as st

from database.db_manager import session_scope
from database.models import Analysis, Incident


def kpi_card(label: str, value, accent: bool = False):
    css = " kpi-accent" if accent else ""
    return f'<div class="kpi-card"><div class="kpi-label">{label}</div><div class="kpi-value{css}">{value}</div></div>'


def render_overview():
    st.markdown('<div class="status-live">SYSTEM ONLINE</div>', unsafe_allow_html=True)
    st.markdown("## Overview Dashboard")
    st.caption("Traffic intelligence operations and historical performance")

    with session_scope() as session:
        analyses = session.query(Analysis).order_by(Analysis.created_at.desc()).all()
        total = sum(row.total_vehicles for row in analyses)
        cars = sum(row.car_count for row in analyses)
        buses = sum(row.bus_count for row in analyses)
        trucks = sum(row.truck_count for row in analyses)
        motorcycles = sum(row.motorcycle_count for row in analyses)
        heavy = sum(row.density == "Heavy" for row in analyses)
        incidents = sum(len(row.incidents) for row in analyses)
        avg_density = sum(row.peak_vehicles for row in analyses) / len(analyses) if analyses else 0

    st.markdown(
        '<div class="kpi-grid">'
        + kpi_card("Total vehicles", f"{total:,}", True)
        + kpi_card("Cars", f"{cars:,}")
        + kpi_card("Heavy events", f"{heavy:,}")
        + kpi_card("Potential alerts", f"{incidents:,}")
        + "</div>",
        unsafe_allow_html=True,
    )
    st.write("")
    c1, c2, c3 = st.columns(3)
    c1.metric("Buses", buses)
    c2.metric("Trucks", trucks)
    c3.metric("Motorcycles", motorcycles)

    if not analyses:
        st.info("No analyses yet. Open Traffic Upload to process your first image or video.")
        return

    df = pd.DataFrame([{
        "created_at": row.created_at,
        "filename": row.filename,
        "Vehicles": row.total_vehicles,
        "Cars": row.car_count,
        "Buses": row.bus_count,
        "Trucks": row.truck_count,
        "Motorcycles": row.motorcycle_count,
        "Density": row.density,
    } for row in analyses])

    left, right = st.columns(2)
    with left:
        fig = px.bar(df, x="filename", y=["Cars", "Buses", "Trucks", "Motorcycles"], barmode="group")
        fig.update_layout(template="plotly_white", paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
                          font={"color": "#111111"}, colorway=["#111111", "#555555", "#777777", "#999999"])
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig = px.line(df.sort_values("created_at"), x="created_at", y="Vehicles", markers=True)
        fig.update_layout(template="plotly_white", paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
                          font={"color": "#111111"}, colorway=["#111111", "#555555", "#777777", "#999999"])
        st.plotly_chart(fig, use_container_width=True)
