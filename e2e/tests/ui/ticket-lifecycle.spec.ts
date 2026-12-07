import { test, expect } from '../../fixtures/test';
import { LoginPage } from '../../pages/LoginPage';
import { TicketDetailPage } from '../../pages/TicketDetailPage';
import { uniqueTitle } from '../../utils/api';
import { EMPTY_SESSION, STORAGE_STATE, USERS, WEB_URL } from '../../utils/constants';

test.use({ storageState: STORAGE_STATE.customer });

test.describe('ticket lifecycle', () => {
  test('agent picks up and resolves; customer sees the status', async ({
    browser,
    page,
    newTicketPage,
    ticketPage,
  }) => {
    // 1. The customer creates the ticket through the UI.
    await newTicketPage.goto();
    const id = await newTicketPage.create({
      title: uniqueTitle('Cannot reach the VPN'),
      description: 'VPN profile seems broken.',
      category: 'Network',
    });

    // 2. The agent works the ticket in a separate browser context.
    const agentContext = await browser.newContext({ storageState: STORAGE_STATE.agent });
    try {
      const agentPage = new TicketDetailPage(await agentContext.newPage());
      await agentPage.goto(id);
      await agentPage.assignToMe();
      await expect(agentPage.assignee).toHaveText('Agent One');
      await agentPage.startWork();
      await expect(agentPage.status).toHaveAttribute('data-status', 'in_progress');
      await agentPage.addComment('Fixed the VPN profile');
      await expect(agentPage.commentByText('Fixed the VPN profile')).toBeVisible();
      await agentPage.resolve();
      await expect(agentPage.status).toHaveAttribute('data-status', 'resolved');
    } finally {
      await agentContext.close();
    }

    // 3. The customer reloads and sees the result.
    await page.reload();
    await expect(ticketPage.status).toHaveAttribute('data-status', 'resolved');
    await expect(ticketPage.commentByText('Fixed the VPN profile')).toBeVisible();
    await expect(ticketPage.activityItems.filter({ hasText: 'status' }).first()).toBeVisible();
    expect(await ticketPage.activityItems.count()).toBeGreaterThanOrEqual(4);

    // 4. The customer closes it: the comment form disappears and Reopen shows up.
    await ticketPage.close();
    await expect(ticketPage.status).toHaveAttribute('data-status', 'closed');
    await expect(ticketPage.commentForm).toHaveCount(0);
    await expect(page.getByTestId('status-action-reopen')).toBeVisible();
  });

  test('customer reopens a resolved ticket', async ({ browser, page, newTicketPage, ticketPage }) => {
    await newTicketPage.goto();
    const id = await newTicketPage.create({
      title: uniqueTitle('Reopen me'),
      description: 'Will be resolved, then reopened.',
      category: 'Software',
    });

    const agentContext = await browser.newContext({ storageState: STORAGE_STATE.agent });
    try {
      const agentPage = new TicketDetailPage(await agentContext.newPage());
      await agentPage.goto(id);
      await agentPage.assignToMe();
      await agentPage.startWork();
      await expect(agentPage.status).toHaveAttribute('data-status', 'in_progress');
      await agentPage.resolve();
      await expect(agentPage.status).toHaveAttribute('data-status', 'resolved');
    } finally {
      await agentContext.close();
    }

    await page.reload();
    await expect(ticketPage.status).toHaveAttribute('data-status', 'resolved');
    await ticketPage.reopen();
    await expect(ticketPage.status).toHaveAttribute('data-status', 'open');
  });

  test('a second agent sees no status buttons on a ticket assigned to agent1', async ({
    browser,
    newTicketPage,
  }) => {
    await newTicketPage.goto();
    const id = await newTicketPage.create({
      title: uniqueTitle('Belongs to agent one'),
      description: 'Only agent one may change this.',
      category: 'Email',
    });

    const agentContext = await browser.newContext({ storageState: STORAGE_STATE.agent });
    const agent2Context = await browser.newContext({ storageState: EMPTY_SESSION });
    try {
      const agentPage = new TicketDetailPage(await agentContext.newPage());
      await agentPage.goto(id);
      await agentPage.assignToMe();
      await expect(agentPage.assignee).toHaveText('Agent One');

      // Agent Two has no stored session, so log in as that user.
      const page2 = await agent2Context.newPage();
      await page2.goto(`${WEB_URL}/login`);
      await new LoginPage(page2).login(USERS.agent2.email, USERS.agent2.password);
      await expect(page2.getByTestId('nav-user-name')).toHaveText(USERS.agent2.name);

      const agent2Ticket = new TicketDetailPage(page2);
      await page2.goto(`${WEB_URL}/tickets/${id}`);
      await expect(agent2Ticket.assignee).toHaveText('Agent One');
      await expect(page2.getByTestId('status-actions').locator('button')).toHaveCount(0);
    } finally {
      await agentContext.close();
      await agent2Context.close();
    }
  });
});
