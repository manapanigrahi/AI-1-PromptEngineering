Feature: Password reset

Actors:
- Registered user
- Unregistered user
- Locked user account

Password policy:
- Minimum 12 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one number
- At least one special character
- Must not match the previous five passwords

Reset-token rules:
- Valid for 15 minutes
- Single use only
- Token becomes invalid after password reset
- Maximum five reset requests per hour per account

Security requirements:
- Do not disclose whether an email is registered
- Do not log reset tokens or passwords
- Rate-limit excessive requests

Interfaces:
- UI: /forgot-password, /reset-password
- API: POST /api/password-reset/request
- API: POST /api/password-reset/confirm