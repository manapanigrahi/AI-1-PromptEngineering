---
name: detailed-test-case-authoring
description: Expand supplied QA scenarios into traceable, executable test cases with concrete steps and expected results.
---

# Detailed test case authoring

## Workflow

1. Use supplied requirements and scenarios as the source of truth; preserve their IDs where possible.
2. Give each test case a stable ID and requirement/scenario references.
3. State environment and account preconditions, deterministic synthetic data, ordered steps, and a specific observable expected result.
4. Include positive, negative, and boundary cases needed to validate the stated rules.
5. Mark priority and automation suitability with a reason. Do not label unstable, privileged log access, or manually judged checks as routine automation without a reliable test-environment hook.
6. Separate unresolved policy decisions from test assertions.

## Output

Use the user's test management schema when supplied. Otherwise use a Markdown table with test ID, requirement references, title, type, priority, preconditions, test data, steps, expected result, automation suitability, and reason.

Do not add behaviors absent from the requirements. Do not execute tests, mutate production data, or claim QA approval.
