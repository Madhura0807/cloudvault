import axios from 'axios';

const API_BASE_URL = '/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  register: (data: { name: string; email: string; password: string }) =>
    api.post('/auth/register', data),
  
  login: (data: { email: string; password: string }) =>
    api.post('/auth/login', data),
  
  me: () => api.get('/auth/me'),
};

export const filesAPI = {
  upload: (file: File, folderId?: number) => {
    const formData = new FormData();
    formData.append('file', file);
    if (folderId) formData.append('folder_id', folderId.toString());
    return api.post('/files/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  
  getFiles: (params?: { folder_id?: number; search?: string; sort_by?: string; sort_order?: string }) =>
    api.get('/files', { params }),
  
  getFile: (id: number) => api.get(`/files/${id}`),
  
  downloadFile: (id: number) => api.get(`/files/${id}/download`, { responseType: 'blob' }),
  
  updateFile: (id: number, data: { original_filename?: string }) =>
    api.patch(`/files/${id}`, data),
  
  deleteFile: (id: number) => api.delete(`/files/${id}`),
};

export const foldersAPI = {
  create: (data: { name: string; parent_folder_id?: number }) =>
    api.post('/folders', data),
  
  getFolders: (params?: { parent_folder_id?: number }) =>
    api.get('/folders', { params }),
  
  getFolder: (id: number) => api.get(`/folders/${id}`),
  
  updateFolder: (id: number, data: { name?: string }) =>
    api.patch(`/folders/${id}`, data),
  
  deleteFolder: (id: number) => api.delete(`/folders/${id}`),
};

export const dashboardAPI = {
  getStats: () => api.get('/dashboard/stats'),
};

export default api;
