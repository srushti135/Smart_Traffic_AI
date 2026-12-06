# Internship Final-Year Project Report

## 1. Title

AI-Powered Smart Traffic Intelligence and Accident Detection System Using Deep Learning,
Computer Vision, Machine Learning and NLP

## 2. Abstract

The project provides a modular traffic-monitoring application for image and video analysis.
It applies pretrained YOLO inference, tracking, region density analysis, potential incident
screening, lag-based congestion forecasting, database-grounded NLP, and report generation.

## 3. Problem Statement

Manual traffic monitoring is slow and difficult to scale. The project converts camera media
into measurable records, alerts, charts, and text-based insights while preserving human
verification for safety-sensitive incident decisions.

## 4. Modules

Upload, vehicle detection, tracking, density, incident monitoring, forecasting, NLP,
analytics, database history, and reporting.

## 5. Methodology

1. Validate and decode uploaded media.
2. Infer vehicle bounding boxes with pretrained YOLO.
3. Track vehicles and maintain bounded movement trails.
4. Classify density from vehicle counts and region occupancy.
5. Screen trajectory overlap or abrupt interactions as potential incidents.
6. Fit a Ridge lag model to stored peak counts.
7. Answer assistant questions directly from SQL records.

## 6. Ethical and Safety Evaluation

The system is decision-support software. It is not a substitute for emergency dispatch,
police investigation, or trained accident classification. Frames and incidents require human
review. No demographic or personally identifiable identity features are used.

## 7. Evaluation Plan

- Detection: precision, recall, mAP50, mAP50-95 on labeled public test data
- Tracking: HOTA/MOTA/IDF1 where ground-truth tracks are available
- Classification: accuracy, precision, recall, F1 and confusion matrix
- Forecast: MAE and RMSE on held-out records
- System: upload validation, processing status, API health, and export tests

## 8. Results Statement

This repository implements pretrained YOLO inference and the complete application pipeline.
It does not claim fine-tuning or report any training accuracy because no project-owned labeled
dataset or held-out benchmark run is included.
