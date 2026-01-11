import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const topicsAPI = {
  getAll: (params = {}) => api.get('/api/topics', { params }),
  getById: (id) => api.get(`/api/topics/${id}`),
  create: (data) => api.post('/api/topics', data),
};

export const debatesAPI = {
  getAll: (params = {}) => api.get('/api/debates', { params }),
  getById: (id) => api.get(`/api/debates/${id}`),
  create: (data) => api.post('/api/debates', data),
  start: (id) => api.post(`/api/debates/${id}/start`),
  vote: (id, data) => api.post(`/api/debates/${id}/vote`, data),
  getResults: (id) => api.get(`/api/debates/${id}/results`),
};

export const getWebSocketURL = (debateId) => {
  const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  const wsHost = import.meta.env.VITE_WS_URL || 'localhost:8000';
  return `${wsProtocol}//${wsHost}/api/debates/ws/${debateId}`;
};

export default api;
