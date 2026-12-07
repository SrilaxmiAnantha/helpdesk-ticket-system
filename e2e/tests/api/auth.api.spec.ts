import { test, expect } from '@playwright/test';
import { uniqueTitle } from '../../utils/api';
import { API_URL, USERS } from '../../utils/constants';

for (const key of ['admin', 'agent', 'customer'] as const) {
  test(`login returns a token and the ${key} role`, async ({ request }) => {
    const response = await request.post(`${API_URL}/api/auth/login`, {
      data: { email: USERS[key].email, password: USERS[key].password },
    });
    expect(response.status()).toBe(200);
    const body = await response.json();
    expect(body.access_token).toBeTruthy();
    expect(body.user.role).toBe(key);
  });
}

test('wrong password returns 401 with a detail message', async ({ request }) => {
  const response = await request.post(`${API_URL}/api/auth/login`, {
    data: { email: USERS.customer.email, password: 'not-the-password' },
  });
  expect(response.status()).toBe(401);
  expect((await response.json()).detail).toBe('Invalid email or password');
});

test('/api/auth/me without a token returns 401', async ({ request }) => {
  const response = await request.get(`${API_URL}/api/auth/me`);
  expect(response.status()).toBe(401);
});

test('register ignores a role field and creates a customer', async ({ request }) => {
  const response = await request.post(`${API_URL}/api/auth/register`, {
    data: {
      email: `${uniqueTitle('sneaky').replace(' ', '.')}@helpdesk.test`,
      full_name: 'Sneaky Tester',
      password: 'Secret@123',
      role: 'admin',
    },
  });
  expect(response.status()).toBe(201);
  expect((await response.json()).role).toBe('customer');
});
