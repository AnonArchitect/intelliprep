"""
Tests for interview endpoints.
"""
import pytest
from fastapi import status
from httpx import AsyncClient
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
async def test_resume_id(async_client: AsyncClient, auth_headers):
    """Create a test resume and return its ID"""
    # Create a simple text resume
    resume_content = """
    John Doe
    Software Engineer
    
    Skills: Python, JavaScript, FastAPI, React
    Experience: 5 years
    """
    
    # Upload the resume
    files = {"file": ("resume.txt", resume_content.encode(), "text/plain")}
    response = await async_client.post(
        "/resume/upload",
        headers=auth_headers,
        files=files
    )
    
    assert response.status_code == status.HTTP_200_OK
    return response.json()["resume_id"]


@pytest.mark.asyncio
async def test_start_interview_success(async_client: AsyncClient, auth_headers, test_resume_id):
    """Test starting a new interview session"""
    with patch("app.interview.qa_logic.ask_next_question", return_value="Tell me about yourself."):
        response = await async_client.post(
            "/interview/start",
            headers=auth_headers,
            json={
                "role": "Software Engineer",
                "company": "Tech Corp",
                "resume_id": test_resume_id,
                "rounds": 3,
                "tts": False
            }
        )
        
        assert response.status_code == status.HTTP_200_OK
        assert "session_id" in response.json()
        assert "first_question_text" in response.json()
        assert response.json()["first_question_text"] == "Tell me about yourself."


@pytest.mark.asyncio
async def test_start_interview_invalid_resume(async_client: AsyncClient, auth_headers):
    """Test starting an interview with an invalid resume ID"""
    response = await async_client.post(
        "/interview/start",
        headers=auth_headers,
        json={
            "role": "Software Engineer",
            "company": "Tech Corp",
            "resume_id": 9999,  # Non-existent resume ID
            "rounds": 3,
            "tts": False
        }
    )
    
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert "detail" in response.json()
    assert response.json()["detail"] == "Resume not found"


@pytest.mark.asyncio
async def test_submit_answer(async_client: AsyncClient, auth_headers, test_resume_id):
    """Test submitting an answer and getting the next question"""
    # First start an interview
    with patch("app.interview.qa_logic.ask_next_question", return_value="Tell me about yourself."):
        start_response = await async_client.post(
            "/interview/start",
            headers=auth_headers,
            json={
                "role": "Software Engineer",
                "company": "Tech Corp",
                "resume_id": test_resume_id,
                "rounds": 3,
                "tts": False
            }
        )
    
    session_id = start_response.json()["session_id"]
    
    # Then submit an answer
    with patch("app.interview.qa_logic.ask_next_question", return_value="What are your strengths?"):
        answer_response = await async_client.post(
            "/interview/answer",
            headers=auth_headers,
            json={
                "session_id": session_id,
                "answer_text": "I am a software engineer with 5 years of experience."
            }
        )
        
        assert answer_response.status_code == status.HTTP_200_OK
        assert "next_question_text" in answer_response.json()
        assert answer_response.json()["next_question_text"] == "What are your strengths?"
        assert "session_status" in answer_response.json()


@pytest.mark.asyncio
async def test_submit_answer_invalid_session(async_client: AsyncClient, auth_headers):
    """Test submitting an answer to an invalid session"""
    response = await async_client.post(
        "/interview/answer",
        headers=auth_headers,
        json={
            "session_id": 9999,  # Non-existent session ID
            "answer_text": "This is my answer."
        }
    )
    
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert "detail" in response.json()
    assert response.json()["detail"] == "Interview session not found"


@pytest.mark.asyncio
async def test_finish_interview(async_client: AsyncClient, auth_headers, test_resume_id):
    """Test finishing an interview and generating feedback"""
    # First start an interview
    with patch("app.interview.qa_logic.ask_next_question", return_value="Tell me about yourself."):
        start_response = await async_client.post(
            "/interview/start",
            headers=auth_headers,
            json={
                "role": "Software Engineer",
                "company": "Tech Corp",
                "resume_id": test_resume_id,
                "rounds": 3,
                "tts": False
            }
        )
    
    session_id = start_response.json()["session_id"]
    
    # Then finish the interview
    with patch("app.feedback.service.generate_feedback", return_value="feedback-uuid"):
        finish_response = await async_client.post(
            "/interview/finish",
            headers=auth_headers,
            json={"session_id": session_id}
        )
        
        assert finish_response.status_code == status.HTTP_200_OK
        assert "feedback_report_id" in finish_response.json()
        assert finish_response.json()["feedback_report_id"] == "feedback-uuid"
