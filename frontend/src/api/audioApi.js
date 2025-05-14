/**
 * Audio API service for IntelliPrep
 * Handles audio transcription using OpenAI Whisper
 */
import api from './axios';

/**
 * Transcribe audio file to text
 * @param {File|FormData} audioInput - Audio file (wav, mp3, etc.) or FormData with file already appended
 * @returns {Promise} - Transcribed text
 */
export const transcribeAudio = async (audioInput) => {
  // Create form data for file upload if not already FormData
  let formData;
  if (audioInput instanceof FormData) {
    formData = audioInput;
  } else {
    formData = new FormData();
    formData.append('file', audioInput);
  }
  
  const response = await api.post('/audio/transcribe', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  
  return response.data;
};
