from deploy_platform.ecs.deploy import deploy_service

chamadas = []

def cliente_falso():
    chamadas.append("cliente chamado")
    return "Cliente de teste"

def test_deploy_service(monkeypatch, capsys):
    monkeypatch.setattr(
        "deploy_platform.ecs.deploy.get_ecs_client",
        cliente_falso
    )

    deploy_service("api", "v1.0")

    
    captured = capsys.readouterr()
    
    assert "Iniciando deploy do serviço api" in captured.out
    assert "Versão da imagem: v1.0" in captured.out
    assert "cliente chamado" in chamadas