from pathlib import Path

import cv2
import numpy as np
import pandas as pd

from config import SAMPLE_DIR

SAMPLE_DIR.mkdir(parents=True, exist_ok=True)

canvas = np.full((720, 1280, 3), 52, dtype=np.uint8)
cv2.rectangle(canvas, (0, 300), (1280, 720), (78, 82, 86), -1)
for y in (390, 540, 690):
    cv2.line(canvas, (0, y), (1280, y), (220, 220, 220), 3)
for x in range(0, 1280, 110):
    cv2.line(canvas, (x, 465), (x + 55, 465), (235, 235, 235), 6)

vehicles = [
    (80, 330, 230, 420, (40, 180, 255)),
    (320, 480, 470, 590, (255, 170, 60)),
    (650, 340, 790, 430, (170, 120, 255)),
    (880, 580, 1040, 680, (80, 220, 120)),
]
for x1, y1, x2, y2, color in vehicles:
    cv2.rectangle(canvas, (x1, y1), (x2, y2), color, -1)
    cv2.rectangle(canvas, (x1 + 20, y1 - 30), (x2 - 20, y1), color, -1)

cv2.imwrite(str(SAMPLE_DIR / "traffic_sample.jpg"), canvas)
fourcc = cv2.VideoWriter_fourcc(*"mp4v")
writer = cv2.VideoWriter(str(SAMPLE_DIR / "traffic_sample.mp4"), fourcc, 20, (1280, 720))
for frame_number in range(120):
    frame = canvas.copy()
    offset = (frame_number * 7) % 180
    for i, (x1, y1, x2, y2, color) in enumerate(vehicles):
        shift = offset if i % 2 == 0 else -offset
        cv2.rectangle(frame, (x1 + shift, y1), (x2 + shift, y2), color, -1)
    cv2.putText(frame, "Synthetic Test Traffic", (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (245, 245, 245), 2)
    writer.write(frame)
writer.release()

historical = pd.DataFrame({
    "timestamp": pd.date_range("2026-12-01", periods=48, freq="h"),
    "vehicle_count": [
        3, 2, 2, 3, 5, 8, 12, 15, 18, 20, 19, 16,
        14, 13, 15, 17, 21, 24, 22, 19, 16, 12, 8, 5,
        4, 3, 2, 3, 6, 9, 14, 17, 20, 21, 18, 15,
        13, 14, 16, 19, 23, 25, 21, 18, 14, 10, 7, 5,
    ],
    "density": [
        "Low", "Low", "Low", "Low", "Low", "Low", "Moderate", "Moderate",
        "Heavy", "Heavy", "Heavy", "Moderate", "Moderate", "Moderate",
        "Moderate", "Moderate", "Heavy", "Heavy", "Heavy", "Heavy",
        "Moderate", "Moderate", "Low", "Low", "Low", "Low", "Low", "Low",
        "Low", "Moderate", "Moderate", "Moderate", "Heavy", "Heavy",
        "Heavy", "Moderate", "Moderate", "Moderate", "Moderate", "Heavy",
        "Heavy", "Heavy", "Heavy", "Heavy", "Moderate", "Moderate", "Low", "Low",
    ],
})
historical.to_csv(SAMPLE_DIR / "traffic_history.csv", index=False)
print(f"Created sample assets in {SAMPLE_DIR}")
