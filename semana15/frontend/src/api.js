import axios from 'axios';

const api = axios.create({
  baseURL: 'http://127.0.0.1:8000/api',
  timeout: 8000,
});

api.interceptors.request.use((config) => {
  const token = sessionStorage.getItem('cafe_token');
  if (token) config.headers.Authorization = `Token ${token}`;
  return config;
});

api.interceptors.response.use((response) => response, (error) => {
  if (error.response?.status === 401) {
    sessionStorage.removeItem('cafe_token');
    window.dispatchEvent(new Event('cafe:logout'));
  }
  return Promise.reject(error);
});
export default api;
