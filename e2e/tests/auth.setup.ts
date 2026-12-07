import { test as setup, expect } from '@playwright/test';
import { LoginPage } from '../pages/LoginPage';
import { STORAGE_STATE, USERS } from '../utils/constants';
import { resetDatabase } from '../utils/api';

setup('reset database', async ({ request }) => {
  await resetDatabase(request);
});

for (const role of ['customer', 'agent', 'admin'] as const) {
  setup(`authenticate as ${role}`, async ({ page }) => {
    const login = new LoginPage(page);
    await login.goto();
    await login.login(USERS[role].email, USERS[role].password);
    await expect(page.getByTestId('nav-user-name')).toHaveText(USERS[role].name);
    await page.context().storageState({ path: STORAGE_STATE[role] });
  });
}
