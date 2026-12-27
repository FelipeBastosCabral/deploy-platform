from deploy_platform.aws.ecr_client import get_ecr_client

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
