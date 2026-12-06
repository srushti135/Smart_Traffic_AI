from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from config import REPORT_DIR, UPLOAD_DIR, ALLOWED_IMAGE_EXTENSIONS, ALLOWED_VIDEO_EXTENSIONS
from database.db_manager import session_scope
from database.models import Analysis, Incident
from frontend.dashboard import render_overview
from frontend.analytics import render_analytics
from frontend.upload import upload_widget
from modules.accident import IncidentDetector
from modules.density import analyze_regions
from modules.detection import VehicleDetector, process_video
from modules.nlp_assistant import TrafficAssistant
from modules.prediction import CongestionForecaster
from modules.reporting import export_csv, export_pdf
from modules.tracking import CentroidTracker, draw_tracking

st.set_page_config(
    page_title="Smart Traffic Intelligence",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded",
)

css_path = Path(__file__).parent / "frontend" / "styles.css"
if css_path.exists():
    st.markdown(f"<style>{css_path.read_text()}</style>", unsafe_allow_html=True)

with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="brand-mark">AI</div><div>Traffic Intelligence</div></div>',
        unsafe_allow_html=True,
    )
    page = st.radio(
        "Navigation",
        [
            "Overview Dashboard",
            "Traffic Video Upload",
            "Vehicle Detection",
            "Vehicle Tracking",
            "Traffic Density",
            "Accident Monitoring",
            "Congestion Prediction",
            "NLP Assistant",
            "Reports & History",
            "About Project",
        ],
        label_visibility="collapsed",
    )
    st.caption("Production Demo • YOLO + ML")


def save_analysis(filename: str, media_type: str, counts: dict, density: str, peak: int,
                  processed_path: str, duration: float = 0, frame_count: int = 0, fps: float = 0):
    aggregate = sum(counts.values())
    with session_scope() as session:
        row = Analysis(
            filename=filename,
            media_type=media_type,
            duration_seconds=duration,
            frame_count=frame_count,
            fps=fps,
            total_vehicles=aggregate,
            car_count=counts.get("car", 0),
            motorcycle_count=counts.get("motorcycle", 0),
            bus_count=counts.get("bus", 0),
            truck_count=counts.get("truck", 0),
            density=density,
            peak_vehicles=peak,
            processed_path=processed_path,
        )
        session.add(row)
        session.flush()
        return row.id


if page == "Overview Dashboard":
    render_overview()

elif page == "Traffic Video Upload":
    st.markdown("## Intelligent Traffic Upload Center")
    st.caption("Upload media for YOLO inference, tracking, density and incident screening")
    media = upload_widget()
    confidence = st.slider("Detection confidence", 0.20, 0.80, 0.35, 0.05)
    process = st.button("Process media", type="primary")
    if process and media:
        suffix = media.suffix.lower()
        try:
            detector = VehicleDetector(confidence=confidence)
            if suffix in ALLOWED_IMAGE_EXTENSIONS:
                frame = cv2.imread(str(media))
                if frame is None:
                    st.error("The image could not be decoded.")
                else:
                    result = detector.infer(frame)
                    h, w = frame.shape[:2]
                    density = analyze_regions(w, h, result.detections)
                    processed = UPLOAD_DIR / f"processed_{media.name}"
                    cv2.imwrite(str(processed), result.frame)
                    analysis_id = save_analysis(
                        media.name, "image", result.counts, density.level,
                        density.vehicle_count, str(processed),
                    )
                    c1, c2 = st.columns(2)
                    c1.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), caption="Original", use_container_width=True)
                    c2.image(cv2.cvtColor(result.frame, cv2.COLOR_BGR2RGB), caption="AI processed", use_container_width=True)
                    st.success(f"Image analysis saved (record #{analysis_id})")
                    st.json(result.counts)
            else:
                processed = UPLOAD_DIR / f"processed_{media.stem}.mp4"
                progress = st.progress(0)
                summary = process_video(detector, str(media), str(processed), progress.progress)
                density_level = "Heavy" if summary["peak_vehicles"] >= 18 else "Moderate" if summary["peak_vehicles"] >= 8 else "Low"
                counts = {
                    "car": summary["aggregate_detections"]["car"],
                    "motorcycle": summary["aggregate_detections"]["motorcycle"],
                    "bus": summary["aggregate_detections"]["bus"],
                    "truck": summary["aggregate_detections"]["truck"],
                }
                analysis_id = save_analysis(
                    media.name, "video", counts, density_level,
                    summary["peak_vehicles"], str(processed),
                    summary["duration_seconds"], summary["frame_count"], summary["fps"],
                )
                st.success(f"Video analysis saved (record #{analysis_id})")
                st.video(str(processed))
                st.download_button("Download processed video", data=processed.read_bytes(), file_name=processed.name)
        except Exception as exc:
            st.error(str(exc))
            st.caption("Verify ultralytics/PyTorch installation and available model weights.")

