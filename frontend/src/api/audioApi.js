/**
 * Audio API service for IntelliPrep
 * Handles audio transcription using OpenAI Whisper
 */
import api from './axios';

/**
 * Transcribe audio file to text
 * @param {File} audioFile - Audio file (wav, mp3, etc.)
 * @returns {Promise} - Transcribed text
 */
export const transcribeAudio = async (audioFile) => {
  // Create form data for file upload
  const formData = new FormData();
  formData.append('file', audioFile);
  
  const response = await api.post('/audio/transcribe', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  
  return response.data;
};
