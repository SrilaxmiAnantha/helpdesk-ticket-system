import { APIRequestContext, expect } from '@playwright/test';
import { API_URL, USERS, UserKey } from './constants';

export interface Ticket {
  id: number;
  title: string;
  status: string;
  priority: string;
  assignee: { id: number; full_name: string } | null;
  comments: { id: number; body: string; is_internal: boolean }[];
}

export async function apiLogin(request: APIRequestContext, user: UserKey): Promise<string> {
  const response = await request.post(`${API_URL}/api/auth/login`, {
    data: { email: USERS[user].email, password: USERS[user].password },
  });
  expect(response.ok(), `login as ${user}`).toBeTruthy();
  const body = await response.json();
  return body.access_token;
}

export function authHeaders(token: string): Record<string, string> {
  return { Authorization: `Bearer ${token}` };
}

export async function getCategoryId(
  request: APIRequestContext,
  token: string,
  name: string,
): Promise<number> {
  const response = await request.get(`${API_URL}/api/categories`, { headers: authHeaders(token) });
  const categories: { id: number; name: string }[] = await response.json();
  const category = categories.find((item) => item.name === name);
  if (!category) throw new Error(`Category not found: ${name}`);
  return category.id;
}

export async function createTicketViaApi(
  request: APIRequestContext,
  token: string,
  data: Partial<{ title: string; description: string; category_id: number; priority: string }> = {},
): Promise<Ticket> {
  const categoryId = data.category_id ?? (await getCategoryId(request, token, 'Network'));
  const response = await request.post(`${API_URL}/api/tickets`, {
    headers: authHeaders(token),
    data: {
      title: data.title ?? uniqueTitle('API ticket'),
      description: data.description ?? 'Created by an automated test.',
      category_id: categoryId,
      priority: data.priority ?? 'medium',
    },
  });
  expect(response.status()).toBe(201);
  return response.json();
}

export function uniqueTitle(label: string): string {
  return `${label} ${Date.now()}`;
}

export async function resetDatabase(request: APIRequestContext): Promise<void> {
  const response = await request.post(`${API_URL}/api/test/reset`);
  expect(response.status()).toBe(200);
}
