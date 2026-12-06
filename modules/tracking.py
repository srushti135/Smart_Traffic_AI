from dataclasses import dataclass, field

import cv2
import numpy as np

from utils.visualization import COLORS


@dataclass
class TrackedObject:
    track_id: int
    class_name: str
    bbox: list[float]
    center: tuple[float, float]
    trail: list[tuple[int, int]] = field(default_factory=list)
    crossed: bool = False


class CentroidTracker:
    """Lightweight Kalman-free centroid tracker for CPU-only deployments."""

    def __init__(self, max_distance: float = 90):
        self.max_distance = max_distance
        self.next_id = 1
        self.objects: dict[int, TrackedObject] = {}

    def update(self, detections: list[dict]) -> list[TrackedObject]:
        unmatched = set(self.objects)
        result = []
        for detection in detections:
            x1, y1, x2, y2 = detection["bbox"]
            center = ((x1 + x2) / 2, (y1 + y2) / 2)
            best_id = None
            best_distance = self.max_distance
            for track_id in unmatched:
                old = self.objects[track_id].center
                distance = ((center[0] - old[0]) ** 2 + (center[1] - old[1]) ** 2) ** 0.5
                if distance < best_distance:
                    best_distance = distance
                    best_id = track_id

            if best_id is None:
                track_id = self.next_id
                self.next_id += 1
                obj = TrackedObject(track_id, detection["class_name"], detection["bbox"], center)
            else:
                unmatched.remove(best_id)
                obj = self.objects[best_id]
                obj.class_name = detection["class_name"]
                obj.bbox = detection["bbox"]
                obj.center = center

            obj.trail.append((int(obj.center[0]), int(obj.center[1])))
            obj.trail = obj.trail[-30:]
            self.objects[track_id] = obj
            result.append(obj)

        for stale_id in unmatched:
            del self.objects[stale_id]
        return result


def draw_tracking(frame: np.ndarray, tracked: list[TrackedObject], line_y: int | None = None) -> np.ndarray:
    output = frame.copy()
    if line_y is not None:
        cv2.line(output, (0, line_y), (output.shape[1], line_y), (0, 255, 255), 2)
    for obj in tracked:
        x1, y1, x2, y2 = map(int, obj.bbox)
        color = COLORS.get(obj.class_name, (0, 220, 220))
        cv2.rectangle(output, (x1, y1), (x2, y2), color, 2)
        cv2.putText(output, f"ID {obj.track_id}", (x1, max(18, y1 - 7)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        if len(obj.trail) > 1:
            cv2.polylines(output, [np.array(obj.trail, dtype=np.int32)], False, color, 2)
    return output
