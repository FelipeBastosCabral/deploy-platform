import pytest
from typer.testing import CliRunner
from deploy_platform.cli import app

runner = CliRunner()

from deploy_platform.ecs.deploy import (
    deploy_service, 
    get_service,
    get_task_definition,
    build_task_definition_payload,
    update_container_image,
    register_task_definition,
    update_service_task_definition,
    WaiterError
)

consultas = []
registros = []
atualizacoes = []
esperas = []
chamadas = []

resposta_falsa = {
    "services": [
        {
            "serviceName": "api", 
            "status": "ACTIVE",
            "taskDefinition": "arn:aws:ecs:sa-east-1:123:task-definition/api:1"
        }
    ],
    "failures": []
}

class WaiterFalso:
    def __init__(self, falhar=False):
        self.falhar = falhar

    def wait(self, cluster, services, WaiterConfig):
        esperas.append({
            "cluster": cluster,
            "services": services,
            "config": WaiterConfig
        })
        if self.falhar:
            raise WaiterError(
                name="services_stable",
                reason="O serviço ECS não estabilizou após atingir o limite de tentativas.",
                last_response={
                    "services": [
                        {
                            "serviceName": "api",
                            "status": "DRAINING"
                        }
                    ]
                }
            )

class ClienteFalso:
    def describe_services(self, cluster, services):
        consultas.append({
            "cluster": cluster, 
            "services": services
        })
        return resposta_falsa
    
    def describe_task_definition(self, taskDefinition):
        return {
            "taskDefinition": {
                "taskDefinitionArn": taskDefinition,
                "family": "api",
                "revision": 1,
                "containerDefinitions": [
                    {
                        "name": "api-container",
                        "image": "api:v1.0"
                    }
                ]
            }
        }
    def register_task_definition(self, **payload):
        registros.append(payload)
        return {
            "taskDefinition": {
                "taskDefinitionArn": "arn:aws:ecs:sa-east-1:123:task-definition/api:2"
            }
        }

    def update_service(self, cluster, service, taskDefinition):
        atualizacoes.append({
            "cluster": cluster,
            "service": service,
            "taskDefinition": taskDefinition
        })

    def get_waiter(self, waiter_name):
        return WaiterFalso()

def cliente_falso(region):
    chamadas.append(region)
    return ClienteFalso()

def test_deploy_service(monkeypatch, capsys):
    monkeypatch.setattr(
        "deploy_platform.ecs.deploy.get_ecs_client",
        cliente_falso
    )

    registros.clear()
    atualizacoes.clear()
    esperas.clear()
    chamadas.clear()

    deploy_service("production", "api", "123.dkr.ecr.sa-east-1.amazonaws.com/api", "v2.0", "api-container", "sa-east-1")

    captured = capsys.readouterr()

    assert "Serviço: api" in captured.out
    assert "Nova versão da imagem: v2.0" in captured.out
    assert "sa-east-1" in chamadas
    assert registros[0]["containerDefinitions"][0]["image"] == ("123.dkr.ecr.sa-east-1.amazonaws.com/api:v2.0")
    assert atualizacoes[0]["cluster"] == "production"
    assert atualizacoes[0]["service"] == "api"
    assert atualizacoes[0]["taskDefinition"] == (
    "arn:aws:ecs:sa-east-1:123:task-definition/api:2"
    )
    assert esperas[0]["cluster"] == "production"
    assert esperas[0]["services"] == ["api"]
    assert esperas[0]["config"]["Delay"] == 15
    assert esperas[0]["config"]["MaxAttempts"] == 40
    assert registros[0]["containerDefinitions"][0]["name"] == "api-container"

def test_get_service(monkeypatch):
    consultas.clear()
    monkeypatch.setattr(
        "deploy_platform.ecs.deploy.get_ecs_client",
        lambda region: ClienteFalso()
    )

    response = get_service("production", "api", "sa-east-1")

    assert response["services"][0]["serviceName"] == "api"
    assert response["services"][0]["status"] == "ACTIVE"
    assert consultas == [
        {"cluster": "production", "services": ["api"]}
    ]

def test_get_service_not_found(monkeypatch):
    class ClienteSemServico:
        def describe_services(self, cluster, services):
            return {
                "services": [],
                "failures": []
            }

    monkeypatch.setattr(
        "deploy_platform.ecs.deploy.get_ecs_client",
        lambda region: ClienteSemServico()
    )

    with pytest.raises(ValueError, match="não encontrado"):
        get_service("production", "api", "sa-east-1")

def test_get_task_definition(monkeypatch):
    class ClienteFalso:
        def describe_services(self, cluster, services):
            return {
                "services": [
                    {
                        "serviceName": "api",
                        "taskDefinition": "arn:aws:ecs:sa-east-1:123:task-definition/api:1"
                    }
                ],
                "failures": []
            }

        def describe_task_definition(self, taskDefinition):
            return {
                "taskDefinition": {
                    "family": "api",
                    "revision": 1,
                    "containerDefinitions": [
                        {
                            "name": "api-container",
                            "image": "api:v1.0"
                        }
                    ]
                }
            }

    monkeypatch.setattr(
        "deploy_platform.ecs.deploy.get_ecs_client",
        lambda region: ClienteFalso()
    )

    response = get_task_definition(
        "production",
        "api",
        "sa-east-1"
    )

    task_definition = response["taskDefinition"]
    assert task_definition["family"] == "api"
    assert task_definition["revision"] == 1

