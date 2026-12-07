import { apiRequest } from './client.js';

export const listTickets = (params) => apiRequest('/tickets', { params });

export const getTicket = (id) => apiRequest(`/tickets/${id}`);

export const createTicket = (data) => apiRequest('/tickets', { method: 'POST', body: data });

export const updateTicket = (id, data) =>
  apiRequest(`/tickets/${id}`, { method: 'PATCH', body: data });

export const changeStatus = (id, status) =>
  apiRequest(`/tickets/${id}/status`, { method: 'POST', body: { status } });

export const assignTicket = (id, assigneeId) =>
  apiRequest(`/tickets/${id}/assign`, { method: 'POST', body: { assignee_id: assigneeId } });

export const addComment = (id, body, isInternal) =>
  apiRequest(`/tickets/${id}/comments`, {
    method: 'POST',
    body: { body, is_internal: isInternal },
  });
