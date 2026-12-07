import { test, expect } from '@playwright/test';
import { apiLogin, authHeaders, createTicketViaApi } from '../../utils/api';
import { API_URL } from '../../utils/constants';

const HOUR_MS = 60 * 60 * 1000;

test('customer creates a ticket with a 24 hour SLA for medium priority', async ({ request }) => {
  const token = await apiLogin(request, 'customer');
  const ticket = await createTicketViaApi(request, token, { priority: 'medium' });
  const detail = await (
    await request.get(`${API_URL}/api/tickets/${ticket.id}`, { headers: authHeaders(token) })
  ).json();

  expect(detail.status).toBe('open');
  const hours = (Date.parse(detail.due_at) - Date.parse(detail.created_at)) / HOUR_MS;
  expect(hours).toBe(24);
});

test('customer list only contains tickets requested by that customer', async ({ request }) => {
  const token = await apiLogin(request, 'customer');
  const me = await (await request.get(`${API_URL}/api/auth/me`, { headers: authHeaders(token) })).json();

  const response = await request.get(`${API_URL}/api/tickets?page_size=100`, {
    headers: authHeaders(token),
  });
  const { items } = await response.json();
  expect(items.length).toBeGreaterThan(0);
  for (const item of items) {
    expect(item.requester.id).toBe(me.id);
  }
});

test('another customer gets 404 for a ticket they cannot see', async ({ request }) => {
  const owner = await apiLogin(request, 'customer');
  const other = await apiLogin(request, 'customer2');
  const ticket = await createTicketViaApi(request, owner);

  const response = await request.get(`${API_URL}/api/tickets/${ticket.id}`, {
    headers: authHeaders(other),
  });
  expect(response.status()).toBe(404);
});

test('invalid transition open to resolved returns 400', async ({ request }) => {
  const customer = await apiLogin(request, 'customer');
  const admin = await apiLogin(request, 'admin');
  const ticket = await createTicketViaApi(request, customer);

  const response = await request.post(`${API_URL}/api/tickets/${ticket.id}/status`, {
    headers: authHeaders(admin),
    data: { status: 'resolved' },
  });
  expect(response.status()).toBe(400);
  expect((await response.json()).detail).toContain('Invalid status transition');
});

test('customer cannot start work on a ticket', async ({ request }) => {
  const customer = await apiLogin(request, 'customer');
  const ticket = await createTicketViaApi(request, customer);

  const response = await request.post(`${API_URL}/api/tickets/${ticket.id}/status`, {
    headers: authHeaders(customer),
    data: { status: 'in_progress' },
  });
  expect(response.status()).toBe(403);
});

test('agent works a ticket through assign, start and resolve', async ({ request }) => {
  const customer = await apiLogin(request, 'customer');
  const agent = await apiLogin(request, 'agent');
  const agentUser = await (await request.get(`${API_URL}/api/auth/me`, { headers: authHeaders(agent) })).json();
  const ticket = await createTicketViaApi(request, customer);
  const url = `${API_URL}/api/tickets/${ticket.id}`;

  const assigned = await (
    await request.post(`${url}/assign`, {
      headers: authHeaders(agent),
      data: { assignee_id: agentUser.id },
    })
  ).json();
  expect(assigned.assignee.id).toBe(agentUser.id);
  expect(assigned.allowed_transitions).toEqual(['in_progress']);

  const started = await (
    await request.post(`${url}/status`, { headers: authHeaders(agent), data: { status: 'in_progress' } })
  ).json();
  expect(started.status).toBe('in_progress');
  expect(started.allowed_transitions).toEqual(['resolved']);

  const resolved = await (
    await request.post(`${url}/status`, { headers: authHeaders(agent), data: { status: 'resolved' } })
  ).json();
  expect(resolved.status).toBe('resolved');
  expect(resolved.allowed_transitions).toEqual(expect.arrayContaining(['closed', 'open']));
});

test('filters priority=urgent and overdue=true combine', async ({ request }) => {
  const agent = await apiLogin(request, 'agent');
  const response = await request.get(
    `${API_URL}/api/tickets?priority=urgent&overdue=true&page_size=100`,
    { headers: authHeaders(agent) },
  );
  expect(response.status()).toBe(200);
  const { items } = await response.json();
  expect(items.length).toBeGreaterThan(0);
  for (const item of items) {
    expect(item.priority).toBe('urgent');
    expect(item.is_overdue).toBe(true);
  }
});
