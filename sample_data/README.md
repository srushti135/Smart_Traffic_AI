# Sample Data

This folder contains small synthetic assets for demonstration only.

## Included

- `traffic_sample.jpg`: synthetic road scene
- `traffic_sample.mp4`: synthetic 120-frame traffic scene
- `traffic_history.csv`: 48 historical vehicle-count observations

The image and video are not real surveillance footage and must not be used to claim
accident detection accuracy or public-road validation performance.

## Regenerate

```bash
python generate_samples.py
```

## Real Dataset Preparation

For real detection/tracking evaluation, obtain an approved dataset and arrange annotations
as YOLO format:

```text
dataset/
  images/train/
  images/val/
  labels/train/
  labels/val/
  data.yaml
```

Example `data.yaml`:

```yaml
train: images/train
val: images/val
names:
  0: car
  1: motorcycle
  2: bus
  3: truck
```

Recommended sources:

- UA-DETRAC: https://detrac-db.rit.albany.edu/
- NVIDIA AI City Challenge: https://www.aicitychallenge.org/
- Roboflow traffic datasets: https://universe.roboflow.com/search?q=traffic

Review every source's license and attribution requirements before use.
