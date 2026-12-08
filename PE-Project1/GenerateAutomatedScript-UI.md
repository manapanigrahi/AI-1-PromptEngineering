Create a Playwright TypeScript test for test case PR-004.

Scenario:
A password reset token must expire after 15 minutes.

Constraints:
- Use page-object methods where possible.
- Use test data from environment variables; do not hardcode credentials.
- Do not bypass authentication or manipulate production data.
- Mock time only if the non-production test environment supports it.
- Add clear assertions for the expiry error message.
- Return only the test file content and list any assumptions