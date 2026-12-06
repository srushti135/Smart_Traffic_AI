from modules.prediction import CongestionForecaster


def test_forecaster_returns_requested_horizon():
    result = CongestionForecaster().fit_predict([4, 5, 7, 8, 10, 12, 11, 14], future_steps=5)
    assert len(result.future) == 5
    assert all(value >= 0 for value in result.future)
