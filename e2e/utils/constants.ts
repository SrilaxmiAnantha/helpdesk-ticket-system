export const API_PORT = 8001;
export const WEB_PORT = 5175;
export const API_URL = `http://127.0.0.1:${API_PORT}`;
export const WEB_URL = `http://localhost:${WEB_PORT}`;

export const USERS = {
  admin:    { email: 'admin@helpdesk.test',    password: 'Admin@123',    name: 'Admin User' },
  agent:    { email: 'agent1@helpdesk.test',   password: 'Agent@123',    name: 'Agent One' },
  agent2:   { email: 'agent2@helpdesk.test',   password: 'Agent@123',    name: 'Agent Two' },
  customer: { email: 'customer@helpdesk.test', password: 'Customer@123', name: 'Casey Customer' },
  customer2:{ email: 'customer2@helpdesk.test',password: 'Customer@123', name: 'Jordan Customer' },
} as const;
export type UserKey = keyof typeof USERS;

export const STORAGE_STATE = {
  admin: '.auth/admin.json',
  agent: '.auth/agent.json',
  customer: '.auth/customer.json',
} as const;

// A browser context with no cookies or localStorage, i.e. a visitor who is not logged in.
// (Contexts made with browser.newContext() otherwise inherit the test's storageState.)
export const EMPTY_SESSION = { cookies: [], origins: [] };
