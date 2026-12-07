import { test, expect } from '@playwright/test';
import { apiLogin, authHeaders, createTicketViaApi } from '../../utils/api';
import { API_URL } from '../../utils/constants';

test('internal note is hidden from the customer and visible to the agent', async ({ request }) => {
  const customer = await apiLogin(request, 'customer');
  const agent = await apiLogin(request, 'agent');
  const ticket = await createTicketViaApi(request, customer);
  const url = `${API_URL}/api/tickets/${ticket.id}`;

  const create = await request.post(`${url}/comments`, {
    headers: authHeaders(agent),
    data: { body: 'Private agent note', is_internal: true },
  });
  expect(create.status()).toBe(201);

  const asCustomer = await (await request.get(url, { headers: authHeaders(customer) })).json();
  expect(asCustomer.comments).toHaveLength(0);

  const asAgent = await (await request.get(url, { headers: authHeaders(agent) })).json();
  expect(asAgent.comments.map((comment: { body: string }) => comment.body)).toContain('Private agent note');
});

test('customer posting an internal note gets 403', async ({ request }) => {
  const customer = await apiLogin(request, 'customer');
  const ticket = await createTicketViaApi(request, customer);

  const response = await request.post(`${API_URL}/api/tickets/${ticket.id}/comments`, {
    headers: authHeaders(customer),
    data: { body: 'Sneaky note', is_internal: true },
  });
  expect(response.status()).toBe(403);
});

test('commenting on a closed ticket returns 400', async ({ request }) => {
  const customer = await apiLogin(request, 'customer');
  const admin = await apiLogin(request, 'admin');
  const adminUser = await (await request.get(`${API_URL}/api/auth/me`, { headers: authHeaders(admin) })).json();
  const ticket = await createTicketViaApi(request, customer);
  const url = `${API_URL}/api/tickets/${ticket.id}`;

  await request.post(`${url}/assign`, { headers: authHeaders(admin), data: { assignee_id: adminUser.id } });
  for (const status of ['in_progress', 'resolved', 'closed']) {
    const response = await request.post(`${url}/status`, {
      headers: authHeaders(admin),
      data: { status },
    });
    expect(response.status()).toBe(200);
  }

  const response = await request.post(`${url}/comments`, {
    headers: authHeaders(customer),
    data: { body: 'Too late', is_internal: false },
  });
  expect(response.status()).toBe(400);
});
