# System Architecture

```mermaid
flowchart LR
    U[User] --> S[Streamlit Dashboard]
    S --> UP[Upload Validation]
    UP --> CV[YOLO Vehicle Detection]
    CV --> TR[Centroid / ByteTrack-ready Tracking]
    TR --> DN[Regional Density]
    DN --> AC[Potential Incident Rules]
    AC --> DB[(SQLite + SQLAlchemy)]
    DB --> AN[Plotly Analytics]
    DB --> NLP[Database-grounded NLP]
    DB --> RP[PDF / CSV Reporting]
    API[FastAPI] --> DB
```

## Technology Choices

- **YOLOv8n:** lightweight pretrained baseline for interactive CPU/GPU inference
- **Centroid tracking:** deployable CPU fallback with bounded memory
- **Ridge regression:** explainable lag-based baseline for sparse traffic history
- **SQLite:** portable demonstration database
- **FastAPI:** typed REST endpoint layer
- **Streamlit:** rapid interactive ML interface

Production hardware and throughput should be measured before changing model or worker choices.
