import { test, expect } from '../../fixtures/test';
import { TicketDetailPage } from '../../pages/TicketDetailPage';
import { uniqueTitle } from '../../utils/api';
import { STORAGE_STATE } from '../../utils/constants';

test.describe('internal notes', () => {
  test.use({ storageState: STORAGE_STATE.customer });

  test('agent sees both comments, customer sees only the public reply', async ({
    browser,
    page,
    newTicketPage,
    ticketPage,
  }) => {
    await newTicketPage.goto();
    const id = await newTicketPage.create({
      title: uniqueTitle('Needs a private note'),
      description: 'Agents will discuss this one.',
      category: 'Software',
    });

    const internalText = 'Customer may be on an old build, check licence';
    const publicText = 'We are looking into this now';

    const agentContext = await browser.newContext({ storageState: STORAGE_STATE.agent });
    try {
      const agentPage = new TicketDetailPage(await agentContext.newPage());
      await agentPage.goto(id);
      await agentPage.addComment(internalText, { internal: true });
      await expect(agentPage.commentByText(internalText)).toBeVisible();
      await agentPage.addComment(publicText);
      await expect(agentPage.commentByText(publicText)).toBeVisible();

      await expect(agentPage.comments).toHaveCount(2);
      await expect(agentPage.internalComments).toHaveCount(1);
      await expect(agentPage.internalComments.getByTestId('comment-internal-badge')).toBeVisible();
    } finally {
      await agentContext.close();
    }

    await page.reload();
    await expect(ticketPage.commentByText(publicText)).toBeVisible();
    await expect(ticketPage.commentByText(internalText)).toHaveCount(0);
    await expect(ticketPage.internalComments).toHaveCount(0);
  });

  test('customer has no "Internal note" checkbox', async ({ newTicketPage, ticketPage, page }) => {
    await newTicketPage.goto();
    await newTicketPage.create({
      title: uniqueTitle('Checkbox check'),
      description: 'Looking for the internal checkbox.',
      category: 'Other',
    });

    await expect(ticketPage.commentForm).toBeVisible();
    await expect(page.getByTestId('comment-internal-checkbox')).toHaveCount(0);
  });
});
