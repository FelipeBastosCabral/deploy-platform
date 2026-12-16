import typer
from deploy_platform.ecs.deploy import deploy_service

app = typer.Typer(
    help="Ferramenta para automatizar deploys no AWS ECS."
)


@app.command()
def hello():
    """Exibe uma mensagem de boas-vindas."""
    print("Deploy Platform iniciado!")

@app.command()
def version():
    print("Deploy Platform - versão 0.1.0")

@app.command()
def deploy(
    cluster: str = typer.Option(..., help="Nome do cluster ECS"),
    service: str = typer.Option(..., help="Nome do serviço ECS"),
    tag: str = typer.Option(..., help="Tag da imagem Docker"),
    region: str = typer.Option(..., help="Região da AWS")
):
    deploy_service(cluster, service, tag, region)


if __name__ == "__main__":
    app()
