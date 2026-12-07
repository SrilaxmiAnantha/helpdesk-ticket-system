import { test, expect } from '../../fixtures/test';
import { LoginPage } from '../../pages/LoginPage';
import { uniqueTitle } from '../../utils/api';
import { API_URL, EMPTY_SESSION, STORAGE_STATE, USERS } from '../../utils/constants';
import { APIRequestContext } from '@playwright/test';

const PASSWORD = 'Secret@123';

// Registers a brand new customer through the API and returns the email.
async function registerUser(request: APIRequestContext): Promise<string> {
  const email = `${uniqueTitle('new.user').replace(' ', '.')}@helpdesk.test`;
  const response = await request.post(`${API_URL}/api/auth/register`, {
    data: { email, full_name: 'Temp Tester', password: PASSWORD },
  });
  expect(response.status()).toBe(201);
  return email;
}

test.describe('admin user management', () => {
  test.use({ storageState: STORAGE_STATE.admin });

  test('admin promotes a newly registered user to agent', async ({ request, page, adminUsersPage }) => {
    const email = await registerUser(request);
    await adminUsersPage.goto();
    await adminUsersPage.changeRole(email, 'agent');
    await expect(adminUsersPage.roleSelect(email)).toHaveValue('agent');

    await page.reload();
    await expect(adminUsersPage.roleSelect(email)).toHaveValue('agent');
  });

  test('admin deactivates and reactivates a user', async ({ browser, request, adminUsersPage }) => {
    const email = await registerUser(request);
    await adminUsersPage.goto();
    await expect(adminUsersPage.statusBadge(email)).toHaveText('Active');

    await adminUsersPage.toggleActive(email);
    await expect(adminUsersPage.statusBadge(email)).toHaveText('Inactive');

    const context = await browser.newContext({ storageState: EMPTY_SESSION });
    try {
      const loginPage = new LoginPage(await context.newPage());
      await loginPage.goto();
      await loginPage.login(email, PASSWORD);
      await expect(loginPage.errorMessage).toContainText('Account is deactivated');
    } finally {
      await context.close();
    }

    await adminUsersPage.toggleActive(email);
    await expect(adminUsersPage.statusBadge(email)).toHaveText('Active');
  });

  test('admin own row controls are disabled', async ({ adminUsersPage }) => {
    await adminUsersPage.goto();
    await expect(adminUsersPage.roleSelect(USERS.admin.email)).toBeDisabled();
    await expect(adminUsersPage.activeToggle(USERS.admin.email)).toBeDisabled();
  });

  test('admin adds a category that appears in the new ticket form', async ({ page, newTicketPage }) => {
    const name = uniqueTitle('Category');
    await page.goto('/admin/categories');
    await page.getByTestId('category-name-input').fill(name);
    await page.getByTestId('category-description-input').fill('Added by an e2e test');
    await page.getByTestId('category-add-button').click();
    await expect(page.locator(`[data-testid="category-row"][data-category-name="${name}"]`)).toBeVisible();

    await newTicketPage.goto();
    await expect(page.getByTestId('ticket-category-select').locator('option', { hasText: name })).toHaveCount(1);
  });
});

for (const role of ['customer', 'agent'] as const) {
  test.describe(`admin pages as ${role}`, () => {
    test.use({ storageState: STORAGE_STATE[role] });

    test(`${role} is redirected to the dashboard and sees no admin links`, async ({ page, navBar }) => {
      await page.goto('/admin/users');
      await expect(page).toHaveURL(/\/dashboard$/);
      await expect(navBar.adminUsersLink).toHaveCount(0);
      await expect(navBar.adminCategoriesLink).toHaveCount(0);
    });
  });
}