elif page in ("Vehicle Detection", "Vehicle Tracking", "Traffic Density", "Accident Monitoring"):
    st.markdown(f"## {page}")
    uploaded = upload_widget()
    if not uploaded:
        st.info("Upload media to run this module.")
    elif st.button("Run analysis", type="primary"):
        try:
            detector = VehicleDetector()
            if uploaded.suffix.lower() in ALLOWED_IMAGE_EXTENSIONS:
                frame = cv2.imread(str(uploaded))
                result = detector.infer(frame)
                if page == "Vehicle Tracking":
                    tracker = CentroidTracker()
                    tracked = tracker.update(result.detections)
                    frame = draw_tracking(frame, tracked)
                elif page == "Traffic Density":
                    density = analyze_regions(frame.shape[1], frame.shape[0], result.detections)
                    st.metric("Traffic density", density.level)
                    st.bar_chart(pd.DataFrame(density.region_counts.items(), columns=["Region", "Vehicles"]).set_index("Region"))
                st.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), use_container_width=True)
                st.dataframe(pd.DataFrame(result.detections), use_container_width=True)
            else:
                cap = cv2.VideoCapture(str(uploaded))
                fps = cap.get(cv2.CAP_PROP_FPS) or 30
                ok, frame = cap.read()
                cap.release()
                if not ok:
                    st.error("Could not read the first frame.")
                else:
                    result = detector.infer(frame)
                    tracker = CentroidTracker()
                    tracked = tracker.update(result.detections)
                    density = analyze_regions(frame.shape[1], frame.shape[0], result.detections)
                    rendered = draw_tracking(frame, tracked)
                    st.image(cv2.cvtColor(rendered, cv2.COLOR_BGR2RGB), use_container_width=True)
                    st.metric("Frame vehicle count", len(result.detections))
                    st.metric("Frame density", density.level)
                    st.warning("Potential incident detection is rule-based and requires human verification.")
        except Exception as exc:
            st.error(str(exc))

elif page == "Congestion Prediction":
    st.markdown("## Traffic Congestion Prediction")
    with session_scope() as session:
        analyses = session.query(Analysis).order_by(Analysis.created_at).all()
    if len(analyses) < 2:
        st.info("At least two processed records are needed to fit and evaluate the local forecaster.")
    else:
        counts = [float(row.peak_vehicles) for row in analyses]
        horizon = st.slider("Forecast horizon (records)", 3, 24, 12)
        result = CongestionForecaster(lag_steps=min(3, max(1, len(counts) - 1))).fit_predict(counts, horizon)
        c1, c2 = st.columns(2)
        c1.metric("MAE", f"{result.mae:.2f}")
        c2.metric("RMSE", f"{result.rmse:.2f}")
        fig = go.Figure()
        fig.add_trace(go.Scatter(y=result.actual, name="Actual"))
        fig.add_trace(go.Scatter(y=result.predicted, name="Predicted"))
        fig.add_trace(go.Scatter(y=result.future, name="Future forecast"))
        fig.update_layout(template="plotly_white", paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
                          font={"color": "#111111"}, colorway=["#111111", "#555555", "#777777"])
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Evaluation uses held-out historical records. A Ridge lag model is fitted to this deployment's database.")

elif page == "NLP Assistant":
    st.markdown("## NLP Traffic Intelligence Assistant")
    question = st.text_input("Ask about stored traffic records", placeholder="What was the traffic density?")
    if st.button("Ask assistant") and question:
        with session_scope() as session:
            answer = TrafficAssistant(session).answer(question)
        st.markdown(f'<div class="panel">{answer}</div>', unsafe_allow_html=True)
    st.caption("Answers are generated only from SQLite analysis and incident records.")

elif page == "Reports & History":
    st.markdown("## Reports and History")
    with session_scope() as session:
        rows = session.query(Analysis).order_by(Analysis.created_at.desc()).all()
        if rows:
            data = [{
                "ID": row.id, "Filename": row.filename, "Date": row.created_at,
                "Vehicles": row.total_vehicles, "Density": row.density,
                "Peak": row.peak_vehicles, "Potential incidents": len(row.incidents),
            } for row in rows]
            st.dataframe(pd.DataFrame(data), use_container_width=True)
        csv_path = REPORT_DIR / "traffic_analyses.csv"
        pdf_path = REPORT_DIR / "traffic_report.pdf"
        c1, c2 = st.columns(2)
        if c1.button("Generate CSV"):
            export_csv(session, str(csv_path))
            c1.download_button("Download CSV", csv_path.read_bytes(), "traffic_analyses.csv")
        if c2.button("Generate PDF"):
            export_pdf(session, str(pdf_path))
            c2.download_button("Download PDF", pdf_path.read_bytes(), "traffic_report.pdf")

elif page == "Accident Monitoring":
    pass

else:
    st.markdown("## About This Project")
    st.markdown("""
    ### AI-Powered Smart Traffic Intelligence

    This project combines YOLO vehicle detection, tracking, traffic-density rules,
    trajectory-based potential incident screening, lag forecasting, database-grounded NLP,
    interactive analytics, CSV exports and PDF reports.

    **Important limitation:** YOLO detection and bounding-box overlap rules do not reliably
    confirm accidents. Every detected event remains "potential" until human verification.

    **Object detection:** Pretrained YOLO weights provide deployment inference. Precision,
    recall, mAP50 and mAP50-95 are deployment-validation metrics to measure after evaluating
    against a labeled public or institutional dataset. They are not fabricated here.

    **Hardware:** CPU: 8 GB RAM for demonstration; GPU: NVIDIA CUDA device with 6+ GB VRAM
    for smoother YOLO video processing. Large files should be downscaled before processing.
    """)
