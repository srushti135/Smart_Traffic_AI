# Processing Workflow

```mermaid
sequenceDiagram
    participant User
    participant Streamlit
    participant YOLO
    participant Modules
    participant SQLite
    participant Reports

    User->>Streamlit: Upload image or video
    Streamlit->>Streamlit: Validate extension and size
    Streamlit->>YOLO: Decode frames and infer
    YOLO-->>Modules: Boxes, classes, confidence
    Modules->>Modules: Track, density, incident screening
    Modules->>SQLite: Store analysis and incidents
    SQLite-->>Streamlit: Return records
    Streamlit->>Reports: Generate CSV/PDF on request
    Reports-->>User: Download report
```
