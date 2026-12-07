import { apiRequest } from './client.js';

export const listCategories = () => apiRequest('/categories');

export const createCategory = (data) => apiRequest('/categories', { method: 'POST', body: data });

export const updateCategory = (id, data) =>
  apiRequest(`/categories/${id}`, { method: 'PATCH', body: data });

export const deleteCategory = (id) => apiRequest(`/categories/${id}`, { method: 'DELETE' });
