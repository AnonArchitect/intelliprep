/**
 * Resume API service for IntelliPrep
 * Handles resume upload and retrieval
 */
import api from './axios';

/**
 * Upload a resume file
 * @param {File} file - Resume file (PDF, DOCX, or TXT)
 * @returns {Promise} - Resume data with skills and experience
 */
export const uploadResume = async (file) => {
  // Create form data for file upload
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await api.post('/resume/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  
  return response.data;
};

/**
 * Get resume details by ID
 * @param {number} resumeId - Resume ID
 * @returns {Promise} - Resume details
 */
export const getResume = async (resumeId) => {
  const response = await api.get(`/resume/${resumeId}`);
  return response.data;
};

/**
 * Get all resumes for current user
 * @returns {Promise} - List of resumes
 */
export const getUserResumes = async () => {
  const response = await api.get('/resume/user');
  return response.data;
};

/**
 * Delete a resume by ID
 * @param {number} resumeId - ID of the resume to delete
 * @returns {Promise} - Empty response on success
 */
export const deleteResume = async (resumeId) => {
  await api.delete(`/resume/${resumeId}`);
  return true;
};
