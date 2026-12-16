import boto3

def get_ecs_client():
    return boto3.client("ecs")