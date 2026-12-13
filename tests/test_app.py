
from unittest.mock import patch, Mock
import requests
import pytest
from app import app, refresh_status
import app as cloudpulse


@pytest.fixture(autouse=True)
def reset_cache():
    with cloudpulse.results_lock:
        cloudpulse.latest_results = []

    yield

    with cloudpulse.results_lock:
        cloudpulse.latest_results = []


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


@patch("app.requests.get")
def test_cached_results(mock_get):
    mock_get.return_value = Mock(status_code=200)

    refresh_status()

    client = app.test_client()

    first = client.get("/api/status")
    second = client.get("/api/status")

    assert first.get_json() == second.get_json()
    assert mock_get.call_count == 4


@patch("app.requests.get")
def test_refresh_updates_cache(mock_get):
    mock_get.return_value = Mock(status_code=200)
    refresh_status()

    mock_get.side_effect = requests.exceptions.Timeout()
    refresh_status()

    client = app.test_client()
    data = client.get("/api/status").get_json()

    assert all(site["status"] == "Offline" for site in data)
