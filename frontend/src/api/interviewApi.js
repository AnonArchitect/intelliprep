/**
 * Interview API service for IntelliPrep
 * Handles interview session management, questions, and answers
 */
import api from './axios';

/**
 * Start a new interview session
 * @param {Object} interviewData - Interview configuration
 * @param {string} interviewData.role - Job role
 * @param {string} interviewData.company - Company name
 * @param {number} interviewData.resume_id - Resume ID
 * @param {number} interviewData.rounds - Number of interview rounds (default: 5)
 * @param {boolean} interviewData.tts - Enable text-to-speech (default: false)
 * @returns {Promise} - Session ID and first question
 */
export const startInterview = async (interviewData) => {
  const response = await api.post('/interview/start', interviewData);
  return response.data;
};

/**
 * Submit an answer and get the next question
 * @param {Object} answerData - Answer data
 * @param {number} answerData.session_id - Interview session ID
 * @param {string} [answerData.answer_text] - Text answer
 * @param {string} [answerData.answer_audio] - Audio file path or base64
 * @returns {Promise} - Next question or completion status
 */
export const submitAnswer = async (answerData) => {
  const response = await api.post('/interview/answer', answerData);
  return response.data;
};

/**
 * Finish an interview and generate feedback
 * @param {number} sessionId - Interview session ID
 * @returns {Promise} - Feedback report ID
 */
export const finishInterview = async (sessionId) => {
  const response = await api.post('/interview/finish', { session_id: sessionId });
  return response.data;
};

/**
 * Get all interview sessions for current user
 * @returns {Promise} - List of interview sessions
 */
export const getUserInterviews = async () => {
  // This endpoint would need to be added to the backend
  const response = await api.get('/interview/user');
  return response.data;
};

/**
 * Get interview session details by ID
 * @param {number} sessionId - Interview session ID
 * @returns {Promise} - Session details including rounds, role, company, etc.
 */
export const getInterviewSession = async (sessionId) => {
  const response = await api.get(`/interview/${sessionId}`);
  return response.data;
};
