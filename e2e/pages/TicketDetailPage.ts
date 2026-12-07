import { Locator, Page, expect } from '@playwright/test';

export class TicketDetailPage {
  readonly status: Locator;
  readonly assignee: Locator;
  readonly comments: Locator;
  readonly internalComments: Locator;
  readonly activityItems: Locator;
  readonly commentForm: Locator;

  constructor(private readonly page: Page) {
    this.status = page.getByTestId('ticket-status');
    this.assignee = page.getByTestId('ticket-assignee');
    this.comments = page.getByTestId('comment-item');
    this.internalComments = page.locator('[data-testid="comment-item"][data-internal="true"]');
    this.activityItems = page.getByTestId('activity-item');
    this.commentForm = page.getByTestId('comment-form');
  }

  async goto(id: number): Promise<void> {
    await this.page.goto(`/tickets/${id}`);
    await expect(this.page.getByTestId('ticket-detail')).toBeVisible();
  }

  async assignToMe(): Promise<void> {
    await this.page.getByTestId('assign-to-me-button').click();
  }

  async startWork(): Promise<void> {
    await this.page.getByTestId('status-action-start').click();
  }

  async resolve(): Promise<void> {
    await this.page.getByTestId('status-action-resolve').click();
  }

  async close(): Promise<void> {
    await this.page.getByTestId('status-action-close').click();
  }

  async reopen(): Promise<void> {
    await this.page.getByTestId('status-action-reopen').click();
  }

  async addComment(text: string, { internal = false } = {}): Promise<void> {
    await this.page.getByTestId('comment-input').fill(text);
    if (internal) {
      await this.page.getByTestId('comment-internal-checkbox').check();
    }
    await this.page.getByTestId('comment-submit').click();
  }

  commentByText(text: string): Locator {
    return this.comments.filter({ hasText: text });
  }
}