def test_build_task_definition_payload():
    task_definition = {
        "taskDefinitionArn": "arn:aws:ecs:task-definition/api:1",
        "family": "api",
        "revision": 1,
        "status": "ACTIVE",
        "cpu": "256",
        "memory": "512",
        "containerDefinitions": [
            {
                "name": "api-container",
                "image": "api:v1.0"
            }
        ]
    }

    payload = build_task_definition_payload(task_definition)

    assert payload["family"] == "api"
    assert payload["cpu"] == "256"
    assert "taskDefinitionArn" not in payload
    assert "revision" not in payload
    assert "status" not in payload

def test_update_container_image():
    task_definition = {
        "containerDefinitions": [
            {
                "name": "api-container",
                "image": "api:v1.0"
            },
            {
                "name": "datadog-agent",
                "image": "datadog:v1"
            }
        ]
    }

    result = update_container_image(
        task_definition,
        "api-container",
        "123.dkr.ecr.sa-east-1.amazonaws.com/api:v2.0"
    )

    assert result["containerDefinitions"][0]["image"] == "123.dkr.ecr.sa-east-1.amazonaws.com/api:v2.0"
    assert result["containerDefinitions"][1]["image"] == "datadog:v1"

class ClienteRegistroFalso:
    def register_task_definition(self, **payload):
        return {
            "taskDefinition": {
                "family": payload["family"],
                "revision": 5
            }
        }

def test_register_task_definition(monkeypatch):
    monkeypatch.setattr(
        "deploy_platform.ecs.deploy.get_ecs_client",
        lambda region: ClienteRegistroFalso()
    )

    payload = {
        "family": "api",
        "containerDefinitions": [
            {
                "name": "api-container",
                "image": "api:v2.0"
            }
        ]
    }

    response = register_task_definition(payload, "sa-east-1")

    assert response["taskDefinition"]["family"] == "api"
    assert response["taskDefinition"]["revision"] == 5

class ClienteUpdateFalso:
    def __init__(self, falhar=False):
        self.falhar = falhar

    def get_waiter(self, waiter_name):
        return WaiterFalso(self.falhar)

    def update_service(
            self, 
            cluster, 
            service, 
            taskDefinition
    ):
        return {
            "service": service,
            "cluster": cluster,
            "taskDefinition": taskDefinition,
            "status": "ACTIVE"
        }

def test_update_service(monkeypatch):
    monkeypatch.setattr(
        "deploy_platform.ecs.deploy.get_ecs_client",
        lambda region: ClienteUpdateFalso()
    )
    
    response = update_service_task_definition(
        cluster="production",
        service="api",
        task_definition_arn="arn:aws:ecs:task-definition/api:2",
        region="sa-east-1"
    )

    assert response["service"] == "api"
    assert response["cluster"] == "production"
    assert response["taskDefinition"] == "arn:aws:ecs:task-definition/api:2"
    assert response["status"] == "ACTIVE"

def test_update_service_waiter_error(monkeypatch):
    monkeypatch.setattr(
        "deploy_platform.ecs.deploy.get_ecs_client",
        lambda region: ClienteUpdateFalso(falhar=True)
    )

    with pytest.raises(WaiterError):
        update_service_task_definition(
            cluster="production",
            service="api",
            task_definition_arn="arn:aws:ecs:task-definition/api:2",
            region="sa-east-1"
        )

def test_cli_deploy(monkeypatch):
    chamadas.clear()
    def deploy_falso(cluster, service, repository_uri, tag, container_name, region):
        chamadas.append({
            "cluster": cluster,
            "repository_uri": repository_uri,
            "service": service,
            "tag": tag,
            "container_name": container_name,
            "region": region,
        })
    monkeypatch.setattr(
        "deploy_platform.cli.deploy_service",
        deploy_falso
    )
    result = runner.invoke(
        app,
        [
        "deploy", 
        "--cluster", 
        "production",
        "--service",
        "api",
        "--tag",
        "v2.0",
        "--region",
        "us-east-2",
        "--repository-uri",
        "123.dkr.ecr.us-east-2.amazonaws.com/api",
        "--container-name",
        "api-container",
        ]
    )
    assert result.exit_code == 0
    assert chamadas[0]["cluster"] == "production"
    assert chamadas[0]["service"] == "api"
    assert chamadas[0]["tag"] == "v2.0"
    assert chamadas[0]["region"] == "us-east-2"
    assert chamadas[0]["repository_uri"] == "123.dkr.ecr.us-east-2.amazonaws.com/api"
    assert chamadas[0]["container_name"] == "api-container"

def test_cli_deploy_error(monkeypatch):
    chamadas.clear()
    def deploy_com_erro(*args, **kwargs):
        raise WaiterError(
        name="services_stable",
        reason="O serviço ECS não estabilizou.",
        last_response={}
        )
    monkeypatch.setattr(
        "deploy_platform.cli.deploy_service",
        deploy_com_erro
    )
    result = runner.invoke(
        app,
        [
        "deploy", 
        "--cluster", 
        "production",
        "--service",
        "api",
        "--repository-uri",
        "123.dkr.ecr.us-east-2.amazonaws.com/api",
        "--container-name",
        "api-container",
        "--tag",
        "v2.0",
        "--region",
        "us-east-2"
        ]
    )
    assert result.exit_code == 1
    assert "Erro no deploy" in result.output