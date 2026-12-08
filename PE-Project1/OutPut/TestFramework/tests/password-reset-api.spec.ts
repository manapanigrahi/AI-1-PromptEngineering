import { expect, test } from '@playwright/test';

const requestEndpoint = '/api/password-reset/request';
const confirmEndpoint = '/api/password-reset/confirm';

function requiredEnv(name: string): string {
  const value = process.env[name];
  if (!value) {
    throw new Error(`Required environment variable ${name} is not set.`);
  }
  return value;
}

test.beforeEach(() => {
  if (requiredEnv('TEST_ENVIRONMENT') !== 'non-production') {
    throw new Error('Password reset API tests may only run against a non-production environment.');
  }
});

test.describe('Password reset API', () => {
  test('expired reset token is rejected with the configured expiry message', async ({ request }) => {
    const token = requiredEnv('PASSWORD_RESET_EXPIRED_TOKEN');
    const password = requiredEnv('PASSWORD_RESET_TEST_PASSWORD');
    const expectedExpiryMessage = requiredEnv('PASSWORD_RESET_EXPIRED_MESSAGE');

    const response = await request.post(confirmEndpoint, {
      data: { token, newPassword: password },
    });

    expect(response.status()).toBeGreaterThanOrEqual(400);
    expect(response.status()).toBeLessThan(500);
    expect(await response.text()).toContain(expectedExpiryMessage);
  });

  test('request endpoint does not disclose whether an email is registered', async ({ request }) => {
    const registeredEmail = requiredEnv('PASSWORD_RESET_REGISTERED_EMAIL');
    const unregisteredEmail = requiredEnv('PASSWORD_RESET_UNREGISTERED_EMAIL');

    const registeredResponse = await request.post(requestEndpoint, {
      data: { email: registeredEmail },
    });
    const unregisteredResponse = await request.post(requestEndpoint, {
      data: { email: unregisteredEmail },
    });

    expect(registeredResponse.status()).toBe(unregisteredResponse.status());
  });

  test('request endpoint rate-limits the sixth request within an hour', async ({ request }) => {
    const email = requiredEnv('PASSWORD_RESET_REGISTERED_EMAIL');
    let sixthResponseStatus = 0;

    for (let attempt = 1; attempt <= 6; attempt += 1) {
      const response = await request.post(requestEndpoint, {
        data: { email },
      });

      if (attempt < 6) {
        expect(response.status(), `request ${attempt} should be accepted`).toBeLessThan(400);
      } else {
        sixthResponseStatus = response.status();
      }
    }

    expect(sixthResponseStatus, 'the sixth request should be rate-limited').toBe(429);
  });

  test('confirm endpoint rejects a request missing required fields', async ({ request }) => {
    const response = await request.post(confirmEndpoint, {
      data: {},
    });

    expect(response.status()).toBeGreaterThanOrEqual(400);
    expect(response.status()).toBeLessThan(500);
  });
});
