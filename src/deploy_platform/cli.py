import typer
from botocore.exceptions import ClientError, WaiterError
from deploy_platform.ecs.deploy import deploy_service
from deploy_platform.ecr.repository import describe_repositories
from deploy_platform.ecr.repository import describe_repository
from deploy_platform.ecr.docker import docker_login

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
    if (
        not cluster.strip()
        or not service.strip()
        or not tag.strip()
        or not region.strip()
    ):
        typer.echo("Erro: todos os parâmetros são obrigatórios.", err=True)
        raise typer.Exit(code=1)
    try:
        deploy_service(cluster, service, tag, region)
    except (ClientError, WaiterError, ValueError) as erro:
        typer.echo(f"Erro no deploy: {erro}", err=True)
        raise typer.Exit(code=1)

@app.command("list-repositories")
def repositories(region: str):
    describe_repositories(region)

@app.command("get-repository")
def get_repository (repository_name: str, region: str):
    repository_details = describe_repository(repository_name, region)
    print(repository_details[0]["repositoryName"])
    print(repository_details[0]["repositoryUri"])

@app.command("login-ecr")
def login_ecr(region: str):
    try:
        docker_login(region)
    except RuntimeError as error:
        typer.echo(error)
        raise typer.Exit(code=1)
        



if __name__ == "__main__":
    app()

