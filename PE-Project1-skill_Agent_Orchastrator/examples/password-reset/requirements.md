# Example feature: Password reset

This example adapts the source project's password-reset user story, acceptance criteria, and interface constraints. It is context for trying the QA agents, not a rule for other projects.

## User story

As a registered user, I want to reset my password using my email address so that I can regain account access.

## Acceptance criteria

- A user can request a password-reset link with a registered email address.
- The link expires after 15 minutes.
- The user can set a new password that meets the password-policy rules.
- The reset link can be used only once.
- An invalid or unregistered email must not reveal whether an account exists.
- Password-reset events are logged without exposing sensitive information.

## Actors

- Registered user
- Unregistered user
- Locked user account

## Password policy

- At least 12 characters.
- At least one uppercase letter, one lowercase letter, one number, and one special character.
- Must not match any of the previous five passwords.

## Reset-token and request rules

- Token is valid for 15 minutes.
- Token is single-use and becomes invalid after password reset.
- Maximum five reset requests per hour per account.
- Rate-limit excessive requests.

## Interfaces

- UI: `/forgot-password` and `/reset-password`
- API: `POST /api/password-reset/request`
- API: `POST /api/password-reset/confirm`

## Explicitly unspecified

The source does not define exact HTTP status codes or response text, whether the 15-minute boundary is inclusive, locked-account token issuance behavior, or clock-skew handling. Ask for clarification before asserting these details.
