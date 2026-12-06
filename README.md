# AI-Powered Smart Traffic Intelligence

A production-style final-year AI/ML project for vehicle detection, tracking, density analysis,
potential incident monitoring, congestion forecasting, database-grounded NLP assistance,
interactive analytics, and report generation.

> The application detects and screens. It does not claim that normal object detection or
> bounding-box overlap can confirm accidents. Potential incidents require human verification.

## Features

- Streamlit enterprise dashboard with dark navy/cyan UI
- YOLOv8 pretrained vehicle detection for images and videos
- Custom centroid tracking, trails, and virtual-line-ready track state
- Region density classification: Low, Moderate, and Heavy
- Rule-based potential-collision screening
- Ridge regression congestion forecasting with MAE/RMSE
- SQLite/SQLAlchemy analysis and incident history
- NLP assistant that answers from stored database records
- Plotly analytics and date filtering
- CSV and PDF report downloads
- FastAPI health, analysis, and analytics endpoints

## Architecture

```text
Streamlit UI -> Python modules -> SQLite / SQLAlchemy
      |              |                   |
   Upload          YOLO CV           Analysis data
   Analytics       Tracking           Incident records
   Chat            Forecast           Reports

FastAPI API -> SQLite / SQLAlchemy
```

See [docs/architecture.md](docs/architecture.md), [docs/use-case.md](docs/use-case.md),
and [docs/workflow.md](docs/workflow.md).

## Folder Structure

```text
smart_traffic_intelligence/
├── app.py
├── config.py
├── requirements.txt
├── frontend/
├── backend/
├── modules/
├── database/
├── utils/
├── models/
├── sample_data/
├── reports/
├── docs/
└── tests/
```

## Installation

Tested with Python 3.10-3.12.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python generate_samples.py
```

## Run the Dashboard

```bash
streamlit run app.py
```

Open `http://localhost:8501`.

## Run the API

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

- Health: `http://localhost:8000/api/health`
- Analyses: `http://localhost:8000/api/analyses`
- Analytics: `http://localhost:8000/api/analytics`

## Run Tests

```bash
pytest -q
```

## Model Behavior and Evaluation

The application loads pretrained `yolov8n.pt` weights through Ultralytics. If a local
`models/yolov8n.pt` exists, it is preferred. YOLO is used for real pretrained inference,
not for fabricated fine-tuned accuracy.

For an academic deployment:

1. Obtain a legitimate labeled dataset.
2. Run inference on the held-out test split.
3. Record precision, recall, mAP50, and mAP50-95.
4. Add the measured values to a clearly marked validation section.

Do not claim these metrics from pretrained weights without measurement.

## Public Dataset Guidance

- **UA-DETRAC:** <https://detrac-db.rit.albany.edu/>
  - Detection/tracking research; review the official terms and attribution requirements.
- **NVIDIA AI City Challenge:** <https://www.aicitychallenge.org/>
  - City-scale traffic challenges; dataset access and licenses vary by challenge year.
- **Roboflow traffic datasets:** <https://universe.roboflow.com/search?q=traffic>
  - Review each dataset card for an individual license and required attribution.
- **Kaggle accident datasets:** <https://www.kaggle.com/search?q=traffic+accident>
  - Review data and media licenses before research use.

The built-in synthetic sample assets require no download and are intentionally small.

Dataset preparation:

```text
dataset/
├── images/train
├── images/val
├── labels/train
└── labels/val
```

Convert annotations to YOLO format. Keep public datasets in `data/` and never commit
unlicensed data or credentials. For accident model research, require reviewable frames,
video provenance, and explicit human annotations.

## Hardware Requirements

- Minimum: 4-core CPU, 8 GB RAM
- Recommended: CUDA GPU with 6 GB VRAM
- Storage: 2 GB base dependencies plus user-upload storage
- Video: downscale to 720p or lower for real-time CPU inference
- Offline: place a model weight in `models/yolov8n.pt`

## Deployment Notes

SQLite is suitable for demonstrations and single-instance deployments. For production,
replace SQLite with PostgreSQL and configure object storage for uploaded and processed media.
Use a Celery/RQ worker or dedicated inference service for long videos instead of running
expensive processing in a web request.

## Project Report and Presentation

- [Internship report](/docs/internship_report.md)
- [Presentation outline](/docs/presentation.md)
- [Architecture diagram](/docs/architecture.md)
