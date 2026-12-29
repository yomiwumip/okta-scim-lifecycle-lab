# SCIM 2.0 Application Implementation

## Objective
Build a custom SCIM 2.0 target application to receive identity
provisioning requests from Okta.

## Problem
Manual account creation, profile updates and deactivation across
applications create operational overhead and orphaned accounts.

## Technology
- Python 3.12: application runtime
- Flask: REST API framework
- SCIM 2.0: identity provisioning protocol
- pytest: automated validation
- Bearer token: API authentication

## Implemented endpoints

| Endpoint | Operation |
|---|---|
| GET / | Application health |
| GET /scim/v2/Users | List users |
| POST /scim/v2/Users | Create user |
| GET /scim/v2/Users/{id} | Retrieve user |
| PUT /scim/v2/Users/{id} | Replace user profile |
| PATCH /scim/v2/Users/{id} | Update user attributes |
| DELETE /scim/v2/Users/{id} | Deactivate user |
| GET /scim/v2/Groups | List groups |
| POST /scim/v2/Groups | Create group |
| GET /scim/v2/Groups/{id} | Retrieve group |
| PUT /scim/v2/Groups/{id} | Replace group |
| PATCH /scim/v2/Groups/{id} | Update membership |

## Authentication
The application validates an HTTP Authorization Bearer token.
The token is supplied through the SCIM_TOKEN environment variable.

## Data persistence
This lab uses in-memory dictionaries. Data is lost when the
application restarts. This is intentional for the initial lab.

## Validation
Automated tests cover health, authentication, user creation,
profile updates, deactivation and group creation.

## Known limitations
This is a development implementation, not a certified,
production-ready SCIM connector. Full RFC compliance, persistent
storage, robust filtering, pagination, PATCH semantics, audit
retention and production security hardening remain future work.
