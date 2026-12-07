import { Locator, Page, expect } from '@playwright/test';

export class TicketsListPage {
  readonly rows: Locator;
  readonly paginationInfo: Locator;
  readonly total: Locator;
  readonly nextButton: Locator;
  readonly prevButton: Locator;

  constructor(private readonly page: Page) {
    this.rows = page.getByTestId('ticket-row');
    this.paginationInfo = page.getByTestId('pagination-info');
    this.total = page.getByTestId('tickets-total');
    this.nextButton = page.getByTestId('pagination-next');
    this.prevButton = page.getByTestId('pagination-prev');
  }

  async goto(query = ''): Promise<void> {
    await this.page.goto(query ? `/tickets?${query}` : '/tickets');
    await this.expectLoaded();
  }

  async expectLoaded(): Promise<void> {
    await expect(this.page.getByTestId('tickets-page')).toBeVisible();
    await expect(this.page.getByTestId('loading-spinner')).toHaveCount(0);
  }

  async search(text: string): Promise<void> {
    await this.page.getByTestId('ticket-search-input').fill(text);
    await this.page.getByTestId('ticket-search-submit').click();
  }

  async filterStatus(value: string): Promise<void> {
    await this.page.getByTestId('filter-status').selectOption(value);
  }

  async filterPriority(value: string): Promise<void> {
    await this.page.getByTestId('filter-priority').selectOption(value);
  }

  async filterCategory(label: string): Promise<void> {
    await this.page.getByTestId('filter-category').selectOption({ label });
  }

  async filterAssignee(value: string): Promise<void> {
    await this.page.getByTestId('filter-assignee').selectOption(value);
  }

  async toggleOverdue(): Promise<void> {
    await this.page.getByTestId('filter-overdue').click();
  }

  async sortBy(value: string): Promise<void> {
    await this.page.getByTestId('sort-select').selectOption(value);
  }

  async clearFilters(): Promise<void> {
    await this.page.getByTestId('filter-clear').click();
  }

  rowByTitle(title: string): Locator {
    return this.rows.filter({ hasText: title });
  }

  async nextPage(): Promise<void> {
    await this.nextButton.click();
  }

  async prevPage(): Promise<void> {
    await this.prevButton.click();
  }
}
