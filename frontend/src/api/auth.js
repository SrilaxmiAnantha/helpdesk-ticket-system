import { apiRequest } from './client.js';

export const login = (email, password) =>
  apiRequest('/auth/login', { method: 'POST', body: { email, password } });

export const register = (data) => apiRequest('/auth/register', { method: 'POST', body: data });

export const getMe = () => apiRequest('/auth/me');
