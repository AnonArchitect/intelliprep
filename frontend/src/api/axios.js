/**
 * Axios instance configuration for IntelliPrep API
 * Sets up base URL, interceptors, and authentication headers
 */
import axios from 'axios';

// Create axios instance with base URL
const api = axios.create({
  // Use relative URL when in development to leverage Vite's proxy
  // This ensures the request works regardless of what port the frontend is running on
  baseURL: '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add request interceptor for authentication
api.interceptors.request.use(
  (config) => {
    // Get token from localStorage
    const token = JSON.parse(localStorage.getItem('intelliprep-auth'))?.state?.token;
    
    // If token exists, add to headers
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    
    return config;
  },
  (error) => Promise.reject(error)
);

// Add response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    // Handle 401 Unauthorized errors
    if (error.response && error.response.status === 401) {
      // Clear localStorage and redirect to login
      localStorage.removeItem('intelliprep-auth');
      window.location.href = '/login';
    }
    
    return Promise.reject(error);
  }
);

export default api;
