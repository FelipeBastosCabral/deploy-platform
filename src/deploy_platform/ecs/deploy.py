from deploy_platform.aws.ecs_client import get_ecs_client

def deploy_service(cluster: str, service: str, tag: str, region: str):
    ecs = get_ecs_client(region)

    print(f"Cluster: {cluster}")
    print(f"Iniciando deploy do serviço {service}")
    print(f"Versão da imagem: {tag}")


def get_service(cluster: str, service: str, region: str):
    ecs = get_ecs_client(region)

    response = ecs.describe_services(
        cluster=cluster,
        services=[service]
    )

    if not response["services"]:
        raise ValueError(
            f"Serviço {service} não encontrado no cluster {cluster}"
            )

    return response