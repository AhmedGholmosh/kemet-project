import axios from 'axios';

const fastApi = axios.create({
  // Typically port 8001 for FastAPI
  baseURL: 'http://127.0.0.1:8001',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Automatically attach the access_token from localStorage
fastApi.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access') || localStorage.getItem('access_token') || localStorage.getItem('token');
    if (token) {
      config.headers['Authorization'] = `Bearer ${token.replace(/"/g, '')}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Globally catch 401 Unauthorized errors to trigger a logout/redirect
fastApi.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      // Only clear storage and redirect if the request actually contained a token
      if (error.config && error.config.headers && error.config.headers['Authorization']) {
        console.warn('Unauthorized request. Token might be expired or invalid.');
        localStorage.removeItem('access');
        localStorage.removeItem('refresh');
        localStorage.removeItem('token');
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        localStorage.removeItem('user_id');

        // Prevent infinite redirect loop if already on the root page
        if (window.location.pathname !== '/') {
          window.location.href = '/';
        }
      }
    }
    return Promise.reject(error);
  }
);

export default fastApi;
