---
name: playwright-test-generation
description: Draft maintainable Playwright TypeScript tests from specified QA cases using existing project conventions.
---

# Playwright test generation

## Workflow

1. Inspect the requested case and the existing Playwright configuration, related tests, fixtures, page objects, and package scripts.
2. Follow existing project structure and reuse page-object methods and test helpers where appropriate.
3. Use environment variables or established fixtures for test accounts and secrets; never hardcode credentials.
4. Write focused assertions for the stated expected outcomes and include the case ID in the test title or metadata.
5. Use only a non-production environment. Do not bypass authentication, access production data, or manipulate real users.
6. Control or mock time only if the non-production environment explicitly supports it.
7. Run the smallest relevant existing validation command if requested and available; report failures and assumptions accurately.

Do not add a new test framework or change unrelated code. Return only file content if requested; otherwise summarize edits and validation.
