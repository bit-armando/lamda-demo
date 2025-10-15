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