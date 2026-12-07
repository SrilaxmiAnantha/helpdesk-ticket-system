import { test, expect } from '../../fixtures/test';
import { apiLogin, authHeaders } from '../../utils/api';
import { API_URL, STORAGE_STATE, WEB_URL } from '../../utils/constants';

test.describe('ticket filters (agent, seed data)', () => {
  test.use({ storageState: STORAGE_STATE.agent });

  test.beforeEach(async ({ ticketsPage }) => {
    await ticketsPage.goto();
  });

  test('filter by priority urgent', async ({ page, ticketsPage }) => {
    await ticketsPage.filterPriority('urgent');
    await expect(page).toHaveURL(/priority=urgent/);
    await expect(ticketsPage.rows.first()).toBeVisible();

    // No row may carry another priority (retries until the filtered list has loaded).
    await expect(
      page.locator('[data-testid="ticket-row-priority"]:not([data-priority="urgent"])'),
    ).toHaveCount(0);
  });

  test('filter by status in progress', async ({ page, ticketsPage }) => {
    await ticketsPage.filterStatus('in_progress');
    await expect(page).toHaveURL(/status=in_progress/);
    await expect(ticketsPage.rows.first()).toBeVisible();

    await expect(
      page.locator('[data-testid="ticket-row-status"]:not([data-status="in_progress"])'),
    ).toHaveCount(0);
  });

  test('overdue only shows overdue tickets', async ({ page, ticketsPage }) => {
    await ticketsPage.toggleOverdue();
    await expect(page).toHaveURL(/overdue=true/);

    await expect(ticketsPage.rows.first()).toBeVisible();
    await expect(
      ticketsPage.rows.filter({ hasNot: page.getByTestId('ticket-row-overdue') }),
    ).toHaveCount(0);
  });

  test('search for VPN matches titles', async ({ page, ticketsPage }) => {
    await ticketsPage.search('VPN');
    await expect(page).toHaveURL(/q=VPN/);

    await expect(ticketsPage.rows.first()).toBeVisible();
    await expect(
      ticketsPage.rows.filter({
        hasNot: page.getByTestId('ticket-row-title').filter({ hasText: /vpn/i }),
      }),
    ).toHaveCount(0);
  });

  test('assignee Unassigned shows only unassigned tickets', async ({ page, ticketsPage }) => {
    await ticketsPage.filterAssignee('unassigned');
    await expect(page).toHaveURL(/assignee=unassigned/);
    await expect(ticketsPage.rows.first()).toBeVisible();

    await expect(
      ticketsPage.rows.filter({
        hasNot: page.getByTestId('ticket-row-assignee').filter({ hasText: /^Unassigned$/ }),
      }),
    ).toHaveCount(0);
  });

  test('sorting by priority puts urgent tickets first', async ({ page, ticketsPage }) => {
    await ticketsPage.sortBy('-priority');
    await expect(page).toHaveURL(/sort=-priority/);
    await expect(
      ticketsPage.rows.first().getByTestId('ticket-row-priority'),
    ).toHaveAttribute('data-priority', 'urgent');
  });

  test('pagination moves between pages', async ({ ticketsPage }) => {
    await expect(ticketsPage.paginationInfo).toHaveText(/^Page 1 of \d+$/);
    await expect(ticketsPage.prevButton).toBeDisabled();

    const pageCount = (await ticketsPage.paginationInfo.innerText()).split(' of ')[1];
    await ticketsPage.nextPage();
    await expect(ticketsPage.paginationInfo).toHaveText(`Page 2 of ${pageCount}`);
    await expect(ticketsPage.prevButton).toBeEnabled();

    await ticketsPage.prevPage();
    await expect(ticketsPage.paginationInfo).toHaveText(`Page 1 of ${pageCount}`);
  });

  test('clear filters resets the URL and the total', async ({ page, ticketsPage }) => {
    const originalTotal = await ticketsPage.total.innerText();

    await ticketsPage.filterPriority('urgent');
    await expect(page).toHaveURL(/priority=urgent/);
    await expect(ticketsPage.total).not.toHaveText(originalTotal);

    await ticketsPage.clearFilters();
    await expect(page).toHaveURL(`${WEB_URL}/tickets`);
    await expect(ticketsPage.total).toHaveText(originalTotal);
  });
});

test.describe('ticket filters (customer)', () => {
  test.use({ storageState: STORAGE_STATE.customer });

  test('customer sees only their own tickets', async ({ request, ticketsPage }) => {
    const token = await apiLogin(request, 'customer');
    const response = await request.get(`${API_URL}/api/tickets?page_size=1`, {
      headers: authHeaders(token),
    });
    const { total } = await response.json();

    await ticketsPage.goto();
    await expect(ticketsPage.total).toHaveText(`${total} tickets`);
  });
});
