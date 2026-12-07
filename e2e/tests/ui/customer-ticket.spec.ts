import { test, expect } from '../../fixtures/test';
import { uniqueTitle } from '../../utils/api';
import { STORAGE_STATE } from '../../utils/constants';

test.use({ storageState: STORAGE_STATE.customer });

test.describe('customer raising tickets', () => {
  test('customer raises a ticket and sees its details', async ({ newTicketPage, ticketPage, page }) => {
    const title = uniqueTitle('VPN drops every hour');
    await newTicketPage.goto();
    await newTicketPage.create({
      title,
      description: 'The VPN disconnects roughly once an hour.',
      category: 'Network',
      priority: 'high',
    });

    await expect(page.getByTestId('ticket-title')).toHaveText(title);
    await expect(ticketPage.status).toHaveAttribute('data-status', 'open');
    await expect(page.getByTestId('ticket-priority')).toHaveAttribute('data-priority', 'high');
    await expect(ticketPage.assignee).toHaveText('Unassigned');
  });

  test('new ticket appears at the top of the ticket list with status Open', async ({
    newTicketPage,
    ticketsPage,
  }) => {
    const title = uniqueTitle('Monitor flickers');
    await newTicketPage.goto();
    await newTicketPage.create({
      title,
      description: 'The external monitor flickers.',
      category: 'Hardware',
    });

    await ticketsPage.goto();
    const firstRow = ticketsPage.rows.first();
    await expect(firstRow).toContainText(title);
    await expect(firstRow.getByTestId('ticket-row-status')).toHaveAttribute('data-status', 'open');
  });

  test('submitting without a category shows a validation error', async ({ newTicketPage, page }) => {
    await newTicketPage.goto();
    await newTicketPage.fill({ title: uniqueTitle('No category'), description: 'Missing category.' });
    await newTicketPage.submit();

    await expect(newTicketPage.formError).toBeVisible();
    await expect(page).toHaveURL(/\/tickets\/new$/);
  });

  test('customer does not see the staff panel, assignee filter or admin links', async ({
    page,
    ticketsPage,
    ticketPage,
    navBar,
  }) => {
    await ticketsPage.goto();
    await expect(page.getByTestId('filter-assignee')).toHaveCount(0);
    await expect(navBar.adminUsersLink).toHaveCount(0);
    await expect(navBar.adminCategoriesLink).toHaveCount(0);

    await ticketsPage.rows.first().getByTestId('ticket-row-title').click();
    await expect(page.getByTestId('ticket-detail')).toBeVisible();
    await expect(page.getByTestId('staff-panel')).toHaveCount(0);
    await expect(ticketPage.status).toBeVisible();
  });
});
