from modules.density import classify_density, analyze_regions


def test_density_classification():
    assert classify_density(3) == "Low"
    assert classify_density(10) == "Moderate"
    assert classify_density(20) == "Heavy"


def test_region_counts():
    detections = [
        {"bbox": [50, 10, 100, 60]},
        {"bbox": [450, 10, 500, 60]},
    ]
    result = analyze_regions(600, 400, detections, regions=3)
    assert result.region_counts == {"Region 1": 1, "Region 2": 0, "Region 3": 1}
