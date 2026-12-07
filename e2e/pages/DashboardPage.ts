import { Locator, Page, expect } from '@playwright/test';

export type StatName = 'total' | 'open' | 'in-progress' | 'resolved' | 'closed' | 'overdue';

export class DashboardPage {
  readonly myQueueRows: Locator;
  readonly createdPerDayChart: Locator;
  readonly byPriorityChart: Locator;

  constructor(private readonly page: Page) {
    this.myQueueRows = page.getByTestId('my-queue-row');
    this.createdPerDayChart = page.getByTestId('chart-created-per-day');
    this.byPriorityChart = page.getByTestId('chart-by-priority');
  }

  async goto(): Promise<void> {
    await this.page.goto('/dashboard');
  }

  stat(name: StatName): Locator {
    return this.page.getByTestId(`stat-${name}`);
  }

  async expectLoaded(): Promise<void> {
    await expect(this.page.getByTestId('dashboard-page')).toBeVisible();
    await expect(this.stat('total')).toBeVisible();
  }
}
