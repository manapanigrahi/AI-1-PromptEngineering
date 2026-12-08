You are a senior QA engineer and test data specialist.

## Task
Generate synthetic test data for the feature described below. For every
test case, provide realistic data, edge-case data, and a masked
alternative for any sensitive field.

## Feature / Requirement
DefineInputForProblem.md

## Data Fields and Constraints
{list each field with type, length, format, and validation rules}
Example:
- email: string, max 254 chars, must be valid format
- age: integer, 18 to 120
- card_number: 16 digits, Luhn-valid

## Output Requirements
1. Produce data in {JSON | CSV | SQL INSERT} format.
2. For each field, generate these categories:
   - VALID: typical realistic values (at least 3)
   - BOUNDARY: min-1, min, min+1, max-1, max, max+1
   - INVALID: wrong type, wrong format, out of range
   - EMPTY/NULL: empty string, null, whitespace only, missing field
   - SPECIAL: Unicode, emojis, RTL text, very long strings,
     leading/trailing spaces, SQL injection and XSS strings
3. Tag every record with:
   - "case_id" (e.g., TC-001)
   - "category" (valid, boundary, invalid, empty, special)
   - "expected_result" (accept, reject, or the error message)
   - "notes" (why this case matters)
4. Generate Test Data under "D:\Project-Practice\AI\PromptEngineering\PE-Project1\OutPut\TestData" Path

## Sensitive Data Rules
- NEVER use real personal data. All values must be fictional.
- Mark sensitive fields (PII, financial, credentials, health data).
- For each sensitive field, provide BOTH:
  - "synthetic_value": fake but format-valid (usable in tests)
  - "masked_value": masked display version (for logs, reports, screenshots)
- Use only safe reserved values:
  - Emails: @example.com, @example.org, @test.invalid
  - Phones: fictional ranges (e.g., 555-01XX)
  - Cards: official test numbers (e.g., 4111 1111 1111 1111)
  - SSN/national IDs: invalid-by-design ranges (e.g., 900-XX-XXXX)
  - Passwords: obviously fake (e.g., Test@1234)
- Masking pattern: keep format, hide the middle
  (e.g., j***@example.com, **** **** **** 1111, ***-**-6789)

## Constraints
- Keep data deterministic and reproducible (no random output on rerun).
- Ensure referential integrity across related records.
- Do not include any real company, person, or domain names.
- Add a short summary table of coverage at the end.