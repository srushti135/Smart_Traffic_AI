from dataclasses import dataclass


@dataclass
class DensityResult:
    level: str
    vehicle_count: int
    region_counts: dict[str, int]


def classify_density(vehicle_count: int, low_threshold: int = 8, heavy_threshold: int = 18) -> str:
    if vehicle_count < low_threshold:
        return "Low"
    if vehicle_count < heavy_threshold:
        return "Moderate"
    return "Heavy"


def analyze_regions(frame_width: int, frame_height: int, detections: list[dict], regions: int = 3) -> DensityResult:
    counts = {f"Region {i + 1}": 0 for i in range(regions)}
    region_width = frame_width / regions
    for detection in detections:
        x1, _, x2, _ = detection["bbox"]
        center_x = (x1 + x2) / 2
        region_index = min(regions - 1, int(center_x // region_width))
        counts[f"Region {region_index + 1}"] += 1
    count = len(detections)
    return DensityResult(classify_density(count), count, counts)
