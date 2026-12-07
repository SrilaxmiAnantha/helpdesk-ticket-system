import { Locator, Page } from '@playwright/test';

export class NavBar {
  readonly userName: Locator;
  readonly userRole: Locator;
  readonly adminUsersLink: Locator;
  readonly adminCategoriesLink: Locator;

  constructor(private readonly page: Page) {
    this.userName = page.getByTestId('nav-user-name');
    this.userRole = page.getByTestId('nav-user-role');
    this.adminUsersLink = page.getByTestId('nav-link-admin-users');
    this.adminCategoriesLink = page.getByTestId('nav-link-admin-categories');
  }

  async logout(): Promise<void> {
    await this.page.getByTestId('logout-button').click();
  }

  async goToTickets(): Promise<void> {
    await this.page.getByTestId('nav-link-tickets').click();
  }

  async goToNewTicket(): Promise<void> {
    await this.page.getByTestId('nav-link-new-ticket').click();
  }

  async goToDashboard(): Promise<void> {
    await this.page.getByTestId('nav-link-dashboard').click();
  }
}
