# Testing and Validation

## Automated tests
Tests are in `tests/test_scim.py`. They use Flask's in-process test client and set a test-only `SCIM_TOKEN` in the test process. The module clears the in-memory Users and Groups dictionaries before each test.

From the repository root, with the virtual environment active:

```powershell
pytest -v
```

## Covered scenarios

| Test | Validation | Expected result |
|---|---|---|
| `test_health` | Health route responds | HTTP 200 |
| `test_authentication_required` | Missing bearer token cannot list users | HTTP 401 |
| `test_joiner_create_user` | A user with userName can be created | HTTP 201 |
| `test_mover_update_user` | PUT updates title and department | HTTP 200 and updated fields |
| `test_leaver_deactivate_user` | PATCH sets active=false | HTTP 200 and inactive resource |
| `test_group_creation` | Group with displayName can be created | HTTP 201 |

Captured repository evidence records six passing tests. Re-run the command on your checkout to validate the current code.

## Manual Okta integration validation
1. Start Flask.
2. Start ngrok and use its current HTTPS forwarding address.
3. Configure the SCIM base URL and bearer token in the Okta test application.
4. Verify connector configuration.
5. Assign a test user and inspect the SCIM create request.
6. Change profile attributes and inspect the update request and returned resource.
7. Deactivate/unassign the test identity and verify the target user's active state.

During the recorded exercise, connector authentication initially failed and succeeded after token/configuration correction. The joiner returned HTTP 201, mover update returned HTTP 200, and leaver PATCH returned HTTP 200 with `active=false`.

## In-memory state behaviour
The application uses in-memory dictionaries. Restarting Flask loses all Users and Groups and their IDs. An old user ID can then return 404. Reprovision the user to obtain a current ID before further tests. This is a known implementation limitation.

## Validation boundaries
The tests cover the implemented routes and selected behaviours. They are not a complete SCIM 2.0 conformance suite. Additional tests are required for malformed payloads, all filter forms, pagination edge cases, full PATCH path semantics, group membership variants, concurrency, persistence and production security.
