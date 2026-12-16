import boto3

def get_ecs_client(region: str):
    return boto3.client("ecs", region_name=region)