# SkyScanAI – ML-Driven Cloud Threat Detection & Automated Response Framework

Serverless AWS pipeline that ingests GuardDuty/CloudTrail events, applies an ML anomaly detector (Isolation Forest) to score abnormal activity,
and triggers automated containment via EventBridge + Lambda (e.g., disable IAM access keys, quarantine EC2), with Splunk/ELK dashboards.

## Architecture
CloudTrail/GuardDuty → S3 → (Collector Lambda) → EventBridge (`skyscanai.event`) → (Detector Lambda w/ IsolationForest) → EventBridge (`skyscanai.alert`) → (Responder Lambda + SNS/DynamoDB/EC2 actions) → SIEM dashboards.

## Quick Start
1) **Train model locally** (sample data included) and upload model to S3.
2) **Deploy Lambdas** (Collector, Detector, Responder) and EventBridge rules.
3) **Point CloudTrail/GuardDuty logs to S3** (or simulate with `tests/send_test_events.py`).
4) **Verify end-to-end**: anomaly generated → alert → response (SNS/EC2/IAM) + SIEM dashboard.

## Repos/Dirs
- `ml/` – model training (IsolationForest) + feature extractor shared with Lambda
- `lambdas/` – AWS Lambda functions (collector, detector, responder)
- `infra/` – JSON templates and IAM policy examples
- `siem/` – Splunk/ELK queries
- `tests/` – traffic/event generators

## Environment Variables
- `MODEL_S3_BUCKET` – S3 bucket containing `isoforest.joblib`
- `MODEL_S3_KEY` – key path e.g. `models/isoforest.joblib`
- `ALERT_THRESHOLD` – anomaly score threshold (default: 0.70)
- `SNS_TOPIC_ARN` – optional SNS topic for notifications
- `QUARANTINE_SG_ID` – optional security group for EC2 quarantine actions
- `INCIDENT_TABLE` – DynamoDB table name (default `SkyScanAIIncidents`)

## Deploy (outline)
- Create S3 bucket for CloudTrail logs + S3 for model artifacts.
- Create DynamoDB table `SkyScanAIIncidents` (PK: `id` string).
- Create three Lambdas and attach least‑privilege policies from `infra/iam_policies.json`.
- Create EventBridge rules from `infra/eventbridge_rules.json`.
- Set env vars on Detector/Responder Lambdas.
- (Optional) Configure Splunk HEC or ELK ingestion for events emitted by Detector/Responder Lambda.

## License
MIT
