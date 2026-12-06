from dataclasses import dataclass

import numpy as np
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error


@dataclass
class PredictionResult:
    actual: list[float]
    predicted: list[float]
    future: list[float]
    mae: float
    rmse: float


class CongestionForecaster:
    def __init__(self, lag_steps: int = 3):
        self.lag_steps = lag_steps
        self.model = Ridge(alpha=1.0)

    def fit_predict(self, values: list[float], future_steps: int = 12) -> PredictionResult:
        series = np.asarray(values, dtype=float)
        if len(series) <= self.lag_steps:
            fallback = list(series)
            return PredictionResult(
                actual=fallback,
                predicted=fallback,
                future=[float(np.mean(series)) if len(series) else 0.0] * future_steps,
                mae=0.0,
                rmse=0.0,
            )

        x, y = [], []
        for i in range(self.lag_steps, len(series)):
            x.append(series[i - self.lag_steps:i])
            y.append(series[i])
        x = np.asarray(x)
        y = np.asarray(y)
        split = max(1, int(len(y) * 0.8))
        self.model.fit(x[:split], y[:split])
        predicted = self.model.predict(x[split:]).tolist() if split < len(y) else y.tolist()
        actual = y[split:].tolist() if split < len(y) else y.tolist()
        mae = mean_absolute_error(actual, predicted)
        rmse = float(mean_squared_error(actual, predicted) ** 0.5)

        history = series[-self.lag_steps:].tolist()
        future = []
        for _ in range(future_steps):
            next_value = max(0.0, float(self.model.predict(np.asarray([history[-self.lag_steps:]]))[0]))
            future.append(next_value)
            history.append(next_value)
        return PredictionResult(actual, predicted, future, float(mae), rmse)
