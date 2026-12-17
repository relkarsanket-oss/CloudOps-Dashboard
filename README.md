# CloudOps Dashboard

A web-based cloud infrastructure monitoring and management platform built with HTML, CSS, JavaScript, Python, FastAPI and AWS Boto3.

## Project Overview

CloudOps Dashboard provides a web interface and REST API for monitoring and managing AWS infrastructure resources.

The backend integrates with AWS services to retrieve EC2 instances, S3 buckets and RDS database instances. It also provides resource-management operations for EC2 and RDS instances.

The project is developed incrementally, with an emphasis on modular backend architecture, API error handling, automated testing, containerization and local Kubernetes deployment.

## Current Implementation Status

### Implemented

- Interactive frontend dashboard using HTML, CSS and JavaScript.
- Python FastAPI backend.
- Versioned REST API endpoints.
- AWS SDK integration using Boto3.
- AWS region configuration through environment variables.
- EC2, S3 and RDS resource retrieval.
- EC2 instance start, stop and reboot API operations.
- RDS instance start and stop API operations.
- AWS STS identity and connectivity endpoint.
- Monitoring API structure for EC2, S3, RDS and CloudWatch alarms.
- API error handling and structured responses.
- CORS configuration for local frontend development.
- Automated backend tests using Pytest.
- Git and GitHub version control.
- Docker containerization using a dedicated backend image.
- Docker Compose deployment.
- Non-root container execution and read-only root filesystem configuration.
- Local Kubernetes deployment using Namespace, ConfigMap, Deployment and Service manifests.
- Kubernetes security hardening, including restricted container permissions, non-root execution and read-only root filesystems.
- Kubernetes startup, readiness and liveness health probes.
- Local AWS SSO configuration and cache initialization for Kubernetes.
- Frontend integration with locally deployed backend environments.

### Planned

- CloudWatch metrics integration and performance monitoring.
- Live CloudWatch alarm retrieval and monitoring enhancements.
- Authentication and role-based access control.
- Cloud cost monitoring and optimization.
- Additional security improvements.
- Terraform infrastructure automation.
- Production AWS deployment.

## Technology Stack

| Area | Technologies |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Python 3.11, FastAPI |
| AWS SDK | Boto3 |
| AWS Services | EC2, S3, RDS, STS |
| Containerization | Docker, Docker Compose |
| Orchestration | Kubernetes |
| Testing | Pytest, FastAPI TestClient |
| Application Server | Uvicorn |
| Version Control | Git, GitHub |

## Project Architecture

```text
CloudOps-Dashboard/
|
+-- backend/
|   +-- app/
|   |   +-- api/
|   |   +-- models/
|   |   +-- services/
|   |   +-- main.py
|   +-- aws/
|   +-- tests/
|
+-- frontend/
|   +-- css/
|   +-- js/
|   +-- index.html
|
+-- kubernetes/
|   +-- namespace.yaml
|   +-- configmap.yaml
|   +-- configmap.local.yaml
|   +-- deployment.yaml
|   +-- service.yaml
|
+-- infrastructure/
+-- .dockerignore
+-- Dockerfile
+-- compose.yaml
+-- requirements.txt
+-- README.md
```

The architecture tree is a simplified overview of the main project components. Local AWS configuration and SSO cache files are maintained separately from repository credentials and must not be committed to GitHub.

## Features

### Frontend Dashboard

- Web-based dashboard interface.
- Navigation and dashboard sections.
- Resource summary cards and interface components.
- Backend health and AWS connectivity checks.
- Responsive styling and JavaScript interactions.
- Integration with locally running backend environments.

### Backend API

- FastAPI application.
- Versioned REST API under `/api/v1`.
- Structured API responses.
- Error handling for AWS resource operations.
- Interactive API documentation through Swagger UI.
- Health-check endpoint.

### AWS Integration

The backend uses Boto3 to communicate with AWS services.

**EC2**

- Retrieve instance IDs, types, states and IP addresses.
- Start instances.
- Stop instances.
- Reboot instances.

**S3**

- Retrieve bucket names and creation dates.

**RDS**

- Retrieve database identifiers, engines, versions and status.
- Start database instances.
- Stop database instances.

**STS**

- Retrieve AWS account identity and connectivity information.

### Docker and Docker Compose

- Backend containerization using a Python 3.11 base image.
- Dedicated Docker image for the FastAPI backend.
- Docker Compose service configuration.
- Non-root container execution.
- Read-only root filesystem.
- Container health check.
- AWS configuration integration through project-local configuration mounts.

Docker backend health can be checked independently through its health endpoint. Kubernetes frontend integration is documented and verified separately below.

### Kubernetes

- Local Kubernetes deployment.
- Dedicated `cloudops-dashboard` namespace.
- Kubernetes ConfigMap and Secret-based AWS configuration inputs.
- Backend Deployment and ClusterIP Service.
- Non-root container execution.
- Read-only root filesystem.
- Restricted security context and dropped Linux capabilities.
- Startup, readiness and liveness probes.
- CPU and memory resource requests and limits.
- Local AWS SSO configuration and cache initialization.

