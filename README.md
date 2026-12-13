
# CloudPulse — Kubernetes Website Monitoring & DevOps Automation

![Python](https://img.shields.io/badge/Python-3.14-blue)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED)
![Jenkins](https://img.shields.io/badge/Jenkins-CI%2FCD-D24939)
![Kubernetes](https://img.shields.io/badge/Kubernetes-Orchestration-326CE5)
![Helm](https://img.shields.io/badge/Helm-Package%20Management-0F1689)
![Prometheus](https://img.shields.io/badge/Prometheus-Monitoring-E6522C)
![Grafana](https://img.shields.io/badge/Grafana-Observability-F46800)

## Overview

CloudPulse is a containerized website health monitoring application
built with Python and Flask, featuring automated CI/CD, Kubernetes
orchestration, Helm-based deployments, and real-time observability.

The project demonstrates an end-to-end DevOps workflow, from source
code management and automated testing to container publishing,
application deployment, and continuous monitoring.

## Key Features

- Autonomous website health checks with a 30-second polling delay.
- Concurrent monitoring using Python multithreading.
- HTTP status code and response latency tracking.
- Thread-safe caching of website monitoring results.
- Responsive web dashboard with automatic refresh.
- Automated application testing using Pytest.
- Versioned Docker images published to Docker Hub.
- Jenkins CI/CD triggered automatically through SCM polling.
- Kubernetes deployments with two application replicas.
- Readiness and liveness probes.
- Kubernetes self-healing and horizontal scaling.
- Helm-based upgrades and rollback protection.
- Namespace-scoped Kubernetes access for Jenkins.
- Prometheus pod discovery and metrics collection.
- Custom eight-panel Grafana observability dashboard.

## System Architecture

```mermaid
flowchart TD
    A[Developer] -->|Git push| B[GitHub]
    B -->|SCM polling| C[Jenkins CI/CD]
    C --> D[Docker Build]
    D --> E[Pytest]
    E --> F[Helm Validation]
    F --> G[Docker Hub]
    C -->|Helm Upgrade| H

    subgraph K8S[Kubernetes - kind Cluster]
        subgraph APP[CloudPulse Namespace]
            H[Deployment]
            H --> P1[CloudPulse Pod 1]
            H --> P2[CloudPulse Pod 2]
            S[ClusterIP Service] --> P1
            S --> P2
        end

        subgraph MON[Monitoring Namespace]
            PR[Prometheus]
            GR[Grafana]
            GR -->|PromQL Queries| PR
        end

        PR -->|Scrape /metrics| P1
        PR -->|Scrape /metrics| P2
    end

    G -->|Pull Versioned Image| P1
    G -->|Pull Versioned Image| P2
    P1 --> W[External Websites]
    P2 --> W
    U[Browser] -->|Port Forward| S
```

## Technology Stack

| Category | Technologies |
|----------|--------------|
| Operating System | Ubuntu, WSL2 |
| Backend | Python, Flask, Gunicorn |
| Frontend | HTML, CSS, JavaScript |
| Testing | Pytest, unittest.mock |
| Version Control | Git, GitHub |
| Containerization | Docker |
| Container Registry | Docker Hub |
| CI/CD | Jenkins |
| Orchestration | Kubernetes, kind |
| Package Management | Helm |
| Security | Kubernetes RBAC, non-root containers |
| Monitoring | Prometheus, PromQL |
| Visualization | Grafana |

## CI/CD Pipeline

The Jenkins pipeline automatically detects source code changes
and executes the following stages:

1. Checkout source code from GitHub.
2. Build a versioned Docker image.
3. Execute automated application tests.
4. Validate the Helm chart.
5. Publish images to Docker Hub.
6. Deploy the new image to Kubernetes using Helm.
7. Verify the Kubernetes deployment and rollout.

Helm rollback-on-failure protects against unsuccessful upgrades.

### Validated Pipeline Execution

- Build number: 9
- Trigger: SCM change
- Execution duration: 44 seconds
- Deployment status: Successful
- Application replicas: 2/2 Running
- Helm release revision: 6

These values represent a verified execution during development,
not continuously updated build statistics.

## Monitoring and Observability

CloudPulse independently monitors the following websites:

- Google
- GitHub
- Python
- Example

Each application replica performs concurrent website checks.
Results are cached and exposed through the application API
and Prometheus metrics endpoint.

Prometheus discovers application pods dynamically and collects
metrics every 15 seconds.

### Custom Prometheus Metrics

| Metric | Description |
|--------|-------------|
| cloudpulse_website_up | Latest recorded website health status |
| cloudpulse_response_seconds | Website response latency |
| cloudpulse_checks_total | Cumulative website checks per process |
| process_resident_memory_bytes | Application process memory |

### Grafana Dashboard

The custom dashboard contains eight monitoring panels:

1. Healthy Application Pods
2. Total Application Pods
3. Website Availability
4. Average Response Time
5. Website Response Latency
6. Website Health Status
7. Total Website Checks
8. Application Memory Usage

Dashboard configuration is backed up as a JSON file in
monitoring/dashboards/ for reproducibility.

## Repository Structure

```text
cloudpulse-devops/
├── app.py
├── gunicorn.conf.py
├── requirements.txt
├── Dockerfile
├── Jenkinsfile
├── .dockerignore
├── .gitignore
├── templates/
│   └── index.html
├── static/
│   └── style.css
├── tests/
│   └── test_app.py
├── k8s/
│   ├── namespace.yaml
│   ├── deployment.yaml
│   └── service.yaml
├── helm/
│   └── cloudpulse/
│       ├── Chart.yaml
│       ├── values.yaml
│       └── templates/
│           ├── deployment.yaml
│           └── service.yaml
├── monitoring/
│   ├── prometheus-values.yaml
│   ├── grafana-values.yaml
│   └── dashboards/
│       └── cloudpulse-dashboard.json
└── README.md
```

## Getting Started

### Clone the Repository

```bash
git clone https://github.com/Dhanushgowda10/cloudpulse-devops.git
cd cloudpulse-devops
```

### Run Locally

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000

### Run with Docker

```bash
docker build -t cloudpulse:local .
docker run --rm -p 5000:5000 cloudpulse:local
```

Alternatively, use the published image:

```bash
docker run --rm -p 5000:5000 dhanushgowda10/cloudpulse:9
```

### Run Automated Tests

```bash
python -m pytest -v -p no:cacheprovider
```

The test suite covers:

- Homepage functionality
- Application health endpoint
- Prometheus metrics endpoint
- Successful website checks
- Failed website checks
- Cached API responses
- Cache refresh behaviour

### Deploy to Kubernetes Using Helm

Prerequisites: Docker, kubectl, kind and Helm.

```bash
kind create cluster --name cloudpulse

helm upgrade --install cloudpulse ./helm/cloudpulse \
  --namespace cloudpulse \
  --create-namespace \
  --set-string image.tag=9 \
  --wait
```

Verify the deployment:

```bash
kubectl get pods -n cloudpulse
kubectl rollout status deployment/cloudpulse -n cloudpulse
```

Access the application:

```bash
kubectl port-forward svc/cloudpulse 5001:5000 -n cloudpulse
```

Open http://localhost:5001

### Install Prometheus and Grafana

```bash
helm repo add prometheus-community \
  https://prometheus-community.github.io/helm-charts

helm repo add grafana-community \
  https://grafana-community.github.io/helm-charts

helm repo update
```

Install Prometheus:

```bash
helm upgrade --install prometheus \
  prometheus-community/prometheus \
  --version 31.2.0 \
  --namespace monitoring \
  --create-namespace \
  -f monitoring/prometheus-values.yaml \
  --wait --timeout 10m
```

Install Grafana:

```bash
helm upgrade --install grafana \
  grafana-community/grafana \
  --version 15.0.0 \
  --namespace monitoring \
  -f monitoring/grafana-values.yaml \
  --wait --timeout 10m
```

Access monitoring services using separate terminals:

```bash
kubectl port-forward svc/prometheus-server 9090:80 -n monitoring
```

```bash
kubectl port-forward svc/grafana 3000:80 -n monitoring
```

Retrieve the Grafana administrator password privately:

```bash
kubectl get secret grafana -n monitoring \
  -o jsonpath='{.data.admin-password}' | base64 -d
echo
```

Import monitoring/dashboards/cloudpulse-dashboard.json
through Grafana's dashboard import interface and select
the configured Prometheus data source if required.

## Local Service Endpoints

| Service | URL |
|---------|-----|
| CloudPulse | http://localhost:5001 |
| Jenkins | http://localhost:8080 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

## Application API

| Endpoint | Purpose |
|----------|---------|
| / | Website monitoring dashboard |
| /api/status | Cached website monitoring results |
| /health | Application health check |
| /metrics | Prometheus metrics endpoint |

## Kubernetes Resilience

The following Kubernetes capabilities were demonstrated:

- Two-replica application deployment.
- Automatic replacement of manually deleted pods.
- Horizontal scaling from two to three replicas and back.
- Readiness and liveness health checks.
- Rolling application updates.
- Helm release history and successful rollback.

## Security Considerations

- Application containers run as a non-root user.
- Docker Hub credentials are managed using Jenkins Credentials.
- Jenkins uses a namespace-scoped Kubernetes service account.
- Kubernetes credentials are not stored in the repository.
- Jenkins service account tokens require periodic renewal.
- Monitoring services are accessed locally through port forwarding.

The namespace-scoped permissions are suitable for this local
learning environment. Production deployments would require
more restrictive RBAC and dedicated secret management.

## Current Limitations

- The project runs on a local single-node Kubernetes cluster.
- Prometheus and Grafana persistent storage is disabled.
- Each application replica independently checks the same websites.
- Monitoring pauses when the host machine is suspended.
- Website availability reflects the latest recorded observations,
  rather than a historical SLA calculation.
- Process-level memory metrics do not represent total container memory.

## Future Improvements

- AWS EC2 cloud deployment.
- Infrastructure provisioning using Terraform.
- Configuration automation using Ansible.
- Persistent monitoring storage.
- Prometheus Alertmanager integration.
- Horizontal Pod Autoscaler.
- HTTPS ingress and production-grade security.
- Dedicated monitoring workers.

## Docker Hub

https://hub.docker.com/r/dhanushgowda10/cloudpulse

## Author

**Dhanush S M**

Aspiring Cloud & DevOps Engineer

Microsoft Certified: Azure Fundamentals (AZ-900)
Microsoft Certified: Azure Administrator Associate (AZ-104)

GitHub: https://github.com/Dhanushgowda10

## Project Demonstration

### CloudPulse 2.0 — Application Dashboard

Modern, responsive website monitoring interface with autonomous
health checks, live latency metrics and endpoint status.

![CloudPulse Dashboard](docs/screenshots/cloudpulse.png)

### Jenkins CI/CD Pipeline

Successful automated build, testing, container publishing
and Kubernetes deployment triggered by an SCM change.

![Jenkins Pipeline](docs/screenshots/jenkins-pipeline.png)

### Automated Testing

Pytest-based application and monitoring functionality validation.

![Automated Tests](docs/screenshots/automated-tests.png)

### Grafana Observability Dashboard

Eight custom panels displaying application health, website
availability, response latency and process memory usage.

![Grafana Dashboard](docs/screenshots/grafana-dashboard.png)

### Prometheus Target Discovery

Dynamic Kubernetes pod discovery and successful metrics scraping.

![Prometheus Targets](docs/screenshots/prometheus-targets.png)

### Kubernetes Self-Healing and Scaling

Demonstration of automatic pod replacement and horizontal scaling.

![Kubernetes Pods](docs/screenshots/kubernetes-pods.png)

### Helm Release Management

Successful installation, upgrade and rollback operations.

![Helm History](docs/screenshots/helm-history.png)

### Infrastructure Deployment Status

Running Kubernetes application and monitoring infrastructure.

![Deployment Status](docs/screenshots/deployment-status.png)

