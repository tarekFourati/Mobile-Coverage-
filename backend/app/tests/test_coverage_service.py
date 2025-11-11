from unittest.mock import patch, MagicMock, AsyncMock

import pandas as pd
import pytest
from fastapi import HTTPException

from app.services.coverage import CoverageService


@pytest.fixture
def sample_towers_df():
    """Small DataFrame with mock tower data for testing."""
    return pd.DataFrame({
        'Operateur': ['Orange', 'Orange', 'SFR', 'SFR', 'Bouygues', 'Free'],
        'x': [652000.0, 654000.0, 652100.0, 670000.0, 652200.0, 652300.0],
        'y': [6860000.0, 6862000.0, 6860100.0, 6880000.0, 6860200.0, 6860300.0],
        '2G': [1, 1, 1, 0, 1, 0],
        '3G': [1, 0, 0, 1, 1, 1],
        '4G': [1, 1, 1, 1, 0, 1]
    })


@pytest.fixture
def mock_geocoding_success():
    """Mock successful geocoding API response with high score."""
    return {
        "features": [{
            "geometry": {
                "coordinates": [2.378185, 48.898595]
            },
            "properties": {
                "score": 0.95,
                "label": "157 Boulevard Macdonald, 75019 Paris"
            }
        }]
    }


@pytest.fixture
def mock_geocoding_low_score():
    """Mock geocoding API response with score below threshold."""
    return {
        "features": [{
            "geometry": {
                "coordinates": [2.3522, 48.8566]
            },
            "properties": {
                "score": 0.5
            }
        }]
    }


@pytest.fixture
def mock_geocoding_empty():
    """Mock empty geocoding API response."""
    return {
        "features": []
    }


class TestCoverageServiceInitialization:
    """Tests for loading tower data and KDTree construction."""

    @patch('pandas.read_csv')
    def test_load_towers_success(self, mock_read_csv, sample_towers_df):
        """Test successful tower data loading and KDTree construction."""
        mock_read_csv.return_value = sample_towers_df

        service = CoverageService()
        service.load_towers()

        assert len(service.kdtrees) == 3
        assert '2G' in service.kdtrees
        assert '3G' in service.kdtrees
        assert '4G' in service.kdtrees

        assert '2G' in service.towers
        assert '3G' in service.towers
        assert '4G' in service.towers

        for tech in ['2G', '3G', '4G']:
            assert service.kdtrees[tech] is not None
            assert len(service.towers[tech]) > 0


class TestAddressTransformation:
    """Tests for address transformation """

    @pytest.mark.asyncio
    @patch('httpx.AsyncClient')
    async def test_get_lambert_coordinates_success(
        self, mock_client_class, mock_geocoding_success
    ):
        mock_response = MagicMock()
        mock_response.json.return_value = mock_geocoding_success

        mock_client = AsyncMock()
        mock_client.__aenter__.return_value = mock_client
        mock_client.get.return_value = mock_response
        mock_client_class.return_value = mock_client

        service = CoverageService()

        x, y = await service.get_lambert_coordinates("157 Bd Macdonald, 75019")
        mock_client.get.assert_called_once()

        assert isinstance(x, float)
        assert isinstance(y, float)
        assert 650000 < x < 660000
        assert 6860000 < y < 6870000

    @pytest.mark.asyncio
    @patch('httpx.AsyncClient')
    async def test_get_lambert_coordinates_low_score(
        self, mock_client_class, mock_geocoding_low_score
    ):
        """Test that low confidence scores raise HTTPException with 422."""
        mock_response = MagicMock()
        mock_response.json.return_value = mock_geocoding_low_score

        mock_client = AsyncMock()
        mock_client.__aenter__.return_value = mock_client
        mock_client.get.return_value = mock_response
        mock_client_class.return_value = mock_client

        service = CoverageService()

        with pytest.raises(HTTPException) as exc_info:
            await service.get_lambert_coordinates("vague address")

        assert exc_info.value.status_code == 422
        assert "ambiguous" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    @patch('httpx.AsyncClient')
    async def test_get_lambert_coordinates_empty_response(
        self, mock_client_class, mock_geocoding_empty
    ):
        """Test handling of empty geocoding response."""
        mock_response = MagicMock()
        mock_response.json.return_value = mock_geocoding_empty

        mock_client = AsyncMock()
        mock_client.__aenter__.return_value = mock_client
        mock_client.get.return_value = mock_response
        mock_client_class.return_value = mock_client

        service = CoverageService()

        with pytest.raises(HTTPException) as exc_info:
            await service.get_lambert_coordinates("nonexistent address")

        assert exc_info.value.status_code == 404

    @pytest.mark.asyncio
    @patch('httpx.AsyncClient')
    async def test_get_lambert_coordinates_api_failure(self, mock_client_class):
        """Test handling of API network failure."""
        mock_client = AsyncMock()
        mock_client.__aenter__.return_value = mock_client
        mock_client.get.side_effect = Exception("Network error")
        mock_client_class.return_value = mock_client

        service = CoverageService()

        with pytest.raises(HTTPException) as exc_info:
            await service.get_lambert_coordinates("any address")

        assert exc_info.value.status_code == 404


class TestCoverageChecking:
    """Tests for coverage checking logic."""

    @pytest.mark.asyncio
    @patch('pandas.read_csv')
    async def test_check_coverage_with_mock_data(self, mock_read_csv, sample_towers_df):
        """Test coverage checking with mock tower data."""
        mock_read_csv.return_value = sample_towers_df

        service = CoverageService()
        service.load_towers()

        # Mock get_lambert_coordinates to return coordinates near towers
        with patch.object(service, 'get_lambert_coordinates', return_value=(652000.0, 6860000.0)):
            result = await service.check_coverage("whatever address")

        assert isinstance(result, dict)
        assert len(result) > 0

        for operator, coverage in result.items():
            assert isinstance(coverage, dict)
            for tech, has_coverage in coverage.items():
                assert tech in ['2G', '3G', '4G']
                assert has_coverage is True

    @pytest.mark.asyncio
    @patch('pandas.read_csv')
    async def test_check_coverage_no_coverage(self, mock_read_csv, sample_towers_df):
        """Test coverage checking for location far from all towers."""
        mock_read_csv.return_value = sample_towers_df

        service = CoverageService()
        service.load_towers()

        with patch.object(service, 'get_lambert_coordinates', return_value=(900000.0, 7000000.0)):
            result = await service.check_coverage("remote address")

        assert isinstance(result, dict)
        assert len(result) == 0
