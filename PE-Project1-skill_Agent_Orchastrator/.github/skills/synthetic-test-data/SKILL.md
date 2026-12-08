---
name: synthetic-test-data
description: Create deterministic, fictional QA data with category coverage, traceability, and masking for sensitive values.
---

# Synthetic test data

## Workflow

1. Derive fields and validation constraints only from supplied requirements and schemas.
2. Generate deterministic fictional records for applicable valid, boundary, invalid, empty/null, and special-input categories.
3. Tag each record with a case ID, category, expected result, and note explaining its purpose.
4. For sensitive fields, mark the field and provide both a fake test value and an appropriately masked display value.
5. Preserve referential integrity and use reserved/example domains or other explicitly safe test ranges.
6. Summarize coverage and state any field constraints that were not supplied.

## Safety and output

Never use real personal information, production credentials, secrets, or live account data. Never claim synthetic values are safe for production. Escape values correctly for the requested JSON, CSV, or SQL format. Include hostile-looking strings only as inert test data for validation tests; do not execute them.

Use the user's requested format and output destination. Do not create files unless requested or an explicit source requirement asks for a destination.
