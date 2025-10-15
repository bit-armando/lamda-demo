import json
import os
import boto3
import logging

cognito_client = boto3.client("cognito-idp")
USER_POOL_ID = os.environ.get("USER_POOL_ID")
logging.getLogger().setLevel(logging.INFO)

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

    if http_method == "POST" and path == "/users":
        return create_user(event)
    elif http_method == "GET" and "/users/" in path:
        return get_user(event)
    elif http_method == "PUT" and "/users/" in path:
        return update_user(event)
    elif http_method == "DELETE" and "/users/" in path:
        return delete_user(event)
    else:
        return {
            "statusCode": 404,
            "body": json.dumps({"message": "Not Found"})
        }

def create_user(event):
    try:
        body = json.loads(event.get("body", "{}"))
        username = body.get("username")
        password = body.get("password")
        email = body.get("email")

        logging.info("username: %s", username)

        if not all([username, password, email]):
            return {
                "statusCode": 400,
                "body": json.dumps({"message": "Username, password, and email are required"})
            }

        response = cognito_client.admin_create_user(
            UserPoolId=USER_POOL_ID,
            Username=username,
            TemporaryPassword=password,
            UserAttributes=[
                {"Name": "email", "Value": email},
                {"Name": "email_verified", "Value": "true"}
            ],
            MessageAction="SUPPRESS"  # Do not send welcome email
        )

        # Set permanent password
        cognito_client.admin_set_user_password(
            UserPoolId=USER_POOL_ID,
            Username=username,
            Password=password,
            Permanent=True
        )

        return {
            "statusCode": 201,
            "body": json.dumps({"message": f"User {username} created successfully"})
        }
    except Exception as e:
        return {"statusCode": 500, "body": json.dumps({"message": str(e)})}

def get_user(event):
    try:
        username = event["pathParameters"]["username"]
        response = cognito_client.admin_get_user(
            UserPoolId=USER_POOL_ID,
            Username=username
        )

        user_attributes = {attr['Name']: attr['Value'] for attr in response['UserAttributes']}
        # user_attributes['Username'] = response['Username']
        # user_attributes['UserCreateDate'] = response['UserCreateDate'].isoformat()
        # user_attributes['UserLastModifiedDate'] = response['UserLastModifiedDate'].isoformat()
        # user_attributes['Enabled'] = response['Enabled']
        # user_attributes['UserStatus'] = response['UserStatus']
        # user_attributes['token'] = response.get( 'UserAttributes' ,[] )

        return {
            "statusCode": 200,
            "body": json.dumps(user_attributes)
        }
    except cognito_client.exceptions.UserNotFoundException as e:
        return {"statusCode": 404, "body": json.dumps({"message": "User not found"})}
    except Exception as e:
        return {"statusCode": 500, "body": json.dumps({"message": str(e)})}

def update_user(event):
    try:
        username = event["pathParameters"]["username"]
        body = json.loads(event.get("body", "{}"))
        
        attributes_to_update = []
        for key, value in body.items():
            attributes_to_update.append({"Name": key, "Value": str(value)})

        if not attributes_to_update:
            return {"statusCode": 400, "body": json.dumps({"message": "No attributes to update provided"})}

        cognito_client.admin_update_user_attributes(
            UserPoolId=USER_POOL_ID,
            Username=username,
            UserAttributes=attributes_to_update
        )
        return {
            "statusCode": 200,
            "body": json.dumps({"message": f"User {username} updated successfully"})
        }
    except cognito_client.exceptions.UserNotFoundException as e:
        return {"statusCode": 404, "body": json.dumps({"message": "User not found"})}
    except Exception as e:
        return {"statusCode": 500, "body": json.dumps({"message": str(e)})}

def delete_user(event):
    try:
        username = event["pathParameters"]["username"]
        cognito_client.admin_delete_user(
            UserPoolId=USER_POOL_ID,
            Username=username
        )
        return {
            "statusCode": 200,
            "body": json.dumps({"message": f"User {username} deleted successfully"})
        }
    except cognito_client.exceptions.UserNotFoundException as e:
        return {"statusCode": 404, "body": json.dumps({"message": "User not found"})}
    except Exception as e:
        return {"statusCode": 500, "body": json.dumps({"message": str(e)})}
