import pytest
from deploy_platform.ecs.deploy import deploy_service, get_service


consultas = []

resposta_falsa = {
    "services": [
        {"serviceName": "api", "status": "ACTIVE"}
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
    return "Cliente de teste"


def test_deploy_service(monkeypatch, capsys):
    monkeypatch.setattr(
        "deploy_platform.ecs.deploy.get_ecs_client",
        cliente_falso
    )

    deploy_service("production", "api", "v1.0", "sa-east-1")

    captured = capsys.readouterr()

    assert "Iniciando deploy do serviço api" in captured.out
    assert "Versão da imagem: v1.0" in captured.out
    assert "sa-east-1" in chamadas


def test_get_service(monkeypatch):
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