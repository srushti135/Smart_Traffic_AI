import pandas as pd
import plotly.express as px
import streamlit as st

from database.db_manager import session_scope
from database.models import Analysis


def render_analytics(title: str):
    st.markdown(f"## {title}")
    with session_scope() as session:
        rows = session.query(Analysis).order_by(Analysis.created_at.desc()).all()
    if not rows:
        st.info("Historical analytics will appear after processing media.")
        return
    df = pd.DataFrame([{
        "Date": row.created_at.date(),
        "File": row.filename,
        "Vehicles": row.total_vehicles,
        "Density": row.density,
        "Peak": row.peak_vehicles,
        "Cars": row.car_count,
        "Motorcycles": row.motorcycle_count,
        "Buses": row.bus_count,
        "Trucks": row.truck_count,
    } for row in rows])
    date_filter = st.date_input("From date", value=df["Date"].min())
    filtered = df[df["Date"] >= date_filter]
    c1, c2 = st.columns(2)
    with c1:
        fig = px.histogram(filtered, x="Density", color="Density")
        fig.update_layout(template="plotly_white", paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
                          font={"color": "#111111"}, colorway=["#111111", "#555555", "#777777", "#999999"])
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.pie(filtered, names="Density", title="Traffic density distribution")
        fig.update_layout(template="plotly_white", paper_bgcolor="#ffffff",
                          font={"color": "#111111"}, colorway=["#111111", "#555555", "#777777", "#999999"])
        st.plotly_chart(fig, use_container_width=True)
    st.dataframe(filtered, use_container_width=True)
