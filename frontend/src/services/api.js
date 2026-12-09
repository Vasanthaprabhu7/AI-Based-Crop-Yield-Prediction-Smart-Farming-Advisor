import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  timeout: 30000,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('sf_access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original?._retry) {
      const refresh = localStorage.getItem('sf_refresh_token');
      if (refresh) {
        original._retry = true;
        try {
          const res = await axios.post('/api/v1/auth/refresh', { refresh_token: refresh });
          localStorage.setItem('sf_access_token', res.data.access_token);
          localStorage.setItem('sf_refresh_token', res.data.refresh_token);
          original.headers.Authorization = `Bearer ${res.data.access_token}`;
          return api(original);
        } catch {
          localStorage.removeItem('sf_access_token');
          localStorage.removeItem('sf_refresh_token');
          localStorage.removeItem('sf_user');
        }
      }
    }
    return Promise.reject(error);
  }
);

export default api;
