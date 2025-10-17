import os, json, boto3, time

sns = boto3.client('sns')
ddb = boto3.resource('dynamodb').Table(os.getenv('INCIDENT_TABLE','SkyScanAIIncidents'))
ec2 = boto3.client('ec2')
iam = boto3.client('iam')

TOPIC = os.getenv('SNS_TOPIC_ARN')
QUARANTINE_SG_ID = os.getenv('QUARANTINE_SG_ID')

def handler(event, context):
    detail = event.get('detail') or {}
    item = {
        'id': detail.get('id', str(int(time.time()*1000))),
        'type': 'alert',
        'anomaly': detail.get('anomaly', 1.0),
        'eventName': detail.get('eventName',''),
        'awsRegion': detail.get('awsRegion',''),
        'ts': int(time.time())
    }
    ddb.put_item(Item=item)

    if TOPIC:
        sns.publish(TopicArn=TOPIC, Subject='SkyScanAI Alert', Message=json.dumps(detail))

    # (Optional) Add QUARANTINE_SG_ID to EC2 instances or disable IAM keys here.

    return {'status':'ok','alert':item}
