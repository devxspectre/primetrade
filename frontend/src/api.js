import axios from 'axios';

const API_URL = 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_URL,
  headers: { 'Content-Type': 'application/json' }
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  registerAdmin: (data) => api.post('/auth/register-admin', data),
  login: (credentials) => api.post('/auth/login', 
    new URLSearchParams(credentials).toString(),
    { headers: { 'Content-Type': 'application/x-www-form-urlencoded' } }
  ),
  getMe: () => api.get('/auth/me'),
};

export const taskAPI = {
  list: () => api.get('/tasks/'),
  get: (id) => api.get(`/tasks/${id}`),
  complete: (id) => api.patch(`/tasks/${id}/complete`),
};

export const adminAPI = {
  createTask: (data) => api.post('/admin/tasks', data),
  listTasks: () => api.get('/admin/tasks'),
  updateTask: (id, data) => api.put(`/admin/tasks/${id}`, data),
  deleteTask: (id) => api.delete(`/admin/tasks/${id}`),
  listUsers: () => api.get('/admin/users'),
  deleteUser: (id) => api.delete(`/admin/users/${id}`),
};

export default api;