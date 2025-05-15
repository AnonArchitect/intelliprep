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

/**
 * Get interview transcript content as text
 * @param {number} sessionId - Interview session ID
 * @returns {Promise<string>} - Transcript text content
 */
export const getTranscriptContent = async (sessionId) => {
  try {
    // Get transcript as blob
    const blob = await getTranscript(sessionId);
    
    // Convert blob to text
    return await blob.text();
  } catch (error) {
    console.error('Error fetching transcript content:', error);
    throw error;
  }
};

/**
 * Get interview feedback content as text
 * @param {number} sessionId - Interview session ID
 * @returns {Promise<string>} - Feedback text content
 */
export const getFeedbackContent = async (sessionId) => {
  try {
    // Get feedback as blob
    const blob = await getFeedback(sessionId);
    
    // Convert blob to text
    return await blob.text();
  } catch (error) {
    console.error('Error fetching feedback content:', error);
    throw error;
  }
};

/**
 * Generate interview report on demand
 * @param {number} sessionId - Interview session ID
 * @returns {Promise} - Generation result
 */
export const generateReport = async (sessionId) => {
  try {
    const response = await api.post(`/report/${sessionId}/generate`);
    return response.data;
  } catch (error) {
    console.error('Error generating report:', error);
    throw error;
  }
};
