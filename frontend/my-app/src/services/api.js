import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const submissionAPI = {
  // Create submission
  createSubmission: (data) => 
    api.post('/submissions/form/', data),
  
  // Get all submissions
  getSubmissions: (page = 1) => 
    api.get(`/submissions/form/?page=${page}`),
  
  // Get today's submissions
  getTodaySubmissions: () => 
    api.get('/submissions/form/today/'),
  
  // Get single submission
  getSubmission: (id) => 
    api.get(`/submissions/form/${id}/`),
  
  // Delete submission
  deleteSubmission: (id) => 
    api.delete(`/submissions/form/${id}/`),
};

export const configAPI = {
  // Get WhatsApp config
  getConfig: () => 
    api.get('/submissions/config/'),
  
  // Get active config
  getActiveConfig: () => 
    api.get('/submissions/config/active_config/'),
  
  // Update config
  updateConfig: (id, data) => 
    api.put(`/submissions/config/${id}/`, data),
  
  // Create config
  createConfig: (data) => 
    api.post('/submissions/config/', data),
};

export const adminAPI = {
  // Verify admin access
  verifyAdmin: (secret) => 
    api.post('/submissions/admin-access/', { secret }),
};

export default api;
