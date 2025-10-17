import json, gzip, random, time, uuid, os

regions = ["us-east-1","us-west-2","eu-west-1"]
names = ["DescribeInstances","StartInstances","StopInstances","CreateUser","AttachUserPolicy","GetObject","PutObject"]
user_types = ["AssumedRole","IAMUser","Root"]

events = []
for i in range(2000):
    e = {
        "eventID": str(uuid.uuid4()),
        "eventTime": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time()-random.randint(0,86400))),
        "eventName": random.choice(names),
        "eventSource": random.choice(["ec2.amazonaws.com","s3.amazonaws.com","iam.amazonaws.com"]),
        "awsRegion": random.choice(regions),
        "userIdentity": {"type": random.choice(user_types)},
        "requestParameters": {"size": random.randint(0,2048)},
        "responseElements": {"ok": True}
    }
    if random.random() < 0.02:
        e["errorCode"] = "AccessDenied"
    events.append(e)

out = os.getenv("OUT","../data/cloudtrail_samples.jsonl.gz")
with gzip.open(out, "wt", encoding="utf-8") as f:
    for e in events:
        f.write(json.dumps(e)+"\n")
print("Wrote", out)
