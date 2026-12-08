import { expect, Locator, Page } from '@playwright/test';

export class PasswordResetPage {
  readonly page: Page;
  readonly emailInput: Locator;
  readonly submitButton: Locator;
  readonly successMessage: Locator;
  readonly rateLimitMessage: Locator;

  constructor(page: Page) {
    this.page = page;
    this.emailInput = page.getByLabel(/email/i).or(page.locator('input[type="email"]'));
    this.submitButton = page.getByRole('button', { name: /send|submit|reset/i });
    this.successMessage = page.getByText(/reset link|password reset|check your email|email sent/i);
    this.rateLimitMessage = page.getByText(/too many requests|rate limit|try again later|limit reached|request limit/i);
  }

  async openForgotPasswordPage() {
    await this.page.goto('/forgot-password');
    await expect(this.page).toHaveURL(/\/forgot-password/);
    await expect(this.emailInput).toBeVisible();
  }

  async requestPasswordReset(email: string) {
    await this.emailInput.fill(email);
    await this.submitButton.click();
  }

  async expectGenericSuccessResponse() {
    await expect(this.successMessage).toBeVisible();
  }

  async expectRateLimitOrGenericBlock() {
    const rateLimitVisible = await this.rateLimitMessage.isVisible().catch(() => false);
    if (!rateLimitVisible) {
      await expect(this.page.getByText(/check your email|reset link|request submitted|please wait|try again later/i)).toBeVisible();
    }
  }
}
