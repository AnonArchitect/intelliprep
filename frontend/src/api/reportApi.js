/**
 * Report API service for IntelliPrep
 * Handles interview report retrieval
 */
import api from './axios';

/**
 * Get interview transcript as downloadable file
 * @param {number} sessionId - Interview session ID
 * @returns {Promise} - Blob for file download
 */
export const getTranscript = async (sessionId) => {
  const response = await api.get(`/report/${sessionId}/transcript`, {
    responseType: 'blob',
  });
  
  return response.data;
};

/**
 * Get interview feedback as downloadable file
 * @param {number} sessionId - Interview session ID
 * @returns {Promise} - Blob for file download
 */
export const getFeedback = async (sessionId) => {
  const response = await api.get(`/report/${sessionId}/feedback`, {
    responseType: 'blob',
  });
  
  return response.data;
};
