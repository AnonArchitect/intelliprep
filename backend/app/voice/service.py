"""
Voice transcription service for IntelliPrep.
Handles audio transcription using OpenAI Whisper.
"""
import os
import uuid
import tempfile
from fastapi import UploadFile
import whisper
import asyncio
from concurrent.futures import ThreadPoolExecutor
import openai

from ..config import settings

# Initialize Whisper model (local version)
# Use a smaller model for faster processing on CPU
# Options: "tiny", "base", "small", "medium", "large"
model = None
_executor = ThreadPoolExecutor(max_workers=1)

def get_whisper_model():
    """
    Lazy-load the Whisper model
    
    Returns:
        Loaded Whisper model
    """
    global model
    if model is None:
        # Use a smaller model for CPU-only machines
        model_size = os.getenv("WHISPER_MODEL_SIZE", "base.en")
        model = whisper.load_model(model_size)
    return model

async def transcribe_audio_local(file_path: str) -> str:
    """
    Transcribe audio using local Whisper model
    
    Args:
        file_path: Path to audio file
        
    Returns:
        Transcribed text
    """
    loop = asyncio.get_event_loop()
    model = get_whisper_model()
    
    # Run transcription in a thread pool to avoid blocking
    result = await loop.run_in_executor(
        _executor,
        lambda: model.transcribe(file_path)
    )
    
    return result["text"]

async def transcribe_audio_cloud(file_path: str) -> str:
    """
    Transcribe audio using OpenAI Whisper API
    
    Args:
        file_path: Path to audio file
        
    Returns:
        Transcribed text
    """
    try:
        with open(file_path, "rb") as audio_file:
            response = await openai.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file
            )
        return response.text
    except Exception as e:
        print(f"Error transcribing audio with OpenAI API: {e}")
        # Fall back to local model if API fails
        return await transcribe_audio_local(file_path)

async def save_upload_audio(upload_file: UploadFile) -> str:
    """
    Save uploaded audio file and return path
    
    Args:
        upload_file: Uploaded audio file
        
    Returns:
        Path to saved file
    """
    # Generate unique filename
    file_extension = os.path.splitext(upload_file.filename)[1].lower()
    if not file_extension:
        file_extension = ".wav"  # Default extension
    
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(settings.AUDIO_DIR, unique_filename)
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    
    # Save file
    with open(file_path, "wb") as buffer:
        content = await upload_file.read()
        buffer.write(content)
    
    return file_path

async def transcribe_wav(file: UploadFile) -> str:
    """
    Transcribe uploaded audio file
    
    Args:
        file: Uploaded audio file
        
    Returns:
        Transcribed text
    """
    # Save uploaded file
    file_path = await save_upload_audio(file)
    
    # Use cloud API if API key is available, otherwise use local model
    if settings.OPENAI_API_KEY:
        result = await transcribe_audio_cloud(file_path)
    else:
        result = await transcribe_audio_local(file_path)
    
    return result
