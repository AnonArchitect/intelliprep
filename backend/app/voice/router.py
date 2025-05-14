"""
Voice router for IntelliPrep.
Handles audio transcription endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.models import User
from .service import transcribe_wav
from ..auth.service import get_current_user

router = APIRouter()

@router.post("/transcribe")
async def transcribe_audio(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Transcribe audio file to text
    
    Args:
        file: Audio file (wav/mp3)
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Transcribed text
    """
    # Validate file type
    allowed_extensions = [".wav", ".mp3", ".m4a", ".mp4", ".webm", ".ogg"]
    file_ext = "." + file.filename.split(".")[-1].lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not supported. Allowed types: {', '.join(allowed_extensions)}"
        )
    
    # Transcribe audio
    text = await transcribe_wav(file)
    
    return {"text": text}
