
from unittest.mock import patch, Mock
import requests
from app import app


def test_homepage():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert b"CloudPulse" in response.data


def test_health():
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"


def test_metrics():
    client = app.test_client()
    response = client.get("/metrics")
    assert response.status_code == 200
    assert b"cloudpulse_website_up" in response.data


@patch("app.requests.get")
def test_website_status(mock_get):
    mock_get.return_value = Mock(status_code=200)

    client = app.test_client()
    response = client.get("/api/status")
    data = response.get_json()

    assert response.status_code == 200
    assert len(data) == 4
    assert all(site["status"] == "Online" for site in data)


@patch("app.requests.get")
def test_website_failure(mock_get):
    mock_get.side_effect = requests.exceptions.Timeout()

    client = app.test_client()
    response = client.get("/api/status")
    data = response.get_json()

    assert response.status_code == 200
    assert all(site["status"] == "Offline" for site in data)
