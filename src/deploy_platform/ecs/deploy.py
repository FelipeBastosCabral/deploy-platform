from deploy_platform.aws.ecs_client import get_ecs_client

from botocore.exceptions import WaiterError

def deploy_service(cluster: str, service: str, repository_uri: str, tag: str, container_name: str, region: str):

    task_definition = get_task_definition(
        cluster, 
        service, 
        region
    )

    task_definition_data = task_definition["taskDefinition"]

    new_image = f"{repository_uri}:{tag}"
    
    update_container_image(
        task_definition_data,
        container_name,
        new_image
    )

    payload = build_task_definition_payload(task_definition_data)

    nova_task_definition = register_task_definition(payload, region)

    nova_task_definition_arn = nova_task_definition["taskDefinition"]["taskDefinitionArn"]

    response = update_service_task_definition(
        cluster,
        service,
        nova_task_definition_arn,
        region
    )

    print(f"Container: {container_name}")
    print(f"Nova imagem: {new_image}")
    print(f"Cluster: {cluster}")
    print(f"Serviço: {service}")
    print(f"Task Definition atual: {task_definition_data['taskDefinitionArn']}")
    print(f"Nova versão da imagem: {tag}")
    
    return response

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

def build_task_definition_payload(task_definition: dict):
    campos_permitidos = [
        "family",
        "taskRoleArn",
        "executionRoleArn",
        "networkMode",
        "containerDefinitions",
        "volumes",
        "placementConstraints",
        "requiresCompatibilities",
        "cpu",
        "memory",
        "tags",
        "pidMode",
        "ipcMode",
        "proxyConfiguration",
        "inferenceAccelerators",
        "ephemeralStorage",
        "runtimePlatform"
    ]

    return {
        campo: task_definition[campo]
        for campo in campos_permitidos
        if campo in task_definition
    }

def update_container_image(
    task_definition: dict,
    container_name: str,
    new_image: str
):

    containers = task_definition["containerDefinitions"]

    for container in containers:
        if container["name"] == container_name:
            container["image"] = new_image
            return task_definition

    raise ValueError(
        f"Container {container_name} não encontrado na Task Definition"
    )

def register_task_definition(task_definition_payload: dict, region: str):
    ecs = get_ecs_client(region)

    response = ecs.register_task_definition(**task_definition_payload)

    return response

def update_service_task_definition(
    cluster: str,
    service: str,
    task_definition_arn: str,
    region: str
):
    ecs = get_ecs_client(region)
    response = ecs.update_service(
        cluster=cluster,
        service=service,
        taskDefinition=task_definition_arn
    )
    waiter = ecs.get_waiter("services_stable")
    
    waiter.wait(
        cluster=cluster, 
        services=[service],
        WaiterConfig={
            "Delay": 15,
            "MaxAttempts": 40
        }
    )

    return response

