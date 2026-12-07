import { test, expect } from '../../fixtures/test';
import { apiLogin, authHeaders } from '../../utils/api';
import { API_URL, STORAGE_STATE } from '../../utils/constants';

test.describe('dashboard as agent', () => {
  test.use({ storageState: STORAGE_STATE.agent });

  test('shows stat cards, both charts and my queue', async ({ dashboardPage }) => {
    await dashboardPage.goto();
    await dashboardPage.expectLoaded();

    for (const name of ['total', 'open', 'in-progress', 'resolved', 'closed', 'overdue'] as const) {
      await expect(dashboardPage.stat(name)).toHaveText(/^\d+$/);
    }
    await expect(dashboardPage.createdPerDayChart.locator('.recharts-surface')).toBeVisible();
    await expect(dashboardPage.byPriorityChart.locator('.recharts-surface')).toBeVisible();
    expect(await dashboardPage.myQueueRows.count()).toBeGreaterThan(0);
  });
});

test.describe('dashboard as customer', () => {
  test.use({ storageState: STORAGE_STATE.customer });

  test('has no queue and counts only the customer own tickets', async ({
    page,
    request,
    dashboardPage,
  }) => {
    const token = await apiLogin(request, 'customer');
    const response = await request.get(`${API_URL}/api/tickets?page_size=1`, {
      headers: authHeaders(token),
    });
    const { total } = await response.json();

    await dashboardPage.goto();
    await dashboardPage.expectLoaded();
    await expect(page.getByTestId('my-queue')).toHaveCount(0);
    await expect(dashboardPage.stat('total')).toHaveText(String(total));
  });
});
