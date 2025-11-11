from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    """FastAPI test client with mocked tower loading to disable loading the data ."""
    with patch("app.main.coverage_service.load_towers") as mock_load:
        mock_load.return_value = None
        yield TestClient(app)


@pytest.fixture
def mock_coverage_result():
    """Mock coverage result for a single address."""
    return {
        "Orange": {"2G": True, "3G": True, "4G": True},
        "SFR": {"2G": True, "3G": False, "4G": True},
        "Bouygues": {"2G": True, "3G": True, "4G": False},
        "Free": {"2G": False, "3G": True, "4G": True}
    }


class TestSingleAddressEndpoint:
    """Tests for GET /api/coverage endpoint."""

    @patch('app.services.coverage.coverage_service.check_coverage')
    def test_get_coverage_success(self, mock_check_coverage, client, mock_coverage_result):
        """Test successful single address coverage query."""
        mock_check_coverage.return_value = mock_coverage_result

        response = client.get("/api/coverage", params={"address": "157 Bd Macdonald, 75019"})

        assert response.status_code == 200
        data = response.json()

        assert "Orange" in data
        assert "SFR" in data
        assert "Bouygues" in data
        assert "Free" in data

        assert data["Orange"]["2G"] is True
        assert data["Orange"]["3G"] is True
        assert data["Orange"]["4G"] is True

    @patch('app.services.coverage.coverage_service.check_coverage')
    def test_get_coverage_no_coverage(self, mock_check_coverage, client):
        """Test address with no coverage."""
        mock_check_coverage.return_value = {}

        response = client.get("/api/coverage", params={"address": "remote location"})

        assert response.status_code == 200
        data = response.json()

        # All operators should have default (False) coverage
        for operator in ["Orange", "SFR", "Bouygues", "Free"]:
            assert data[operator]["2G"] is False
            assert data[operator]["3G"] is False
            assert data[operator]["4G"] is False

    def test_get_coverage_missing_address(self, client):
        """Test missing address parameter."""
        response = client.get("/api/coverage")

        assert response.status_code == 422


class TestMultipleAddressesEndpoint:
    """Tests for POST /api/coverage endpoint."""

    @patch('app.services.coverage.coverage_service.check_coverage')
    def test_post_coverage_success(self, mock_check_coverage, client, mock_coverage_result):
        """Test successful multiple addresses query."""
        mock_check_coverage.return_value = mock_coverage_result

        addresses = ["157 Bd Macdonald, 75019", "1 Rue de Rivoli, 75001"]
        response = client.post("/api/coverage", json={"addresses": addresses})

        assert response.status_code == 200
        data = response.json()

        assert "results" in data
        assert len(data["results"]) == 2

        # Verify both addresses in results
        for address in addresses:
            assert address in data["results"]

    def test_post_coverage_invalid_payload(self, client):
        """Test POST with invalid request payload."""
        response = client.post("/api/coverage", json={"invalid_key": ["address"]})

        assert response.status_code == 422  # Validation error

    @patch('app.services.coverage.coverage_service.check_coverage')
    def test_post_coverage_mixed_results(self, mock_check_coverage, client, mock_coverage_result):
        """Test POST where some addresses have coverage and others don't."""
        # The first address has coverage,the second doesn't
        mock_check_coverage.side_effect = [mock_coverage_result, {}]

        addresses = ["157 Bd Macdonald, 75019", "remote location"]
        response = client.post("/api/coverage", json={"addresses": addresses})

        assert response.status_code == 200
        data = response.json()

        assert data["results"]["157 Bd Macdonald, 75019"]["Orange"]["2G"] is True
        assert data["results"]["remote location"]["Orange"]["2G"] is False
