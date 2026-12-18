from deploy_platform.aws.ecs_client import get_ecs_client

def deploy_service(cluster: str, service: str, tag: str, region: str):
    response = get_service(cluster, service, region)

    service_data = response["services"][0]
    task_definition_arn = service_data["taskDefinition"]

    print(f"Cluster: {cluster}")
    print(f"Serviço: {service}")
    print(f"Task Definition atual: {task_definition_arn}")
    print(f"Nova versão da imagem: {tag}")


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

def get_task_definition(cluster: str, service: str, region: str):
    ecs = get_ecs_client(region)

    service_response = get_service(cluster, service, region)

    task_definition_arn = service_response["services"][0]["taskDefinition"]

    response = ecs.describe_task_definition(
        taskDefinition=task_definition_arn
    )

    return response