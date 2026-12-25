#cria a conexão com o ECR usando Boto3.
import boto3

def get_ecr_client(region: str):
    return boto3.client("ecr", region_name=region)
