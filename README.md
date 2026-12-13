
# CloudPulse - Website Health Monitor

CloudPulse is a lightweight website monitoring application
built using Python Flask, with Prometheus-compatible metrics.

## Features

- Real-time website availability monitoring
- HTTP status code tracking
- Response time monitoring
- Concurrent website health checks
- Automatic dashboard refresh every 30 seconds
- Prometheus metrics endpoint
- Automated testing using Pytest

## Technology Stack

### Implemented
- Python
- Flask
- HTML, CSS, JavaScript
- Pytest
- Prometheus Python Client

### Planned DevOps Integration
- Docker and Docker Hub
- Jenkins CI/CD
- Kubernetes
- Helm
- Prometheus and Grafana
- AWS EC2
- Terraform
- Ansible

## Run Locally

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| / | Monitoring dashboard |
| /api/status | Website status API |
| /health | Application health check |
| /metrics | Prometheus metrics |

## Automated Testing

```bash
python -m pytest -v
```

## Current Status

Application development completed.
DevOps infrastructure and deployment in progress.

## Author

Dhanush S M
Cloud and DevOps Engineer

Jenkins CI/CD pipeline successfully implemented.
