import json, os, boto3, gzip

events_client = boto3.client("events")

def handler(event, context):
    s3 = boto3.client("s3")
    for rec in event.get("Records", []):
        bucket = rec["s3"]["bucket"]["name"]
        key = rec["s3"]["object"]["key"]
        obj = s3.get_object(Bucket=bucket, Key=key)
        body = obj["Body"].read()
        if key.endswith(".gz"):
            body = gzip.decompress(body)
        records = []
        try:
            payload = json.loads(body)
            records = payload.get("Records") or []
        except Exception:
            for line in body.decode("utf-8").splitlines():
                line=line.strip()
                if not line: continue
                try: records.append(json.loads(line))
                except: pass
        for r in records:
            events_client.put_events(Entries=[{
                "Source":"skyscanai.event",
                "DetailType":"cloudtrail",
                "Detail": json.dumps({"raw": r})
            }])
    return {"status":"ok","count":len(event.get("Records",[]))}
