---
name: test-case-review
description: Assess test artifacts against requirements and review criteria, reporting prioritized actionable gaps.
---

# Test case review

## Review checklist

- Trace each case to a supplied requirement or source statement.
- Verify positive and negative coverage for each acceptance criterion where applicable.
- Check boundary, security, privacy, rate-limiting, and logging coverage when those topics are specified.
- Identify invented fields, rules, responses, assumptions, or external behavior.
- Check test data is fictional and sensitive fields are handled safely.
- Assess priority and whether automation is feasible, stable, and supported by the test environment.
- Confirm expected results are observable and do not overstate unspecified behavior.

## Findings

Report findings before general praise. For each finding include severity (or the supplied rating scheme), affected case IDs, requirement references, evidence, impact, and a specific recommendation. Distinguish missing requirements from test design gaps, and separate blocking findings from non-blocking improvements.

Do not silently edit or approve reviewed artifacts. If the requirements are ambiguous, request a product decision rather than inventing one.
