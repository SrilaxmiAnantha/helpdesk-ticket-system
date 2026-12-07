import { test, expect } from '../../fixtures/test';
import { uniqueTitle } from '../../utils/api';
import { USERS } from '../../utils/constants';

test.describe('authentication', () => {
  test.beforeEach(async ({ loginPage }) => {
    await loginPage.goto();
  });

  test('shows an error for wrong credentials', async ({ loginPage }) => {
    await loginPage.login(USERS.customer.email, 'WrongPassword1');
    await expect(loginPage.errorMessage).toContainText('Invalid email or password');
  });

  test('deactivated seed user sees "Account is deactivated"', async ({ loginPage }) => {
    await loginPage.login('inactive@helpdesk.test', 'Customer@123');
    await expect(loginPage.errorMessage).toContainText('Account is deactivated');
  });

  test('a visitor can register and lands on the dashboard as a customer', async ({ page, navBar }) => {
    const email = `${uniqueTitle('visitor').replace(' ', '.')}@helpdesk.test`;
    await page.getByTestId('link-register').click();
    await page.getByTestId('register-name').fill('Visiting Tester');
    await page.getByTestId('register-email').fill(email);
    await page.getByTestId('register-password').fill('Secret@123');
    await page.getByTestId('register-submit').click();

    await expect(page).toHaveURL(/\/dashboard$/);
    await expect(navBar.userName).toHaveText('Visiting Tester');
    await expect(navBar.userRole).toHaveText('customer');
  });

  test('logout returns to the login page and protected pages redirect to /login', async ({
    page,
    loginPage,
    navBar,
  }) => {
    await loginPage.login(USERS.customer.email, USERS.customer.password);
    await expect(navBar.userName).toHaveText(USERS.customer.name);

    await navBar.logout();
    await expect(page).toHaveURL(/\/login$/);

    await page.goto('/tickets');
    await expect(page).toHaveURL(/\/login$/);
  });
});
