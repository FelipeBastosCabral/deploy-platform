from deploy_platform.aws.ecs_client import get_ecs_client

def deploy_service(service: str, tag: str):
    ecs = get_ecs_client()

    print(f"Iniciando deploy do serviço {service}")
    print(f"Versão da imagem: {tag}")
