from deploy_platform.aws.ecr_client import get_ecr_client
from botocore.exceptions import ClientError

def describe_repositories (region: str):
    client = get_ecr_client(region)

    response = client.describe_repositories()

    repositories = response["repositories"]
    
    for repository in repositories:
        print(repository["repositoryName"])

    
def describe_repository (repository_name: str, region: str):
    client = get_ecr_client(region)

    response = client.describe_repositories(
            repositoryNames=[repository_name]
    )

    return response["repositories"]

def create_repository_if_not_exists (repository_name: str, region: str):
    try:
        response = describe_repository(repository_name, region)
        repository_uri = response[0]["repositoryUri"]
        return repository_uri
    
    except ClientError as error:
        if error.response["Error"]["Code"] == "RepositoryNotFoundException":
            client = get_ecr_client(region)
            response = client.create_repository(
                repositoryName = repository_name
        )
            repository_uri = response ["repository"]["repositoryUri"]
            return repository_uri
        else:
                raise
                
   