The Kubernetes deployment has been tested locally using Docker Desktop Kubernetes. Production AWS Kubernetes deployment is not yet implemented.

## API Endpoints

### General

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Backend health check |
| GET | `/api/v1/status` | API status |
| GET | `/api/v1/aws/status` | AWS identity and connectivity |

### Monitoring

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/monitoring` | Retrieve the EC2, S3, RDS and CloudWatch alarm monitoring response structure |

The monitoring endpoint currently supports the monitoring response structure. Live CloudWatch metrics and alarm retrieval remain planned enhancements.

### Resource Retrieval

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/resources/ec2` | List EC2 instances |
| GET | `/api/v1/resources/s3` | List S3 buckets |
| GET | `/api/v1/resources/rds` | List RDS instances |

### EC2 Management

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/resources/ec2/{instance_id}/start` | Start EC2 instance |
| POST | `/api/v1/resources/ec2/{instance_id}/stop` | Stop EC2 instance |
| POST | `/api/v1/resources/ec2/{instance_id}/reboot` | Reboot EC2 instance |

### RDS Management

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/resources/rds/{db_instance_identifier}/start` | Start RDS instance |
| POST | `/api/v1/resources/rds/{db_instance_identifier}/stop` | Stop RDS instance |

**Important:** Resource-management POST endpoints can modify AWS resources. Use them only with the appropriate AWS permissions and intended resource identifiers. The project uses a read-only AWS role for its current monitoring setup; management operations require appropriate additional permissions.

## Installation and Setup

### Prerequisites

- Python 3.11 or compatible version.
- Git.
- Docker Desktop for container deployment.
- Kubernetes enabled in Docker Desktop for local Kubernetes deployment.
- AWS account and valid AWS credentials for live AWS operations.
- Appropriate IAM permissions for the AWS operations being performed.

### 1. Clone the repository

```cmd
git clone https://github.com/relkarsanket-oss/CloudOps-Dashboard.git
cd CloudOps-Dashboard
```

### 2. Create a virtual environment

Windows CMD:

