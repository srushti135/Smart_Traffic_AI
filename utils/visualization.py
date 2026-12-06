import cv2
import numpy as np

COLORS = {
    "car": (40, 180, 255),
    "motorcycle": (80, 220, 120),
    "bus": (255, 170, 60),
    "truck": (170, 120, 255),
}


def draw_detections(frame: np.ndarray, detections: list[dict]) -> np.ndarray:
    output = frame.copy()
    for item in detections:
        x1, y1, x2, y2 = map(int, item["bbox"])
        label = f"{item['class_name']} {item['confidence']:.2f}"
        color = COLORS.get(item["class_name"], (0, 220, 220))
        cv2.rectangle(output, (x1, y1), (x2, y2), color, 2)
        cv2.putText(output, label, (x1, max(20, y1 - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2)
    return output
