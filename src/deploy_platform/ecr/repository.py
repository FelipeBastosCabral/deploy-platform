from deploy_platform.aws.ecr_client import get_ecr_client

def describe_repositories (region: str):
    client = get_ecr_client(region)

    response = client.describe_repositories()

    repositories = response["repositories"]
    
    for repository in repositories:
        repository["repositoryName"]
        print(repository["repositoryName"])