# Security and Authentication

## Scope
This document distinguishes security controls implemented in this development lab from controls required in a production SCIM service.

## Bearer-token authentication
The decorator in `application/authentication.py` protects SCIM resource routes. It reads `SCIM_TOKEN` from the process environment, reads the request's `Authorization` header and uses `hmac.compare_digest` to compare it with `Bearer <expected-token>`.

- Missing server configuration returns HTTP 500.
- Missing or invalid caller token returns HTTP 401.
- A valid token allows the request to reach the route handler.

The Flask service loads the local `.env` file using python-dotenv. The file is excluded from Git. Automated tests use a separate test-only token.

## Route protection
The health endpoint `GET /` is unauthenticated. The SCIM service-provider configuration, Users and Groups routes require bearer-token authentication.

## Secret handling
1. Generate a new random token locally.
2. Store it in `.env` as `SCIM_TOKEN=...`.
3. Configure the same secret in the Okta test application's bearer-token setting.
4. Never put the secret in source code, screenshots, README text, Terraform variables, terminal captures or Git commits.
5. Verify `.env` is ignored with `git check-ignore .env`.
6. Rotate the token immediately if it is exposed or committed.

Placeholder format only:

```dotenv
SCIM_TOKEN=replace-with-a-new-random-secret
```

## Public tunnel risk
ngrok allows an external Okta tenant to call a service running on a developer machine. Keep the tunnel active only while required, use a strong random token and use synthetic test identities.

An exposed ngrok authtoken must be revoked/rotated in the ngrok account. Removing a screenshot from the current branch does not invalidate the credential or erase it from earlier Git history.

## Implemented controls and production gaps

| Area | Lab implementation | Production requirement |
|---|---|---|
| API authentication | Shared bearer token | Managed credentials, rotation and scoped access |
| Transport | ngrok HTTPS tunnel | Managed ingress, TLS policy, network restrictions |
| Secret storage | Local `.env` excluded from Git | Secret manager / vault |
| Data storage | In-memory dictionaries | Durable database, encryption and backups |
| Audit | Basic application log messages | Structured audit trail, retention and alerting |
| Runtime | Flask development server | Production WSGI server and hardened hosting |
| Protocol support | Selected SCIM operations | Full tested SCIM conformance |
| Abuse protection | Not implemented | Rate limiting, request limits and monitoring |

## Public-release checklist
- [ ] Rotate any token shown in a screenshot or terminal capture.
- [ ] Replace screenshots containing credentials with redacted copies.
- [ ] Confirm `.env` and Terraform state are not tracked.
- [ ] Review repository history for accidentally committed credentials.
- [ ] Use synthetic identity data.
- [ ] Stop the public tunnel after testing.
