from dataclasses import dataclass

import numpy as np


@dataclass
class PotentialIncident:
    frame_number: int
    timestamp_seconds: float
    incident_type: str
    severity: str
    description: str


class IncidentDetector:
    """Rule-based potential-event detector, not an accident-confirmation model."""

    def __init__(self, overlap_threshold: float = 0.32, min_speed: float = 4.0):
        self.overlap_threshold = overlap_threshold
        self.min_speed = min_speed

    @staticmethod
    def intersection_over_union(a: list[float], b: list[float]) -> float:
        x1 = max(a[0], b[0])
        y1 = max(a[1], b[1])
        x2 = min(a[2], b[2])
        y2 = min(a[3], b[3])
        intersection = max(0, x2 - x1) * max(0, y2 - y1)
        area_a = max(0, a[2] - a[0]) * max(0, a[3] - a[1])
        area_b = max(0, b[2] - b[0]) * max(0, b[3] - b[1])
        union = area_a + area_b - intersection
        return intersection / union if union else 0

    def analyze(
        self,
        detections: list[dict],
        previous_centers: dict[int, tuple[float, float]],
        frame_number: int,
        fps: float,
    ) -> tuple[list[PotentialIncident], dict[int, tuple[float, float]]]:
        incidents = []
        centers = {}
        for index, detection in enumerate(detections):
            x1, y1, x2, y2 = detection["bbox"]
            center = ((x1 + x2) / 2, (y1 + y2) / 2)
            centers[index] = center
            if index in previous_centers:
                previous = previous_centers[index]
                speed = float(np.linalg.norm(np.array(center) - np.array(previous)) * fps)
                if speed >= self.min_speed:
                    for other_index, other_detection in enumerate(detections):
                        if other_index <= index:
                            continue
                        iou = self.intersection_over_union(detection["bbox"], other_detection["bbox"])
                        if iou >= self.overlap_threshold:
                            incidents.append(PotentialIncident(
                                frame_number=frame_number,
                                timestamp_seconds=frame_number / fps,
                                incident_type="Potential collision or abrupt interaction",
                                severity="High" if iou >= 0.5 else "Review",
                                description=(
                                    "Bounding boxes overlap unexpectedly and require human verification; "
                                    "this rule is not an accident confirmation."
                                ),
                            ))
        return incidents, centers