```cmd
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```cmd
pip install -r requirements.txt
```

### 4. Configure AWS region

The default AWS region is:

```text
ap-south-1
```

To override it in Windows CMD:

```cmd
set AWS_REGION=ap-south-1
```

Configure valid AWS credentials using an appropriate AWS CLI profile or environment variables before making live AWS API requests.

For AWS SSO, authenticate using the configured AWS CLI profile.

Do not commit AWS access keys, secret keys, SSO cache files or other credentials to GitHub.

## Running the Application

The application can be run directly with Python, using Docker Compose, or through the local Kubernetes deployment.

### Option 1: Run the backend directly

#### Terminal 1 – Start the backend

Activate the virtual environment and run:

```cmd
python -m uvicorn backend.app.main:app --reload
```

Backend address:

```text
http://127.0.0.1:8000
```

Health check:

```text
http://127.0.0.1:8000/health
```

#### Terminal 2 – Start the frontend

From the project root:

```cmd
python -m http.server 5500 --directory frontend
```

Frontend address:

```text
http://127.0.0.1:5500
```

The backend CORS configuration currently allows this local frontend origin.

### Option 2: Run using Docker Compose

Make sure Docker Desktop is running and the required project-local AWS configuration is available.

Build and start the backend:

```cmd
docker compose up -d --build backend
```

Check container status:

```cmd
docker compose ps
```

Check backend health:

```cmd
curl.exe http://127.0.0.1:8000/health
```

The Docker backend is available at:

```text
http://127.0.0.1:8000
```

To view container logs:

```cmd
docker compose logs backend
```

To stop the Docker Compose deployment:

```cmd
docker compose down
```

### Option 3: Run using local Kubernetes

The Kubernetes manifests are located in the `kubernetes` directory.

The local deployment includes:

- Namespace: `cloudops-dashboard`
- Deployment: `cloudops-backend`
- Service: `cloudops-backend`
- ConfigMap: `aws-config`
- Secret: `aws-sso-cache`

The AWS configuration and SSO cache must be prepared locally before deployment. Do not put actual credentials or SSO cache contents in the Git repository.

#### 1. Apply Kubernetes namespace

From the project root:

```cmd
kubectl apply -f kubernetes/namespace.yaml
```

#### 2. Apply AWS ConfigMap

Apply the project-local AWS configuration:

```cmd
kubectl apply -f kubernetes/configmap.local.yaml
```

The ConfigMap contains the AWS CLI profile and SSO session configuration for `cloudops-dashboard`.

#### 3. Authenticate with AWS SSO

Authenticate using the project's local AWS CLI configuration and SSO cache.

```cmd
aws sso login --profile cloudops-dashboard
```

Verify AWS identity:

```cmd
aws sts get-caller-identity --profile cloudops-dashboard --region ap-south-1
```

The SSO cache must be available in the project-local directory:

```text
.docker/.aws/sso/cache/
```

Do not use the repository's ordinary source directories to store authentication tokens.

#### 4. Create or update the Kubernetes SSO Secret

From the project root, execute:

```cmd
kubectl -n cloudops-dashboard create secret generic aws-sso-cache --from-file=.docker\.aws\sso\cache --dry-run=client -o yaml | kubectl apply -f -
```

This command:

- Reads the locally stored SSO cache files.
- Creates the Kubernetes Secret named `aws-sso-cache`.
- Updates the existing Secret when necessary.
- Avoids writing the Secret manifest or authentication tokens into the Git repository.

The Secret is consumed by the Kubernetes initialization container, which copies the configuration and cache into the application's writable AWS directory.

Never display, decode, publish or commit SSO cache contents.

#### 5. Apply the remaining Kubernetes manifests

```cmd
kubectl apply -f kubernetes/deployment.yaml
kubectl apply -f kubernetes/service.yaml
```

#### 6. Verify Kubernetes resources

```cmd
kubectl get all -n cloudops-dashboard
```

Check the backend pods:

```cmd
kubectl get pods -n cloudops-dashboard
```

Check Deployment rollout:

```cmd
kubectl rollout status deployment/cloudops-backend -n cloudops-dashboard
```

#### 7. Forward the backend service port

```cmd
kubectl port-forward service/cloudops-backend 8001:8000 -n cloudops-dashboard
```

Keep this terminal running while using the Kubernetes backend.

The Kubernetes backend is available locally at:

```text
http://127.0.0.1:8001
```

#### 8. Verify Kubernetes backend endpoints

Health check:

```text
http://127.0.0.1:8001/health
```

AWS connectivity:

```text
http://127.0.0.1:8001/api/v1/aws/status
```

Monitoring:

```text
http://127.0.0.1:8001/api/v1/monitoring
```

The local Kubernetes backend has been verified with successful health, AWS connectivity and monitoring API responses.

#### 9. Open the frontend with Kubernetes

When using VS Code Live Server on port 5500, open:

```text
http://127.0.0.1:5500/frontend/?backend=kubernetes
```

This selects the Kubernetes backend on port 8001.

For the default local or Docker backend on port 8000, use:

```text
http://127.0.0.1:5500/frontend/
```

The frontend selects its backend based on the `backend=kubernetes` URL parameter.

#### Kubernetes integration verification

The local integration has been tested for:

- Backend health endpoint returning HTTP 200.
- AWS identity and connectivity endpoint returning HTTP 200.
- Monitoring endpoint returning HTTP 200.
- Frontend displaying the AWS connection status.
- EC2, S3 and RDS sections loading without errors.
- Recent Alerts section loading with the current empty alert state.
- Browser console showing no frontend errors.

This verifies local Kubernetes integration; it does not represent a production AWS deployment.

## API Documentation

FastAPI automatically generates interactive API documentation.

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

ReDoc:

```text
http://127.0.0.1:8000/redoc
```

For Docker Compose, use port 8000.

For Kubernetes, use port 8001 while the port-forward process is running:

```text
http://127.0.0.1:8001/docs
```

## Running Tests

Activate the virtual environment and execute:

```cmd
pytest -q
```

The backend tests use mocked AWS interactions where appropriate, allowing the test suite to run without depending on live AWS resources.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `AWS_REGION` | `ap-south-1` | AWS region used by Boto3 clients |

AWS credentials should be supplied securely through the standard AWS credential mechanisms.

For this project, AWS CLI configuration and SSO authentication cache files are maintained locally under:

```text
.docker/.aws/
```

The relevant files include:

- `.docker/.aws/config` – AWS CLI profile and SSO session configuration.
- `.docker/.aws/sso/cache/` – AWS SSO authentication cache.
- `.docker/.aws/cli/cache/` – AWS CLI cache files, when generated.

Docker and Kubernetes use the project-local AWS configuration and SSO integration.

These files contain local authentication data and must never be committed to GitHub, published or shared.

Never commit AWS access keys, secret keys, SSO cache files or other authentication material to GitHub.

## Future Development Roadmap

1. Integrate CloudWatch performance metrics.
2. Complete live CloudWatch alarm monitoring.
3. Introduce authentication and role-based access control.
4. Add cloud cost monitoring and further security improvements.
5. Explore Terraform for infrastructure automation.
6. Improve deployment automation and operational monitoring.
7. Deploy the application to AWS.

## Project Status

CloudOps Dashboard is an actively developed portfolio project demonstrating:

- Frontend development using HTML, CSS and JavaScript.
- Python backend engineering with FastAPI.
- REST API development and error handling.
- AWS SDK integration using Boto3.
- EC2, S3 and RDS resource retrieval and management API operations.
- Automated backend testing.
- Docker containerization and Docker Compose deployment.
- Local Kubernetes deployment and security hardening.
- Frontend integration with locally deployed backend environments.

Docker and local Kubernetes deployment have been implemented and verified. Terraform automation, live CloudWatch metrics and alarm retrieval, and production AWS deployment remain future development goals.

---

**GitHub Repository:**

https://github.com/relkarsanket-oss/CloudOps-Dashboard
