from modules.accident import IncidentDetector


def test_iou_overlap():
    detector = IncidentDetector()
    iou = detector.intersection_over_union([0, 0, 100, 100], [50, 50, 150, 150])
    assert 0.13 < iou < 0.15


def test_non_overlap_has_zero_iou():
    detector = IncidentDetector()
    assert detector.intersection_over_union([0, 0, 10, 10], [20, 20, 30, 30]) == 0
