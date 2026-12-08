import { expect, Page, test } from '@playwright/test';

const PASSWORD_RESET_EMAIL = process.env.PASSWORD_RESET_EMAIL;
const EXPIRED_RESET_URL = process.env.EXPIRED_RESET_URL;
const NEW_PASSWORD = process.env.NEW_PASSWORD ?? 'ResetPass!123';

class PasswordResetPage {
  constructor(private readonly page: Page) {}

  async openForgotPassword() {
    await this.page.goto('/forgot-password');
    await expect(this.page).toHaveURL(/\/forgot-password/);
  }

  async requestPasswordReset(email: string) {
    await this.page.getByLabel(/email/i).fill(email);
    await this.page.getByRole('button', { name: /send|submit|reset/i }).click();
  }

  async openResetLink(resetUrl: string) {
    await this.page.goto(resetUrl);
    await expect(this.page).toHaveURL(/\/reset-password/);
  }

  async submitNewPassword(password: string) {
    const passwordFields = this.page.locator('input[type="password"]');
    await expect(passwordFields).toHaveCount(2);
    await passwordFields.nth(0).fill(password);
    await passwordFields.nth(1).fill(password);

    const submitButton = this.page.getByRole('button', { name: /reset|submit|save/i });
    await submitButton.click();
  }

  async expectExpiredError() {
    await expect(
      this.page.getByText(/token.*expired|reset.*expired|link.*expired|invalid.*token|expired.*link/i)
    ).toBeVisible();
  }
}

test.describe('Password reset token expiry', () => {
  test('expires after 15 minutes', async ({ page }) => {
    test.slow();

    if (!PASSWORD_RESET_EMAIL) {
      throw new Error('PASSWORD_RESET_EMAIL environment variable is required for this test.');
    }

    if (!EXPIRED_RESET_URL) {
      throw new Error(
        'EXPIRED_RESET_URL environment variable is required. Use a non-production test account and a reset URL that is older than 15 minutes, or enable a supported time-travel test environment.'
      );
    }

    const passwordResetPage = new PasswordResetPage(page);

    await passwordResetPage.openResetLink(EXPIRED_RESET_URL);
    await passwordResetPage.submitNewPassword(NEW_PASSWORD);
    await passwordResetPage.expectExpiredError();

    await expect(page.getByText(/password.*not.*changed|no.*changes.*made/i)).toBeVisible({ timeout: 10000 });
  });
});
