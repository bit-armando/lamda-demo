import json
import os
import boto3
import logging

def get_secrets():
    secret_name = os.environ.get("SECRET_NAME")
    region_name = os.environ.get("AWS_REGION")

    session = boto3.session.Session()
    client = session.client(
        service_name='secretsmanager',
        region_name=region_name
    )

    try:
        get_secret_value_response = client.get_secret_value(
            SecretId=secret_name
        )
    except Exception as e:
        logging.error(e)
        raise e

    secret_string = get_secret_value_response['SecretString']
    return json.loads(secret_string)


def handler(event, context):
    http_method = event.get("httpMethod")
    path = event.get("path")

    if http_method == "GET" and "/secrets" in path:
        return secrets(event)
    else:
        return {
            "statusCode": 404,
            "body": json.dumps({"message": "Not Found"})
        }


def secrets(event):
    try:
        return {
            "statusCode": 200,
            "message": "Success",
            "body": json.dumps(get_secrets())
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"message": str(e)})
        }