import { test as base } from '@playwright/test';
import { AdminUsersPage } from '../pages/AdminUsersPage';
import { DashboardPage } from '../pages/DashboardPage';
import { LoginPage } from '../pages/LoginPage';
import { NavBar } from '../pages/NavBar';
import { NewTicketPage } from '../pages/NewTicketPage';
import { TicketDetailPage } from '../pages/TicketDetailPage';
import { TicketsListPage } from '../pages/TicketsListPage';

type Pages = {
  loginPage: LoginPage;
  navBar: NavBar;
  dashboardPage: DashboardPage;
  ticketsPage: TicketsListPage;
  newTicketPage: NewTicketPage;
  ticketPage: TicketDetailPage;
  adminUsersPage: AdminUsersPage;
};

export const test = base.extend<Pages>({
  loginPage: async ({ page }, use) => use(new LoginPage(page)),
  navBar: async ({ page }, use) => use(new NavBar(page)),
  dashboardPage: async ({ page }, use) => use(new DashboardPage(page)),
  ticketsPage: async ({ page }, use) => use(new TicketsListPage(page)),
  newTicketPage: async ({ page }, use) => use(new NewTicketPage(page)),
  ticketPage: async ({ page }, use) => use(new TicketDetailPage(page)),
  adminUsersPage: async ({ page }, use) => use(new AdminUsersPage(page)),
});

export { expect } from '@playwright/test';
