#cria a conexão com o ECS usando Boto3.
import boto3

def get_ecs_client(region: str):
    return boto3.client("ecs", region_name=region)