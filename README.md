# Deploy Platform

**Automated AWS ECS Deployment CLI built with Python.**

Deploy Platform is a Python command-line tool designed to automate application deployments on Amazon Elastic Container Service (ECS).

The project simplifies the deployment process by retrieving the current ECS service configuration, updating the container image version, registering a new Task Definition revision, and updating the ECS service.

The main goal is to make deployments more consistent, predictable, and easier to operate.

## Features

- Retrieve existing ECS services.
- Retrieve current ECS Task Definitions.
- Identify the current container image.
- Update the container image tag.
- Register a new ECS Task Definition revision.
- Update an ECS service with the new Task Definition.
- Wait for the ECS service to reach a stable state.
- Handle AWS API and deployment stabilization errors.
- Automated tests using Pytest and mocks.

## Architecture and workflow

The deployment process follows these steps:

1. The developer provides the ECS cluster, service, image tag, and AWS region.
2. The application connects to AWS using Boto3.
3. The current ECS service and Task Definition are retrieved.
4. The container image tag is updated.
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
| Pytest | Automated testing |
| Docker | Containerization |

## Project structure

```text
deploy-platform/
│
├── src/
│   └── deploy_platform/
│       ├── __init__.py
│       ├── cli.py
│       │
│       ├── aws/
│       │   ├── __init__.py
│       │   └── ecs_client.py
│       │
│       └── ecs/
│           ├── __init__.py
│           └── deploy.py
│
├── tests/
│   └── test_deploy.py
│
├── pyproject.toml
└── README.md
```

## Requirements

Before using Deploy Platform, make sure you have:

- Python 3.11 or newer.
- An AWS account.
- AWS CLI configured or another supported AWS credential provider.
- An existing Amazon ECS cluster.
- An existing ECS service.
- An existing ECS Task Definition.
- A container image published in Amazon ECR or another registry accessible to ECS.
- Appropriate AWS IAM permissions.

**Important:** Deploy Platform automates the deployment process. It does not create AWS infrastructure, build Docker images, or push images to ECR.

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

pip install .
```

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

The AWS identity executing Deploy Platform needs permission to perform the ECS operations required by the deployment.

At minimum, review the following permissions:

| IAM Action | Purpose |
|---|---|
| `ecs:DescribeServices` | Retrieve ECS service information |
| `ecs:DescribeTaskDefinition` | Retrieve the current Task Definition |
| `ecs:RegisterTaskDefinition` | Register a new Task Definition revision |
| `ecs:UpdateService` | Update the ECS service |
| `iam:PassRole` | Pass the Task Role and Execution Role when registering the Task Definition, when applicable |

Use the principle of least privilege. Restrict access to the resources and IAM roles required by your environment.

The ECS Task Execution Role is separate from the identity used to execute Deploy Platform. It must also be configured appropriately for the tasks, including permission to pull private ECR images when applicable.

## Usage

After installation and AWS configuration, you can use the CLI.

### Check the application

```bash
deploy-platform hello
```

### Check the version

```bash
deploy-platform version
```

### Execute a deployment

```bash
deploy-platform deploy \
  --cluster production \
  --service api \
  --tag v2.0 \
  --region us-east-2
```

### Deployment parameters

| Parameter | Description | Example |
|---|---|---|
| `--cluster` | ECS cluster name | `production` |
| `--service` | ECS service name | `api` |
| `--tag` | New Docker image tag | `v2.0` |
| `--region` | AWS region | `us-east-2` |

The application uses the existing image reference in the current Task Definition and replaces its tag. Make sure the requested image version has already been published and is accessible to ECS.

## Testing

The project uses Pytest for automated testing.

Install Pytest:

```bash
pip install pytest
```

Run the test suite:

```bash
pytest -v
```

The tests use mocks to simulate AWS ECS responses and validate the deployment logic without creating AWS resources.

They cover:

- ECS service retrieval.
- Task Definition retrieval.
- Container image identification.
- Task Definition payload construction.
- Container image updates.
- Task Definition registration.
- ECS service updates.
- Deployment stabilization using a waiter.
- Waiter error handling.
- CLI execution and parameter handling.

## Current limitations

The current implementation focuses on updating an existing ECS service.

The following capabilities are outside the current scope:

- Creating ECS clusters and services.
- Creating AWS infrastructure.
- Building Docker images.
- Pushing images to ECR.
- Automated rollback.
- Terraform infrastructure provisioning.
- GitHub Actions CI/CD integration.
- Monitoring and observability dashboards.

## Contributing

Contributions, suggestions, and improvements are welcome.

If you find a bug or have an idea for improvement, feel free to open an issue or submit a pull request.

## Author

**Felipe Bastos Cabral**

Platform Engineering | DevOps | SRE

GitHub: https://github.com/FelipeBastosCabral

---

*Deploy Platform — Simplifying AWS ECS deployments through Python automation.*
