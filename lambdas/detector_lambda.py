import os, json, boto3, tempfile, joblib, pandas as pd
from ml_utils import extract_features, encode_df

ddb = boto3.resource('dynamodb').Table(os.getenv('INCIDENT_TABLE','SkyScanAIIncidents'))
events_client = boto3.client("events")
s3 = boto3.client("s3")

MODEL_BUCKET = os.getenv("MODEL_S3_BUCKET")
MODEL_KEY = os.getenv("MODEL_S3_KEY")
ALERT_THRESHOLD = float(os.getenv("ALERT_THRESHOLD","0.70"))

_model_cache = None

def load_model():
    global _model_cache
    if _model_cache: return _model_cache
    with tempfile.TemporaryFile() as tmp:
        s3.download_fileobj(MODEL_BUCKET, MODEL_KEY, tmp)
        tmp.seek(0)
        obj = joblib.load(tmp)
    _model_cache = obj
    return _model_cache

def handler(event, context):
    mdl = load_model()
    model = mdl["model"]
    columns = mdl["columns"]

    entries = event.get("Records") or [event]
    for rec in entries:
        detail = rec.get("detail") or {}
        raw = detail.get("raw") or {}
        feats = extract_features(raw)
        df = pd.DataFrame([feats])
        X = encode_df(df, columns)
        s = model.decision_function(X)[0]
        anomaly = float(max(0.0, min(1.0, 0.5 - s))) * 2.0
        is_alert = anomaly >= ALERT_THRESHOLD

        item = {
            "id": raw.get("eventID") or str(hash(json.dumps(feats))),
            "type": "cloudtrail",
            "eventName": feats.get("eventName",""),
            "awsRegion": feats.get("awsRegion",""),
            "anomaly": round(anomaly,3)
        }
        ddb.put_item(Item=item)

        if is_alert:
            events_client.put_events(Entries=[{
                "Source":"skyscanai.alert",
                "DetailType":"anomaly",
                "Detail": json.dumps({**item, "raw": raw})
            }])
    return {"status":"ok"}
