import pytest
from deploy_platform.ecs.deploy import (
    deploy_service, 
    get_service,
    get_task_definition
)

consultas = []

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

class ClienteFalso:
    def describe_services(self, cluster, services):
        consultas.append({
            "cluster": cluster, 
            "services": services
        })
        return resposta_falsa

chamadas = []

def cliente_falso(region):
    chamadas.append(region)
    return ClienteFalso()

def test_deploy_service(monkeypatch, capsys):
    monkeypatch.setattr(
        "deploy_platform.ecs.deploy.get_ecs_client",
        cliente_falso
    )

    deploy_service("production", "api", "v1.0", "sa-east-1")

    captured = capsys.readouterr()

    assert "Serviço: api" in captured.out
    assert "Nova versão da imagem: v1.0" in captured.out
    assert "sa-east-1" in chamadas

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
    assert task_definition["containerDefinitions"][0]["name"] == "api-container"
    assert task_definition["containerDefinitions"][0]["image"] == "api:v1.0"