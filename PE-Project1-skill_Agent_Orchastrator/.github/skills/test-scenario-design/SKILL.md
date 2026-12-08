---
name: test-scenario-design
description: Design prioritized, requirement-mapped QA scenarios across relevant functional and non-functional coverage.
---

# Test scenario design

## Workflow

1. Read the supplied requirement set and any explicit assumptions or review criteria.
2. Create scenarios at a useful behavioral level before expanding into detailed step-by-step cases.
3. Cover positive and negative outcomes for each acceptance criterion where applicable; include boundaries, security/privacy, API/UI, accessibility/usability, audit/logging, and automation opportunities when relevant to the feature.
4. Map every scenario to one or more requirement IDs or exact source statements.
5. Set priority using the supplied scheme. If none is provided, use a clearly stated conventional scheme and avoid implying release policy.
6. List assumptions and unanswered product decisions separately.

## Output

Unless requested otherwise, use a Markdown table with scenario ID, title, type, priority, requirement reference, preconditions, test data, high-level steps, expected result, automation suitability, and rationale.

Expected results must be observable and grounded in specified behavior. Do not invent error messages, status codes, or business rules.
