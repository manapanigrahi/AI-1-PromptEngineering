# Example test case review criteria

Use these criteria when reviewing the password-reset example. For other features, use the criteria supplied by the user or project.

- Every acceptance criterion has at least one positive and one negative test where applicable.
- Security, privacy, rate-limiting, and logging requirements are explicitly covered.
- No fields, rules, or external behavior have been invented.
- Test data uses synthetic accounts and no real personal information.
- P0 tests are identified for release gating when that priority scheme is applicable.
- Tests are mapped to requirements in the test-management workflow.
- Automation candidates are realistic and stable.

Log and audit checks may require manual/security review unless the non-production environment provides reliable, approved log-inspection hooks.
