"""
Tests for resume endpoints.
"""
import os
import pytest
from fastapi import status
from httpx import AsyncClient
import tempfile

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
def sample_resume_file():
    """Create a sample resume file for testing"""
    # Create a temporary text file with sample resume content
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as temp:
        temp.write(b"""
        John Doe
        Software Engineer
        
        Skills:
        Python, JavaScript, React, FastAPI, SQL
        
        Experience:
        - Senior Developer at Tech Corp (2020-Present)
        - Software Engineer at Dev Inc (2018-2020)
        
        Education:
        - BS Computer Science, University of Technology (2018)
        """)
        temp_path = temp.name
    
    yield temp_path
    
    # Clean up the temporary file
    os.unlink(temp_path)


@pytest.mark.asyncio
async def test_upload_resume_success(async_client: AsyncClient, auth_headers, sample_resume_file):
    """Test successful resume upload"""
    with open(sample_resume_file, "rb") as f:
        response = await async_client.post(
            "/resume/upload",
            headers=auth_headers,
            files={"file": ("resume.txt", f, "text/plain")}
        )
    
    assert response.status_code == status.HTTP_200_OK
    assert "resume_id" in response.json()
    assert "skills" in response.json()


@pytest.mark.asyncio
async def test_upload_resume_invalid_file_type(async_client: AsyncClient, auth_headers):
    """Test resume upload with invalid file type"""
    # Create a temporary file with invalid extension
    with tempfile.NamedTemporaryFile(suffix=".xyz", delete=False) as temp:
        temp.write(b"Invalid file content")
        temp_path = temp.name
    
    try:
        with open(temp_path, "rb") as f:
            response = await async_client.post(
                "/resume/upload",
                headers=auth_headers,
                files={"file": ("resume.xyz", f, "text/plain")}
            )
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "detail" in response.json()
    finally:
        # Clean up
        os.unlink(temp_path)


@pytest.mark.asyncio
async def test_get_resume_not_found(async_client: AsyncClient, auth_headers):
    """Test getting a non-existent resume"""
    response = await async_client.get(
        "/resume/999",  # Non-existent ID
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert "detail" in response.json()
    assert response.json()["detail"] == "Resume not found"


@pytest.mark.asyncio
async def test_get_resume_success(async_client: AsyncClient, auth_headers, sample_resume_file):
    """Test getting an existing resume"""
    # First upload a resume
    with open(sample_resume_file, "rb") as f:
        upload_response = await async_client.post(
            "/resume/upload",
            headers=auth_headers,
            files={"file": ("resume.txt", f, "text/plain")}
        )
    
    resume_id = upload_response.json()["resume_id"]
    
    # Then get the resume
    response = await async_client.get(
        f"/resume/{resume_id}",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK
    assert "id" in response.json()
    assert response.json()["id"] == resume_id
    assert "filename" in response.json()
    assert "skills" in response.json()
    assert "experience" in response.json()
