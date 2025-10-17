import json, boto3, os

events = boto3.client('events')

def send(n=5):
    for _ in range(n):
        detail = {"raw":{"eventName":"StartInstances","eventSource":"ec2.amazonaws.com","awsRegion":"us-east-1","userIdentity":{"type":"IAMUser"}}}
        events.put_events(Entries=[{"Source":"skyscanai.event","DetailType":"cloudtrail","Detail": json.dumps(detail)}])

if __name__ == "__main__":
    send()
