import axios from 'axios';

const djangoApi = axios.create({
  // Typically port 8000 for Django
  baseURL: 'http://127.0.0.1:8000',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Attach access token to Django requests automatically
djangoApi.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access') || localStorage.getItem('access_token') || localStorage.getItem('token');
    if (token) {
      config.headers['Authorization'] = `Bearer ${token.replace(/"/g, '')}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

export default djangoApi;
