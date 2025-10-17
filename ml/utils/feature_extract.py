import json
from datetime import datetime

def _get(d, *keys):
    cur = d
    for k in keys:
        if cur is None: return None
        cur = cur.get(k)
    return cur

def extract_features(event: dict) -> dict:
    event_name = event.get("eventName","")
    event_source = event.get("eventSource","")
    region = event.get("awsRegion","")
    user_type = _get(event,"userIdentity","type") or ""
    is_error = 1 if event.get("errorCode") else 0
    is_console = 1 if event.get("eventType")=="AwsConsoleSignIn" else 0
    req = event.get("requestParameters")
    res = event.get("responseElements")
    request_bytes = len(json.dumps(req)) if req else 0
    response_bytes = len(json.dumps(res)) if res else 0
    ts = event.get("eventTime")
    hour = 0
    try:
        hour = datetime.fromisoformat(ts.replace("Z","+00:00")).hour
    except Exception:
        pass
    return {
        "eventName": event_name,
        "eventSource": event_source,
        "awsRegion": region,
        "userIdentity_type": user_type,
        "isError": is_error,
        "isConsoleLogin": is_console,
        "requestBytes": request_bytes,
        "responseBytes": response_bytes,
        "hour": hour
    }
