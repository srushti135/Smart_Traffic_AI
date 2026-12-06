from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import cv2
import numpy as np

from config import DEFAULT_MODEL, MODEL_DIR, VEHICLE_CLASSES
from utils.visualization import draw_detections


@dataclass
class DetectionResult:
    detections: list[dict]
    counts: dict[str, int]
    frame: np.ndarray


class VehicleDetector:
    def __init__(self, model_path: str | None = None, confidence: float = 0.35):
        self.model_path = model_path or str(MODEL_DIR / DEFAULT_MODEL)
        self.confidence = confidence
        self.model = None

    def load(self):
        if self.model is not None:
            return
        try:
            from ultralytics import YOLO
            candidate = Path(self.model_path)
            if candidate.exists():
                self.model = YOLO(str(candidate))
            else:
                self.model = YOLO("yolov8n.pt")
        except Exception as exc:
            raise RuntimeError(
                "YOLO is unavailable or weights could not be loaded. "
                "Install requirements and verify internet/model cache."
            ) from exc

    def infer(self, frame: np.ndarray) -> DetectionResult:
        self.load()
        results = self.model.predict(frame, conf=self.confidence, verbose=False)[0]
        detections = []
        for box in results.boxes:
            class_id = int(box.cls.item())
            if class_id not in VEHICLE_CLASSES:
                continue
            x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
            detections.append({
                "bbox": [float(x1), float(y1), float(x2), float(y2)],
                "class_id": class_id,
                "class_name": VEHICLE_CLASSES[class_id],
                "confidence": float(box.conf.item()),
            })
        counts = dict(Counter(d["class_name"] for d in detections))
        for name in ("car", "motorcycle", "bus", "truck"):
            counts.setdefault(name, 0)
        return DetectionResult(detections, counts, draw_detections(frame, detections))


def process_video(
    detector: VehicleDetector,
    input_path: str,
    output_path: str,
    progress_callback=None,
):
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        raise ValueError("Could not open the input video.")

    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    writer = cv2.VideoWriter(output_path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))
    if not writer.isOpened():
        cap.release()
        raise RuntimeError("Could not initialize processed video output.")

    frame_counts = []
    frame_number = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            result = detector.infer(frame)
            writer.write(result.frame)
            frame_counts.append(result.counts)
            frame_number += 1
            if progress_callback:
                progress_callback(frame_number / max(total, 1))
    finally:
        cap.release()
        writer.release()

    aggregate = {name: sum(row[name] for row in frame_counts) for name in ("car", "motorcycle", "bus", "truck")}
    return {
        "frame_count": frame_number,
        "duration_seconds": frame_number / fps,
        "fps": fps,
        "aggregate_detections": aggregate,
        "peak_vehicles": max((sum(row.values()) for row in frame_counts), default=0),
    }
