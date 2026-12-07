import { Locator, Page } from '@playwright/test';

export interface NewTicketData {
  title: string;
  description: string;
  category?: string;
  priority?: string;
}

export class NewTicketPage {
  readonly formError: Locator;

  constructor(private readonly page: Page) {
    this.formError = page.getByTestId('ticket-form-error');
  }

  async goto(): Promise<void> {
    await this.page.goto('/tickets/new');
  }

  async fill({ title, description, category, priority }: NewTicketData): Promise<void> {
    await this.page.getByTestId('ticket-title-input').fill(title);
    await this.page.getByTestId('ticket-description-input').fill(description);
    if (category) {
      await this.page.getByTestId('ticket-category-select').selectOption({ label: category });
    }
    if (priority) {
      await this.page.getByTestId('ticket-priority-select').selectOption(priority);
    }
  }

  async submit(): Promise<void> {
    await this.page.getByTestId('ticket-submit').click();
  }

  // Fills the form, submits it and returns the id of the new ticket from the URL.
  async create(data: NewTicketData): Promise<number> {
    await this.fill(data);
    await this.submit();
    await this.page.waitForURL(/\/tickets\/\d+$/);
    return Number(this.page.url().split('/').pop());
  }
}
