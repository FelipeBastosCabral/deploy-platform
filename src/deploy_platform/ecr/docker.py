import subprocess
from deploy_platform.aws.ecr_client import get_authorization_token

def docker_login(region: str):
    usuario, senha, proxy_endpoint = get_authorization_token(region)
    proxy_endpoint = proxy_endpoint.removeprefix("https://")
    command = ["docker", "login", "-u", usuario,"--password-stdin",proxy_endpoint]
    completed_process = subprocess.run(command, input=senha, capture_output=True, text=True)
    if completed_process.returncode == 0:
        print("Docker login successful")
    else:
        raise RuntimeError(f"Docker login failed {completed_process.stderr}")

def docker_build(name: str, tag: str, path: str):
    command = ["docker", "build", "-t", f"{name}:{tag}", path]
    completed_process = subprocess.run(command, capture_output=True, text=True)

    if completed_process.returncode ==0:
        print(f"Sucesso, foi construída a imagem {name}:{tag}")
    else:
        raise RuntimeError(f"Docker build failed: {completed_process.stderr}")

def docker_push(repository_uri: str, tag: str):
    command = ["docker", "push", f"{repository_uri}:{tag}"]
    completed_process = subprocess.run(command, capture_output=True, text=True)

    if completed_process.returncode ==0:
        print(f"Sucesso, foi enviado a imagem {repository_uri}:{tag}")
    else:
        raise RuntimeError(f"Docker push failed: {completed_process.stderr}")