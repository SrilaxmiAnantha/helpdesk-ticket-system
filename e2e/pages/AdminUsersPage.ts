import { Locator, Page, expect } from '@playwright/test';

export class AdminUsersPage {
  constructor(private readonly page: Page) {}

  async goto(): Promise<void> {
    await this.page.goto('/admin/users');
    await expect(this.page.getByTestId('admin-users-page')).toBeVisible();
  }

  row(email: string): Locator {
    return this.page.locator(`[data-testid="user-row"][data-user-email="${email}"]`);
  }

  roleSelect(email: string): Locator {
    return this.row(email).getByTestId('user-role-select');
  }

  statusBadge(email: string): Locator {
    return this.row(email).getByTestId('user-status-badge');
  }

  activeToggle(email: string): Locator {
    return this.row(email).getByTestId('user-active-toggle');
  }

  async changeRole(email: string, role: string): Promise<void> {
    await this.roleSelect(email).selectOption(role);
  }

  async toggleActive(email: string): Promise<void> {
    await this.activeToggle(email).click();
  }
}
