# Deploy Platform

**Automated AWS ECS Deployment CLI built with Python.**

Deploy Platform is a Python command-line tool designed to automate application deployments on Amazon Elastic Container Service (ECS).

The tool integrates Docker, Amazon Elastic Container Registry (ECR), and Amazon ECS to simplify the application deployment workflow.

It allows developers to authenticate with ECR, build Docker images, publish images to repositories, and update ECS services with new image versions.

The main goal is to make deployments more consistent, predictable, and easier to operate.

## Features

### Amazon ECR
- List existing ECR repositories.
- Retrieve repository information.
- Automatically create an ECR repository if it does not exist.
- Authenticate Docker with Amazon ECR.

### Docker
- Build Docker images.
- Push Docker images to Amazon ECR.
- Automate the image publishing workflow.

### Amazon ECS
- Retrieve existing ECS services.
- Retrieve current ECS Task Definitions.
- Identify and update a specific container image.
- Register a new Task Definition revision.
- Update an ECS service with the new Task Definition.
- Wait for the ECS service to reach a stable state.
- Handle AWS API and deployment stabilization errors.

### Quality and CI
- Automated tests using Pytest.
- GitHub Actions CI pipeline.
- Docker image build validation.
- Container vulnerability scanning using Trivy.

## Architecture and workflow

The application supports two main workflows.

### 1. Build and publish Docker images

1. The developer provides the image name, tag, Docker context path, and AWS region.
2. The application authenticates Docker with Amazon ECR.
3. The application checks whether the repository exists.
4. If the repository does not exist, it is created.
5. Docker builds the image using the ECR repository URI.
6. The image is pushed to Amazon ECR.

### 2. Deploy an application to ECS

1. The developer provides the ECS cluster, service, ECR repository URI, container name, image tag, and AWS region.
2. The application connects to AWS using Boto3.
3. The current ECS service and Task Definition are retrieved.
4. The specified container image is updated.
5. A new Task Definition revision is registered.
6. The ECS service is updated to use the new revision.
7. The application waits for the service to stabilize.

## Technologies

| Technology | Purpose |
|---|---|
| Python 3.11+ | Main programming language |
| Typer | Command-line interface |
| Boto3 | AWS SDK for Python |
| Amazon ECS | Container orchestration |
| Amazon ECR | Container image registry |
| Docker | Container build and image publishing |
| Pytest | Automated testing |
| GitHub Actions | Continuous integration |
| Trivy | Container vulnerability scanning |

## Project structure

```text
deploy-platform/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── src/
│   └── deploy_platform/
│       ├── __init__.py
│       ├── cli.py
│       │
│       ├── aws/
│       │   ├── __init__.py
│       │   ├── ecs_client.py
│       │   └── ecr_client.py
│       │
│       ├── ecs/
│       │   ├── __init__.py
│       │   └── deploy.py
│       │
│       └── ecr/
│           ├── __init__.py
│           ├── docker.py
│           └── repository.py
│
├── tests/
│   └── test_deploy.py
│
├── Dockerfile
├── pyproject.toml
└── README.md
```

## Requirements

Before using Deploy Platform, make sure you have:

- Python 3.11 or newer.
- Docker installed and running.
- An AWS account.
- AWS credentials configured through a supported Boto3 credential provider.
- Appropriate AWS IAM permissions.
- An existing ECS cluster and service for ECS deployments.
- An existing ECS Task Definition.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/FelipeBastosCabral/deploy-platform.git

cd deploy-platform
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

Activate it:

**macOS / Linux**

```bash
source .venv/bin/activate
```

**Windows**

```powershell
.venv\Scripts\activate
```

### 3. Install the project

```bash
python -m pip install --upgrade pip

pip install -e ".[dev]"
```

The editable installation allows changes to the source code to be reflected without reinstalling the package.

## AWS Configuration

Deploy Platform uses Boto3 to communicate with AWS.

Boto3 supports standard AWS credential providers, including environment variables, shared AWS profiles, and IAM roles.

### Option 1: AWS CLI profile

Configure your AWS credentials:

```bash
aws configure
```

To use a specific profile:

```bash
export AWS_PROFILE=your-profile
```

### Option 2: Environment variables

```bash
export AWS_ACCESS_KEY_ID=your-access-key

export AWS_SECRET_ACCESS_KEY=your-secret-key

export AWS_DEFAULT_REGION=us-east-2
```

If you use temporary credentials, configure `AWS_SESSION_TOKEN` as well.

**Security:** Never commit AWS credentials, access keys, secret keys, or session tokens to the repository.

## IAM Permissions

The AWS identity executing Deploy Platform needs permissions for the operations being performed.

### Amazon ECR

