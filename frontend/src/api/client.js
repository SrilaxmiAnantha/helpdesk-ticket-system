const TOKEN_KEY = 'helpdesk_token';
const BASE_URL = import.meta.env.VITE_API_BASE_URL || '';

export const tokenStorage = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (token) => localStorage.setItem(TOKEN_KEY, token),
  clear: () => localStorage.removeItem(TOKEN_KEY),
};

export class ApiError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

function errorMessage(data, status) {
  if (typeof data?.detail === 'string') return data.detail;
  if (Array.isArray(data?.detail) && data.detail.length) return data.detail[0].msg;
  return `Request failed (${status})`;
}

export async function apiRequest(path, { method = 'GET', body, params } = {}) {
  const url = new URL(`${BASE_URL}/api${path}`, window.location.origin);
  Object.entries(params ?? {}).forEach(([key, value]) => {
    if (value !== '' && value !== null && value !== undefined) {
      url.searchParams.set(key, value);
    }
  });

  const headers = {};
  if (body !== undefined) headers['Content-Type'] = 'application/json';
  const token = tokenStorage.get();
  if (token) headers.Authorization = `Bearer ${token}`;

  const response = await fetch(url, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  if (response.status === 204) return null;

  const data = await response.json().catch(() => null);

  // An expired or invalid token: forget it and tell the auth context.
  if (response.status === 401 && token) {
    tokenStorage.clear();
    window.dispatchEvent(new Event('auth:logout'));
  }
  if (!response.ok) throw new ApiError(response.status, errorMessage(data, response.status));
  return data;
}
