"""
Tests for voice transcription endpoints.
"""
import os
import pytest
from fastapi import status
from httpx import AsyncClient
import tempfile
from unittest.mock import patch

from tests.conftest import TEST_USER_EMAIL, TEST_USER_PASSWORD


@pytest.fixture
async def auth_headers(async_client: AsyncClient):
    """Get authentication headers for test user"""
    login_response = await async_client.post(
        "/auth/login",
        data={"username": TEST_USER_EMAIL, "password": TEST_USER_PASSWORD}
    )
    
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def sample_audio_file():
    """Create a sample audio file for testing"""
    # Create a temporary file with .wav extension
    # In a real test, this would be an actual audio file
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp:
        temp.write(b"Mock audio content")
        temp_path = temp.name
    
    yield temp_path
    
    # Clean up the temporary file
    os.unlink(temp_path)


@pytest.mark.asyncio
async def test_transcribe_audio_success(async_client: AsyncClient, auth_headers, sample_audio_file):
    """Test successful audio transcription"""
    # Mock the transcribe_wav function to return a fixed text
    with patch("app.voice.service.transcribe_wav", return_value="This is a test transcription."):
        with open(sample_audio_file, "rb") as f:
            response = await async_client.post(
                "/audio/transcribe",
                headers=auth_headers,
                files={"file": ("recording.wav", f, "audio/wav")}
            )
        
        assert response.status_code == status.HTTP_200_OK
        assert "text" in response.json()
        assert response.json()["text"] == "This is a test transcription."


@pytest.mark.asyncio
async def test_transcribe_audio_invalid_file_type(async_client: AsyncClient, auth_headers):
    """Test transcription with invalid file type"""
    # Create a temporary file with invalid extension
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as temp:
        temp.write(b"Not an audio file")
        temp_path = temp.name
    
    try:
        with open(temp_path, "rb") as f:
            response = await async_client.post(
                "/audio/transcribe",
                headers=auth_headers,
                files={"file": ("recording.txt", f, "text/plain")}
            )
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "detail" in response.json()
    finally:
        # Clean up
        os.unlink(temp_path)


@pytest.mark.asyncio
async def test_transcribe_audio_unauthorized(async_client: AsyncClient, sample_audio_file):
    """Test transcription without authentication"""
    with open(sample_audio_file, "rb") as f:
        response = await async_client.post(
            "/audio/transcribe",
            files={"file": ("recording.wav", f, "audio/wav")}
        )
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "detail" in response.json()
    assert response.json()["detail"] == "Not authenticated"
