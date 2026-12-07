import { apiRequest } from './client.js';

export const listUsers = (params) => apiRequest('/users', { params });

export const listAssignees = () => apiRequest('/users/assignees');

export const updateUser = (id, data) => apiRequest(`/users/${id}`, { method: 'PATCH', body: data });