| IAM Action | Purpose |
|---|---|
| `ecr:GetAuthorizationToken` | Authenticate Docker with ECR |
| `ecr:DescribeRepositories` | List and retrieve repositories |
| `ecr:CreateRepository` | Create repositories when they do not exist |
| `ecr:BatchCheckLayerAvailability` | Check image layers |
| `ecr:InitiateLayerUpload` | Start image layer uploads |
| `ecr:UploadLayerPart` | Upload image layer parts |
| `ecr:CompleteLayerUpload` | Complete image layer uploads |
| `ecr:PutImage` | Publish the image manifest |

### Amazon ECS

| IAM Action | Purpose |
|---|---|
| `ecs:DescribeServices` | Retrieve ECS service information |
| `ecs:DescribeTaskDefinition` | Retrieve the current Task Definition |
| `ecs:RegisterTaskDefinition` | Register a new Task Definition revision |
| `ecs:UpdateService` | Update an ECS service |
| `iam:PassRole` | Pass the Task Role and Execution Role when registering the Task Definition, when applicable |

Use the principle of least privilege. Restrict access to the resources and IAM roles required by your environment.

The ECS Task Execution Role must also have the appropriate permissions to pull private ECR images.

## Usage

After installation and AWS configuration, use the `deploy-platform` CLI.

### Check the application

```bash
deploy-platform hello
```

### Check the version

```bash
deploy-platform version
```

### Amazon ECR commands

**List repositories**

```bash
deploy-platform list-repositories us-east-2
```

**Retrieve repository information**

```bash
deploy-platform get-repository my-app us-east-2
```

**Authenticate Docker with ECR**

```bash
deploy-platform login-ecr us-east-2
```

### Build and publish Docker images

```bash
deploy-platform build-image \
  --name my-app \
  --tag v1.0 \
  --path . \
  --region us-east-2
```

The command automatically:

1. Authenticates Docker with ECR.
2. Checks whether the repository exists.
3. Creates the repository if necessary.
4. Builds the Docker image.
5. Pushes the image to ECR.

The `--path` parameter specifies the Docker build context.

### Deploy an application to ECS

```bash
deploy-platform deploy \
  --cluster production \
  --service api \
  --repository-uri 123456789012.dkr.ecr.us-east-2.amazonaws.com/my-app \
  --container-name api-container \
  --tag v1.0 \
  --region us-east-2
```

### Deployment parameters

| Parameter | Description | Example |
|---|---|---|
| `--cluster` | ECS cluster name | `production` |
| `--service` | ECS service name | `api` |
| `--repository-uri` | ECR repository URI | `123456789012.dkr.ecr.us-east-2.amazonaws.com/my-app` |
| `--container-name` | Container name in the Task Definition | `api-container` |
| `--tag` | Docker image tag | `v1.0` |
| `--region` | AWS region used for ECS operations | `us-east-2` |

The specified container name must exist in the current ECS Task Definition.

The requested image must already be available in the registry and accessible to ECS before deployment.

## Testing

The project uses Pytest for automated testing.

Run the test suite:

```bash
pytest -v
```

The current automated tests cover ECS deployment logic and CLI deployment behavior.

They validate scenarios including:

- ECS service retrieval.
- Task Definition retrieval.
- Service not found handling.
- Task Definition payload construction.
- Container image updates.
- Task Definition registration.
- ECS service updates.
- Deployment stabilization using a waiter.
- Waiter error handling.
- CLI execution and parameter handling.

Unit tests use controlled test objects to validate application behavior without creating AWS resources.

## Continuous Integration

The project uses GitHub Actions to automatically validate changes pushed to the `main` branch and pull requests targeting `main`.

The CI pipeline performs the following steps:

1. Checks out the repository.
2. Sets up Python.
3. Installs project dependencies.
4. Executes automated tests using Pytest.
5. Builds the Docker image.
6. Scans the Docker image using Trivy.

The pipeline validates the application build and performs container vulnerability scanning without publishing images to ECR or deploying to AWS.

## Docker

The project includes a Dockerfile to package the CLI application.

Build the application image:

```bash
docker build -t deploy-platform .
```

Run the CLI inside the container:

```bash
docker run --rm deploy-platform hello
```

AWS credentials and configuration must be provided to the container when executing AWS operations.

## Current limitations

The current implementation focuses on automating Docker image publishing and updating existing ECS services.

The following capabilities are outside the current scope:

- Creating ECS clusters and services.
- Terraform infrastructure provisioning.
- Automated rollback.
- Monitoring and observability dashboards.
- Kubernetes deployment automation.
- Automated AWS resource provisioning beyond ECR repository creation.

## Contributing

Contributions, suggestions, and improvements are welcome.

If you find a bug or have an idea for improvement, feel free to open an issue or submit a pull request.

## Author

**Felipe Bastos Cabral**

Platform Engineering | DevOps | SRE

GitHub: https://github.com/FelipeBastosCabral

---

*Deploy Platform — Simplifying AWS ECS deployments through Python automation.*
