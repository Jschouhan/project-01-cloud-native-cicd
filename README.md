
# CloudStore — Cloud-Native CI/CD Platform

A cloud-native application delivery platform demonstrating containerization, automated CI/CD, Kubernetes orchestration, Infrastructure as Code, and deployment on Amazon EKS.

CloudStore is a FastAPI-based product management API backed by PostgreSQL. The application is containerized with Docker, tested through GitHub Actions, published to GitHub Container Registry, and deployed to Kubernetes using Helm.


## Architecture

```mermaid
flowchart TB
    Developer["Developer"]
    GitHub["GitHub Repository"]
    Actions["GitHub Actions CI/CD"]
    GHCR["GitHub Container Registry"]

    Developer --> GitHub
    GitHub --> Actions
    Actions -->|"Build and push image"| GHCR

    subgraph AWS["AWS Cloud"]
        subgraph VPC["VPC"]
            subgraph EKS["Amazon EKS Cluster"]
                Ingress["Ingress / Load Balancer"]
                Service["CloudStore Backend Service"]
                Backend["FastAPI Backend Pods"]
                DBService["PostgreSQL Service"]
                DB["PostgreSQL StatefulSet"]
                PVC["Persistent Volume Claim"]

                Ingress --> Service
                Service --> Backend
                Backend --> DBService
                DBService --> DB
                DB --> PVC
            end
        end
        EBS["AWS EBS Storage"]
        PVC --> EBS
    end

    GHCR -->|"Container image"| Backend

    Terraform["Terraform"]
    Terraform -->|"Provision infrastructure"| VPC
    Terraform --> EKS
    Terraform --> EBS

    Helm["Helm Chart"]
    Helm -->|"Deploy application resources"| EKS
```

## Technology Stack

| Area | Technology |
|---|---|
| Backend | Python, FastAPI |
| Database | PostgreSQL 16 |
| Database Migrations | Alembic |
| Containerization | Docker |
| CI/CD | GitHub Actions |
| Container Registry | GitHub Container Registry |
| Orchestration | Kubernetes |
| Packaging | Helm |
| Cloud Provider | Amazon Web Services |
| Kubernetes Service | Amazon EKS |
| Infrastructure as Code | Terraform |
| Persistent Storage | Amazon EBS, EBS CSI Driver |
| Testing | Pytest |
| Operating Environment | Ubuntu Linux |

## Project Features

- RESTful API for product management.
- PostgreSQL database integration.
- Product creation, retrieval, updating, and deletion.
- Input validation and error handling.
- Database schema migrations using Alembic.
- Health and readiness endpoints.
- Docker-based application deployment.
- Automated backend tests using Pytest.
- GitHub Actions CI pipeline.
- Docker image publishing to GHCR.
- Kubernetes deployment using Helm.
- AWS EKS infrastructure provisioned using Terraform.
- Persistent PostgreSQL storage using encrypted gp3 EBS volumes.
- AWS LoadBalancer for external API access.
- Kubernetes readiness and liveness probes.
- Kubernetes resource requests and limits.

## CI/CD Pipeline

The GitHub Actions workflow is defined in:

`.github/workflows/ci.yml`

Pipeline stages:

1. Checkout source code.
2. Set up Python 3.12.
3. Install backend dependencies.
4. Execute automated Pytest tests.
5. Configure Docker Buildx.
6. Authenticate with GitHub Container Registry.
7. Build and publish the Docker image.

Docker images are published with two tags:

- `latest`
- Git commit SHA

Repository:

https://github.com/Jschouhan/project-01-cloud-native-cicd

Container image:

`ghcr.io/jschouhan/project-01-cloud-native-cicd`

## AWS Infrastructure

The AWS environment is provisioned using Terraform.

Infrastructure components:

- Amazon VPC.
- Public subnets across two availability zones.
- Amazon EKS Kubernetes cluster.
- Managed EC2 worker node group.
- IAM roles and policies.
- EKS OIDC identity provider.
- AWS EBS CSI Driver.
- Encrypted gp3 persistent storage.

AWS Region: `ap-south-1` (Mumbai)

EKS Cluster: `cloudstore-eks`

Kubernetes Namespace: `cloudstore-eks`

Terraform configuration:

`infrastructure/terraform/`

## Kubernetes and Helm Deployment

The CloudStore application is deployed using the Helm chart:

`helm/cloudstore/`

Deployment command:

```bash
helm upgrade --install cloudstore helm/cloudstore \
  --namespace cloudstore-eks \
  --wait \
  --timeout 10m
```

Application components:

- FastAPI backend Deployment.
- PostgreSQL StatefulSet.
- Kubernetes Services.
- PostgreSQL PersistentVolumeClaim.
- AWS LoadBalancer Service.
- Database migration init container.
- Readiness and liveness probes.

Storage configuration:

- Storage class: `cloudstore-gp3`
- Volume type: `gp3`
- Requested capacity: `2Gi`
- Encryption: Enabled

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API welcome message |
| GET | `/health` | Application health |
| GET | `/ready` | Application and database readiness |
| POST | `/products/` | Create product |
| GET | `/products/` | List products |
| GET | `/products/{product_id}` | Retrieve product |
| PUT | `/products/{product_id}` | Update product |
| DELETE | `/products/{product_id}` | Delete product |

Interactive API documentation:

`/docs`

## AWS Deployment Validation

The live AWS EKS deployment was validated successfully.

| Test | Result |
|---|---|
| API root endpoint | HTTP 200 |
| Health endpoint | HTTP 200 |
| Readiness endpoint | HTTP 200 |
| Database connectivity | Connected |
| Product creation | HTTP 201 |
| Product listing | HTTP 200 |
| Product retrieval | HTTP 200 |
| Product update | HTTP 200 |
| Product deletion | HTTP 204 |
| Retrieval after deletion | HTTP 404 |

The PostgreSQL pod and backend pod were both running successfully.

The PostgreSQL PVC was successfully bound to the `cloudstore-gp3` storage class.

## Project Structure

```text
project-01-cloud-native-cicd/
├── .github/
│   └── workflows/
│       └── ci.yml
├── app/
│   ├── backend/
│   └── frontend/
├── docs/
│   └── architecture.md
├── helm/
│   └── cloudstore/
├── infrastructure/
│   └── terraform/
├── k8s/
├── scripts/
├── .gitignore
└── README.md
```

## Security and Reliability

Implemented:

- Non-root application container execution.
- Kubernetes Secrets for database credentials.
- Encrypted EBS persistent storage.
- Restricted EKS public API access.
- Kubernetes health probes.
- Container resource requests and limits.
- GitHub Actions permissions scoped to the required workflow operations.

## Future Improvements

- Prometheus and Grafana monitoring.
- Trivy container vulnerability scanning.
- Automated Helm deployment from GitHub Actions.
- Deployment rollback automation.
- Horizontal Pod Autoscaling.
- Centralized logging and alerting.
- Additional integration and failure-recovery tests.

## Learning Outcomes

This project demonstrates practical experience with:

- Linux and cloud infrastructure.
- Docker containerization.
- CI/CD automation.
- Kubernetes and Helm.
- Terraform infrastructure provisioning.
- AWS EKS administration.
- Persistent cloud storage.
- Database migrations.
- API testing and troubleshooting.

## Author

DevOps and Cloud Engineering Portfolio Project

GitHub: https://github.com/Jschouhan
