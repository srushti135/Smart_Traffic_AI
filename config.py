from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE_URL = f"sqlite:///{BASE_DIR / 'smart_traffic.db'}"
MODEL_DIR = BASE_DIR / "models"
SAMPLE_DIR = BASE_DIR / "sample_data"
REPORT_DIR = BASE_DIR / "reports"
UPLOAD_DIR = BASE_DIR / "uploads"
DEFAULT_MODEL = "yolov8n.pt"

VEHICLE_CLASSES = {
    2: "car",
    3: "motorcycle",
    5: "bus",
    7: "truck",
}

MAX_UPLOAD_MB = 500
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}
ALLOWED_VIDEO_EXTENSIONS = {".mp4", ".avi"}

for directory in (MODEL_DIR, SAMPLE_DIR, REPORT_DIR, UPLOAD_DIR):
    directory.mkdir(parents=True, exist_ok=True)
