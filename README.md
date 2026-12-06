<div align="center">

# Smart Traffic Intelligence

### Computer vision and analytics for traffic media

Analyze traffic images and videos with pretrained YOLO vehicle detection, review
traffic trends, ask questions about saved analyses, and export reports.

[![Python](https://img.shields.io/badge/Python-3.10--3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Tests](https://img.shields.io/badge/tests-pytest-informational)](tests/)

</div>

Smart Traffic Intelligence is a final-year AI/ML project that turns traffic media into
vehicle detections, stored analysis records, visual analytics, and downloadable reports.
The dashboard uses a black-on-white theme.

> **Safety note:** This is a research and demonstration tool. Potential incident screening
> is not an accident-confirmation system. Every alert needs human review.

## What it does

- Detects cars, buses, trucks, and motorcycles in uploaded images and videos using
  pretrained YOLOv8 weights.
- Draws class labels and confidence scores over detected vehicles.
- Provides a lightweight centroid tracker and regional traffic-density classification.
- Includes a rule-based potential-incident module. It is experimental and not a reliable
  accident detector.
- Forecasts vehicle counts from stored analyses using a Ridge regression lag model and
  reports MAE/RMSE when historical records are sufficient.
- Answers supported traffic questions using saved SQLite records rather than invented
  statistics.
- Shows historical analytics and exports records as CSV or PDF.
- Provides FastAPI endpoints for health, stored analyses, and summary analytics.

## Dashboard pages

Overview · Traffic Upload · Vehicle Detection · Vehicle Tracking · Traffic Density ·
Accident Monitoring · Congestion Prediction · NLP Assistant · Reports & History · About

## Quick start

### Requirements

- Python 3.10–3.12
- 8 GB RAM recommended for local demonstrations
- Internet access on first model load unless the included local weights are used
- Optional NVIDIA CUDA GPU for faster video inference

### Install

Linux/macOS:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Launch the dashboard

```bash
streamlit run app.py
```

Open the local address printed by Streamlit (usually <http://localhost:8501>).
Upload an image or video, choose a confidence threshold, and select **Process media**.

### Launch the API (optional)

In another terminal:

```bash
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

| Endpoint | Purpose |
|---|---|
| `/api/health` | API health check |
| `/api/analyses` | Recent saved analysis records |
| `/api/analytics` | Aggregate vehicle, incident, and heavy-density counts |
| `/docs` | Interactive OpenAPI documentation |

### Run tests

```bash
pytest -q
```

## Try the included sample data

The repository includes small synthetic assets; no large dataset download is needed:

- [`sample_data/traffic_sample.jpg`](sample_data/traffic_sample.jpg)
- [`sample_data/traffic_sample.mp4`](sample_data/traffic_sample.mp4)
- [`sample_data/traffic_history.csv`](sample_data/traffic_history.csv)
- [Sample data and dataset preparation notes](sample_data/README.md)

The image and video are generated illustrations, not real traffic footage. They are useful
for exercising upload and processing flows, but they are **not suitable for evaluating
real-world detector accuracy**.

To regenerate these sample files:

```bash
python generate_samples.py
```

## How it is organized

```text
app.py                  Streamlit application and page navigation
config.py               Paths, upload limits, and vehicle classes
frontend/               Dashboard, upload component, charts, and theme
backend/                FastAPI application and routes
modules/                Detection, tracking, density, forecasting, NLP, reports
database/               SQLAlchemy models and SQLite session management
utils/                  Media preprocessing and detection visualization
models/                 Local YOLOv8 weights
sample_data/            Synthetic media and historical example CSV
tests/                  Focused module tests
docs/                   Architecture, workflow, use case, report, presentation
```

## Model, metrics, and limitations

### Vehicle detection

The project uses pretrained YOLOv8 inference. It does not claim that this repository trained
a custom detector. The application does not report fabricated precision, recall, mAP50,
or mAP50-95 values. To report those metrics, evaluate against a properly labeled, held-out
test dataset and document the dataset split and evaluation procedure.

### Tracking and incidents

The current centroid tracker is a lightweight baseline, not ByteTrack or DeepSORT. The
potential-incident rules use bounding-box overlap and movement cues to flag cases for review.
They can miss real incidents and produce false alerts; do not use them for emergency response
or as evidence that an accident occurred.

### Congestion forecasting

The Ridge lag model needs enough saved analysis records to produce a meaningful hold-out
evaluation. Its forecast is a demonstration baseline—not a validated road-network forecast.
Forecast quality depends on the quantity, cadence, and representativeness of the stored data.

### Data and privacy

Use only media and datasets you have permission to process. Review dataset licenses and
attribution requirements before research use. Avoid uploading identifiable or sensitive
footage unless you have an appropriate lawful basis and safeguards.

## Public dataset starting points

- [UA-DETRAC](https://detrac-db.rit.albany.edu/) — vehicle detection and tracking research.
- [NVIDIA AI City Challenge](https://www.aicitychallenge.org/) — traffic-analysis challenges.
- [Roboflow Universe traffic search](https://universe.roboflow.com/search?q=traffic) —
  check the license on each dataset page.
- [Kaggle traffic-accident search](https://www.kaggle.com/search?q=traffic+accident) —
  review each dataset's provenance, license, and annotation quality.

For YOLO training or evaluation, prepare annotated images and labels in the format described
in [sample_data/README.md](sample_data/README.md). Dataset download and training are not
required to run the included demo.

## Reports and stored data

Analysis records are stored in the local `smart_traffic.db` SQLite database. Uploaded and
processed files are kept under `uploads/`; generated reports are written under `reports/`.
These runtime files are ignored by Git, while the small synthetic samples and model weights
are included in the repository.

## Documentation

- [System architecture](docs/architecture.md)
- [Use-case diagram](docs/use-case.md)
- [Processing workflow](docs/workflow.md)
- [Final-year project report](docs/internship_report.md)
- [Presentation outline](docs/presentation.md)

## Production considerations

This repository is designed as a local academic demonstration. Before public deployment,
add authentication and authorization, enforce upload quotas and retention policies, secure
the API/CORS configuration, use managed object storage, and move long-running inference into
a worker queue. For multi-user deployments, replace SQLite with PostgreSQL and review data
protection requirements.
