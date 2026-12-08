---
name: requirements-analysis
description: Normalize user stories and specifications into traceable, testable requirements and explicit open questions.
---

# Requirements analysis

## Workflow

1. Read the user story, acceptance criteria, and applicable API/UI or policy specification.
2. Extract each independently verifiable requirement and assign a stable local ID (for example, `REQ-01`) unless the source already provides IDs.
3. Record the exact source or a faithful concise paraphrase, observable expected outcome, relevant actor/interface, and constraints.
4. Identify conflicts, missing definitions, and ambiguous boundaries as open questions.
5. Keep assumptions separate from requirements. Do not promote an assumption to a product rule.

## Output

Unless another format is requested, return:

- A requirement traceability table: ID, source, testable statement, category/interface.
- A separate assumptions list, clearly marked as unconfirmed.
- A separate open-questions list, prioritized by impact on test design.

Do not infer exact response codes, messages, timing conventions, account-state behavior, or implementation details that are absent from the source.
