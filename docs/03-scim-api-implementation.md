# SCIM 2.0 Application Implementation

## Objective
Build a custom SCIM target application that receives selected identity provisioning requests from Okta.

## Application modules
- `application/scim_server.py`: Flask service, SCIM response helpers and Users/Groups handlers.
- `application/authentication.py`: bearer-token authentication decorator.
- `tests/test_scim.py`: tests for health, authentication and selected lifecycle operations.

## Response helpers
`scim_response()` returns JSON with the `application/scim+json` content type. `scim_error()` returns a SCIM Error schema with status and detail. `clean_user()` copies a user representation, applies the core User schema, removes client-supplied ID/meta values and defaults `active` to true.

## Implemented routes

| Method | Endpoint | Behaviour |
|---|---|---|
| GET | `/` | Health response |
| GET | `/scim/v2/ServiceProviderConfig` | Advertises selected capabilities |
| GET / POST | `/scim/v2/Users` | List / create users |
| GET / PUT / PATCH / DELETE | `/scim/v2/Users/{id}` | Retrieve / replace / partially update / deactivate a user |
| GET / POST | `/scim/v2/Groups` | List / create groups |
| GET / PUT / PATCH / DELETE | `/scim/v2/Groups/{id}` | Retrieve / replace / update membership / delete a group |

All listed SCIM routes require bearer-token authentication. The health endpoint is not protected.

## User creation
POST requires `userName`. Usernames are checked case-insensitively for duplicates. The service generates a UUID, stores the resource in the `USERS` dictionary and returns HTTP 201.

## User updates and deactivation
PUT replaces the user representation while preserving its ID and existing meta object. PATCH applies the subset of operations implemented in this lab. For the `active` attribute, a replace operation with `value: false` deactivates the user. DELETE also sets `active=false` and returns HTTP 204 rather than physically removing the user.

The PATCH implementation is not a complete implementation of every SCIM PATCH path/value form.

## Groups
The service can create, list, retrieve, replace and delete groups. Its PATCH handler has selected add/replace handling for the `members` path. It should not be treated as a complete implementation of SCIM group membership semantics.

## Persistence
Users and groups are stored in process-local Python dictionaries. Restarting Flask loses all resource data. This is acceptable only for a disposable learning lab.

## Validation and limitations
The pytest suite checks health, authentication rejection, user creation, PUT profile update, PATCH deactivation and group creation. This is a functional learning implementation, not a certified SCIM connector. Full RFC compliance, durable storage, robust filtering/pagination, complete PATCH behaviour, audit retention and production security hardening remain future work.
