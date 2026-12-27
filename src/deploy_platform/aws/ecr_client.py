#cria a conexão com o ECR usando Boto3. / base64 token
import boto3
import base64

def get_ecr_client(region: str):
    return boto3.client("ecr", region_name=region)

def get_authorization_token(region: str):
    client = get_ecr_client(region)
    response = client.get_authorization_token()["authorizationData"][0]
    decoded_token = base64.b64decode(response["authorizationToken"]).decode("utf-8")
    usuario, senha = decoded_token.split(":")
    proxy_endpoint = response["proxyEndpoint"]
    return usuario, senha, proxy_endpoint