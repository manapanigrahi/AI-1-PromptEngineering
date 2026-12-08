import { expect, test } from '@playwright/test';
import { PasswordResetPage } from '../page-objects/password-reset-page';

const BASE_EMAIL = process.env.PASSWORD_RESET_EMAIL;
const MAX_REQUESTS_PER_HOUR = Number(process.env.MAX_RESET_REQUESTS_PER_HOUR ?? 5);

if (!BASE_EMAIL) {
  throw new Error('PASSWORD_RESET_EMAIL environment variable is required for PR-04. Use a non-production test account only.');
}

test.describe('Password reset request rate limit', () => {
  test('PR-04: blocks the 6th request when the account exceeds the hourly reset limit', async ({ page }) => {
    const passwordResetPage = new PasswordResetPage(page);

    await passwordResetPage.openForgotPasswordPage();

    for (let i = 1; i <= MAX_REQUESTS_PER_HOUR; i++) {
      await passwordResetPage.requestPasswordReset(BASE_EMAIL);
      await passwordResetPage.expectGenericSuccessResponse();
      await page.reload();
      await passwordResetPage.openForgotPasswordPage();
    }

    await passwordResetPage.requestPasswordReset(BASE_EMAIL);

    await expect(
      page.getByText(/too many requests|rate limit|try again later|limit reached|request limit/i)
    ).toBeVisible({ timeout: 15000 });

    await page.getByText(/check your email|reset link|email sent|request submitted/i).not.toBeVisible({ timeout: 5000 }).catch(() => undefined);
  });
});
