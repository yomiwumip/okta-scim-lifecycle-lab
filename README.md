# Okta SCIM 2.0 — IAM Identity Lifecycle Automation Lab

> **Portfolio project:** Enterprise IAM Engineering | Okta | SCIM 2.0 | Python Flask | Terraform | Joiner–Mover–Leaver  
> **Environment:** Windows 11 · Python 3.12.10 · PowerShell · Git · Terraform 1.15.7  
> **Status:** Working lab demonstration. It is not a production-ready SCIM service.

This README is the hands-on build guide. It records the project as implemented, including the local application, bearer-token protection, ngrok connectivity, Okta provisioning configuration, lifecycle tests, Terraform configuration generation, evidence and troubleshooting. Follow the stages in order.

---

## 1. What you will build

You will create a small downstream application that accepts SCIM 2.0 provisioning requests from Okta. Okta is the identity provider (IdP); the Python Flask application is the target service (service provider).

The lab demonstrates:

- **Joiner:** assign a user to the Okta application and have Okta create the downstream SCIM user.
- **Mover:** change mapped profile attributes in Okta and have those changes reach the downstream user.
- **Leaver:** remove the application assignment / deactivate the Okta user and verify that the downstream SCIM user is deactivated.
- **Authentication:** require an HTTP bearer token on protected SCIM routes.
- **Testing:** exercise the service using pytest.
- **Configuration generation:** use Terraform's Local provider to write a JSON deployment configuration file.

### What this lab does not do

This is deliberately a learning implementation, not a claim of full SCIM compliance. User and group data are held in Python dictionaries in process memory; restarting Flask clears them. Terraform generates a local JSON file only; it does not deploy cloud infrastructure or configure Okta. The server implements selected SCIM operations, not every SCIM capability. Do not expose this development service as a production application.

---

## 2. Architecture

![Project 01 SCIM architecture](docs/images/project-01-scim-architecture.png)

The request path is:

1. An administrator changes an identity or application assignment in Okta.
2. Okta sends a SCIM 2.0 HTTPS request to the public ngrok URL.
3. ngrok forwards the request to Flask listening on `127.0.0.1:5000`.
4. The authentication decorator compares the supplied bearer token with `SCIM_TOKEN`.
5. The route handler creates, reads, updates or deactivates a resource in the in-memory store.
6. Flask returns a SCIM-formatted response to Okta.

Terraform is a separate configuration-generation path. It writes `deployment/scim-lab-config.json`; it is not in the runtime provisioning request path.

### Components

| Component | Purpose |
|---|---|
| Okta | Upstream identity provider and provisioning client |
| SCIM 2.0 | Standard protocol used for user provisioning |
| ngrok | Temporary HTTPS tunnel from Okta Cloud to the local lab |
| Flask | Hosts the SCIM endpoints |
| Bearer token | Shared secret used to authenticate SCIM requests |
| Python dictionaries | Temporary in-memory user and group store |
| pytest | Automated application tests |
| Terraform Local provider | Writes local deployment metadata |
| Git / GitHub | Version control and portfolio publication |

---

## 3. Repository layout

```text
okta-scim-lifecycle-lab/
├── application/
│   ├── authentication.py
│   └── scim_server.py
├── deployment/
│   ├── README.md
│   └── scim-lab-config.json
├── docs/
│   ├── 01-architecture-and-design.md
│   ├── 02-environment-setup.md
│   ├── 03-scim-api-implementation.md
│   ├── 04-security-and-authentication.md
│   ├── 05-terraform-implementation.md
│   ├── 06-testing-and-validation.md
│   ├── 07-git-and-github-workflow.md
│   └── images/
│       └── project-01-scim-architecture.png
├── evidence/
│   ├── 01-environment/
│   ├── 02-public-connectivity/
│   ├── 02-scim-api/
│   ├── 03-authentication/
│   ├── 04-terraform/
│   ├── 05-okta-integration/
│   └── 06-lifecycle-testing/
├── terraform/
│   ├── .terraform.lock.hcl
│   ├── main.tf
│   ├── outputs.tf
│   ├── terraform.tfvars.example
│   ├── variables.tf
│   └── versions.tf
├── tests/
│   └── test_scim.py
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 4. Prerequisites and variables

You need a Windows 11 machine, Python 3.12, PowerShell, Git, Terraform 1.5 or later, an Okta trial/developer organisation with permission to create an application, and an ngrok account/agent.

The lab was built using Python 3.12.10, Git 2.56.1 and Terraform 1.15.7.

The examples below use the same project path and layout. Adjust the path only if you deliberately created the project elsewhere.

| Setting | Lab value |
|---|---|
| Project directory | `C:\Projects\okta-scim-identity-lifecycle` |
| Python virtual environment | `.venv` |
| Flask bind address | `127.0.0.1` |
| Flask port | `5000` |
| Local API root | `http://127.0.0.1:5000` |
| SCIM path | `/scim/v2` |
| Environment variable | `SCIM_TOKEN` |
| Okta app label | `Enterprise IAM SCIM 2.0 Lab` |

**Important:** the ngrok public URL is temporary and may change. Use the current forwarding URL displayed by your own ngrok process, not the historical URL from a screenshot or this documentation.

---

# Build guide

## Step 1 — Create and enter the project directory

Open PowerShell:

```powershell
New-Item -ItemType Directory -Force -Path C:\Projects\okta-scim-identity-lifecycle
Set-Location C:\Projects\okta-scim-identity-lifecycle
```

**What these commands do**

- `New-Item` creates the project directory. `-ItemType Directory` specifies a folder; `-Force` avoids an error if it already exists.
- `Set-Location` changes the active PowerShell directory. Run later relative paths from the repository root unless a step says otherwise.

Create the project folders:

```powershell
$folders = @(
  "application",
  "deployment",
  "docs",
  "docs\images",
  "terraform",
  "tests",
  "evidence\01-environment",
  "evidence\02-public-connectivity",
  "evidence\02-scim-api",
  "evidence\03-authentication",
  "evidence\04-terraform",
  "evidence\05-okta-integration",
  "evidence\06-lifecycle-testing"
)
$folders | ForEach-Object {
  New-Item -ItemType Directory -Force -Path $_ | Out-Null
}
```

The array makes the directory list explicit; the pipeline creates each directory. `Out-Null` suppresses repetitive object output.

<details>
<summary>Evidence — development environment</summary>

![Development environment setup](../evidence/01-environment/P01-S02-Development-Environment-Setup.webp)

![Python environment](../evidence/01-environment/PROJECT-01-STEP-01-PYTHON-ENVIRONMENT.png)

</details>

## Step 2 — Verify tools and initialise Git

Check installed versions:

```powershell
python --version
git --version
terraform version
```

The output should identify Python 3.12.x, Git and Terraform. In this build the versions were Python 3.12.10, Git 2.56.1 and Terraform 1.15.7.

Initialise Git if the directory is not already a repository:

```powershell
git init
git branch -M main
git status
```

- `git init` creates the local repository metadata in `.git`.
- `git branch -M main` names the working branch `main`.
- `git status` reports the branch and files Git sees.

The project was connected to:

```text
https://github.com/yomiwumip/okta-scim-lifecycle-lab
```

If you are cloning the existing project instead of creating a fresh one, use `git clone` and do not initialise a second repository inside it.

![Git version evidence](../evidence/06-lifecycle-testing/PROJECT-01-STEP-02-GIT-VERSION.png)

## Step 3 — Create the Python virtual environment

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Why use a virtual environment?** It isolates this lab's Python packages from other Python projects and from the machine-wide Python installation.

- `python -m venv .venv` creates an isolated interpreter environment in `.venv`.
- The activation script updates the current PowerShell session so `python` and `pip` use that environment.

If PowerShell blocks activation, inspect the organisation's execution policy before changing it. Do not apply a broad machine-wide policy change just to run this lab; an approved process-scoped setting may be sufficient.

Confirm the interpreter:

```powershell
python --version
python -c "import sys; print(sys.executable)"
```

The executable path should point inside the project's `.venv` directory.

## Step 4 — Install Python dependencies

Create or check `requirements.txt`:

```text
flask
pytest
requests
python-dotenv
```

Install the dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
pip freeze
```

- Flask hosts the HTTP API.
- pytest runs automated tests.
- requests is available for HTTP client validation.
- python-dotenv loads local environment variables from `.env`.

`pip freeze` displays the installed package versions. For a fully repeatable release, pin reviewed dependency versions rather than relying indefinitely on unpinned packages.

## Step 5 — Configure the bearer-token secret safely

Create a local `.env` file in the project root. Generate a fresh random value locally; do not copy a token from a screenshot, chat message, previous terminal session or public repository.

Example file format (replace the placeholder locally):

```dotenv
SCIM_TOKEN=replace-with-a-new-long-random-secret
```

The file is intentionally excluded from Git by `.gitignore`. Do not put a real value in README, Terraform variables, screenshots, command history or committed configuration.

Check that the ignore rule exists:

```powershell
Get-Content .gitignore
git check-ignore .env
```

The second command should print `.env`. If it does not, correct `.gitignore` before committing.

## Step 6 — Implement bearer-token authentication

The authentication decorator is in `application/authentication.py`:

```python
import hmac
import os
from functools import wraps
from flask import jsonify, request

def require_bearer_token(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        expected = os.getenv("SCIM_TOKEN", "")
        supplied = request.headers.get("Authorization", "")

        if not expected:
            return jsonify({"detail": "Server authentication is not configured"}), 500

        valid = hmac.compare_digest(
            supplied,
            f"Bearer {expected}"
        )

        if not valid:
            return jsonify({
                "schemas": ["urn:ietf:params:scim:api:messages:2.0:Error"],
                "status": "401",
                "detail": "A valid bearer token is required"
            }), 401

        return function(*args, **kwargs)

    return wrapper
```

**How it works**

1. The application reads the expected secret from the `SCIM_TOKEN` environment variable.
2. It reads the caller's `Authorization` header.
3. It compares the complete expected header (`Bearer <secret>`) using `hmac.compare_digest`.
4. Missing server configuration returns HTTP 500; an invalid or missing client token returns HTTP 401.
5. Only a valid token reaches the decorated route handler.

The comparison helper is used to reduce timing leakage during secret comparison. It does not make a weak or exposed token safe. Protect the token and use HTTPS.

Evidence:

![Bearer-token validation implementation](../evidence/03-authentication/PROJECT-01-STEP-04-BEARER-TOKEN-VALIDATION.png)

## Step 7 — Implement the Flask SCIM service

The API is implemented in `application/scim_server.py`. Its core design is:

- `USERS = {}` and `GROUPS = {}` are in-memory dictionaries.
- `scim_response()` returns JSON using the `application/scim+json` content type.
- `scim_error()` builds a SCIM error representation.
- `clean_user()` copies the submitted user, applies the SCIM User schema, removes client-supplied `id` and `meta`, and defaults `active` to true.
- UUIDs are generated for created users and groups.
- Protected API routes use `@require_bearer_token`.

### Implemented routes

| Method | Path | Behaviour |
|---|---|---|
| GET | `/` | Unauthenticated lab health response |
| GET | `/scim/v2/ServiceProviderConfig` | Advertises selected service-provider capabilities |
| GET | `/scim/v2/Users` | Lists users; supports a limited userName equality filter and basic startIndex/count slicing |
| POST | `/scim/v2/Users` | Creates a user; requires userName; rejects duplicate usernames |
| GET | `/scim/v2/Users/{id}` | Returns a user |
| PUT | `/scim/v2/Users/{id}` | Replaces the user representation |
| PATCH | `/scim/v2/Users/{id}` | Applies the lab's selected PATCH operations |
| DELETE | `/scim/v2/Users/{id}` | Sets active=false and returns 204 |
| GET | `/scim/v2/Groups` | Lists groups |
| POST | `/scim/v2/Groups` | Creates a group |
| GET | `/scim/v2/Groups/{id}` | Returns a group |
| PUT | `/scim/v2/Groups/{id}` | Replaces a group |
| PATCH | `/scim/v2/Groups/{id}` | Supports selected members add/replace operations |
| DELETE | `/scim/v2/Groups/{id}` | Deletes the group from memory |

### Start the application

Make sure the virtual environment is active and `.env` exists. Start Flask from the repository root:

```powershell
python application/scim_server.py
```

The script loads `.env`, checks that `SCIM_TOKEN` exists and starts Flask on `127.0.0.1:5000`. Keep this terminal open while testing. The Flask development server is for this lab only.

In a second PowerShell terminal, check the health endpoint:

```powershell
Invoke-RestMethod -Uri http://127.0.0.1:5000/
```

Expected fields include:

```json
{
  "application": "Enterprise SCIM 2.0 Lab",
  "status": "running",
  "version": "1.0.0"
}
```

The health endpoint is not bearer-token protected in this implementation. SCIM resource endpoints are protected.

Evidence:

![SCIM service startup](../evidence/02-scim-api/PROJECT-01-STEP-03-SCIM-SERVER-STARTUP.png)

![SCIM API running](../evidence/02-scim-api/PROJECT-01-STEP-03-SCIM-API-RUNNING.png)

### Important implementation detail — PATCH

The user PATCH handler recognises `add`, `replace` and `remove` operation names and handles the `active` path plus object and attribute updates. It is a deliberately small implementation for this lab, not a complete implementation of every SCIM PATCH path/value form. Do not assume all SCIM clients or payload variants are supported.

Evidence of the implementation review and subsequent fix:

![PATCH handler review](../evidence/02-scim-api/PROJECT-01-STEP-04-SCIM-PATCH-HANDLER-IMPLEMENTATION-REVIEW.png)

![PATCH handler fix](../evidence/02-scim-api/PROJECT-01-STEP-05-SCIM-PATCH-HANDLER-FIX.png)

## Step 8 — Expose local Flask using ngrok

Okta is cloud-hosted and cannot call your computer's `127.0.0.1` address. ngrok provides a temporary public HTTPS forwarding address for the local service.

Install ngrok using the official ngrok installation instructions for Windows. Authenticate the ngrok agent locally using the token from your ngrok account dashboard. Treat that token as a credential; never paste it into a public file or screenshot.

Start the tunnel in a separate terminal:

```powershell
ngrok http 5000
```

Read the **Forwarding** HTTPS address in the ngrok terminal. Use that current address as the public base URL. Append `/scim/v2` for the SCIM base URL.

For example, if ngrok displays `https://example.ngrok-free.app`, the SCIM URL is:

```text
https://example.ngrok-free.app/scim/v2
```

Do not use the example hostname literally. Keep Flask and ngrok running for the Okta connector test and lifecycle operations.

Evidence:

![ngrok installation](../evidence/05-okta-integration/PROJECT-01-NGROK-INSTALLATION.png)

![ngrok public tunnel](../evidence/02-public-connectivity/P01-S06-Ngrok-Public-Tunnel-Established.png)

![ngrok dashboard](../evidence/02-public-connectivity/P01-S06-Ngrok-Dashboard-Page.webp)

**Security warning:** ngrok makes the local service reachable from the internet. The bearer token is an additional control, not a substitute for limiting exposure. Stop the tunnel when the exercise is finished.

## Step 9 — Validate public SCIM connectivity and authentication

Use the current ngrok URL plus `/scim/v2` in Okta. Validate that the tunnel reaches the running Flask process. When troubleshooting, distinguish:
- no request in the Flask terminal: investigate tunnel, URL and network reachability;
- HTTP 404: check the SCIM path;
- HTTP 401: check the Authorization header and matching server token;
- HTTP 5xx: inspect the Flask terminal for application errors.

Evidence:

![Public SCIM endpoint validation](../evidence/02-public-connectivity/P01-S07-Public-SCIM-Endpoint-Validation.png)

![Public connectivity and security validation](../evidence/02-public-connectivity/P01-S07-Public-SCIM-Connectivity-and-Security-Validation.webp)

## Step 10 — Create the Okta SCIM application

Sign in to your Okta admin console. In this lab the tenant was a trial organisation and the application was named **Enterprise IAM SCIM 2.0 Lab**.

Create the SCIM application/integration using the SCIM 2.0 Test App option available in the tenant:

1. Open **Applications** in the Okta Admin Console.
2. Choose the option to create an application integration.
3. Select the SCIM 2.0 Test App / relevant SCIM test integration offered by the tenant.
4. Name it `Enterprise IAM SCIM 2.0 Lab`.
5. Save the application.

This lab tested SCIM provisioning. It did not implement or validate SAML sign-on. The sign-on defaults visible on the application are not evidence of a working SAML integration.

Evidence:

![Okta application created](../evidence/05-okta-integration/P01-S08-Okta-SCIM-Application-Created.webp)

![Okta SCIM application created in tenant](../evidence/05-okta-integration/P01-S08-Okta-Private-SCIM-Integration-Created.webp)

![Okta sign-on defaults](../evidence/05-okta-integration/P01-S08-Okta-SCIM-App-SignOn-Defaults.webp)

## Step 11 — Configure the SCIM connector

Open the application's **Provisioning** configuration and edit the integration settings. Enter the current ngrok forwarding URL with the `/scim/v2` suffix as the SCIM base URL. Configure bearer-token authentication using the same secret as the Flask service.

Use the field names shown by your tenant; Okta's exact page labels can vary by integration type and product UI version.

| Connector setting | Value / selection |
|---|---|
| SCIM Base URL | Current ngrok HTTPS URL + `/scim/v2` |
| Authentication | OAuth Bearer Token / HTTP bearer token option offered by the test app |
| Token | Same value as local `SCIM_TOKEN` |
| User identifier | `userName`, where this field is offered |

Save the settings and run **Test Connector Configuration** / the connector verification action.

A successful verification shows that Okta can reach the SCIM service and authenticate. In this project, the first authentication attempt failed; after correcting the token/configuration the connector verification succeeded.

Evidence:

![SCIM authentication failure during troubleshooting](../evidence/05-okta-integration/P01-S09-Okta-SCIM-Authentication-Failure.webp)

![Bearer-token code review](../evidence/05-okta-integration/P01-S10-Bearer-Token-Authentication-Code-Review.webp)

![Okta SCIM authentication success](../evidence/05-okta-integration/P01-S10-Okta-SCIM-API-Authentication-Success.webp)

> **Credential hygiene:** the original ngrok authentication screenshot was removed from the public branch because it exposed an authentication credential. Rotate/revoke that ngrok token in your ngrok dashboard; removing the image from the current branch does not remove it from earlier Git history. Only add a redacted replacement after rotation.

## Step 12 — Enable provisioning capabilities

In the application, open the **Provisioning** section. Enable the capabilities used in the exercise. The tested lifecycle actions were:

- **Create Users**
- **Update User Attributes**
- **Deactivate Users**

Password synchronisation was left disabled. The application configuration also displayed connector capabilities discovered during testing; do not infer that every displayed capability is fully implemented simply because a connector advertises or detects it.

Evidence:

![Okta provisioning capabilities](../evidence/05-okta-integration/PROJECT-01-STEP-09-OKTA-PROVISIONING-CAPABILITIES.png)

![Okta joiner, mover and leaver enabled](../evidence/05-okta-integration/PROJECT-01-STEP-10-OKTA-JOINER-MOVER-LEAVER-ENABLED.png)

![Okta to app provisioning configuration](../evidence/05-okta-integration/PROJECT-01-STEP-11-OKTA-TO-APP-PROVISIONING-CONFIGURATION.png)

## Step 13 — Joiner: provision a new user

Use an Okta test user permitted by the trial tenant. The lab used **Amina Yusuf** with username `amina.yusuf` and a tenant-approved email address. Some Okta trial orgs restrict user email addresses to an allowed domain; use an address accepted by your own tenant.

1. Open the SCIM test application's **Assignments** tab.
2. Assign the test user to the application.
3. Watch the Flask terminal for the incoming SCIM request.
4. Verify that the service returns **201 Created** and logs the created user.
5. Confirm that the user appears in the downstream data returned by the API.

The expected lifecycle request is a `POST /scim/v2/Users` with a JSON SCIM User representation containing at least a `userName`. The service validates the required field, checks for an existing username, generates an ID, stores the user and returns the created representation.

Evidence:

![Okta user assignment](../evidence/05-okta-integration/PROJECT-01-STEP-12-OKTA-JOINER-USER-ASSIGNMENT.png)

![Joiner user created](../evidence/06-lifecycle-testing/PROJECT-01-STEP-10-JOINER-USER-CREATED.png)

## Step 14 — Mover: update user attributes

Change a mapped attribute for the test identity in Okta. The lab's recorded scenario changed the user from Finance to IT and changed the job title from Finance Analyst to IAM Engineer.

1. Open the test user profile in Okta.
2. Update the department/title fields used in the application's profile mapping.
3. Save the profile change.
4. Inspect the Flask request log.
5. Verify the target user now has the new attributes.

The observed update in this lab returned **200 OK**. The application supports both `PUT` replacement and a selected `PATCH` implementation on the user resource route; follow the actual method and payload shown by your Okta connector log rather than assuming all integrations use the same method.

Evidence:

![Mover attribute update](../evidence/06-lifecycle-testing/PROJECT-01-STEP-13-SCIM-MOVER-ATTRIBUTE-UPDATE-SUCCESS.png)

## Step 15 — Leaver: deactivate the downstream user

The service's user PATCH route handles the `active` attribute. For the supported payload, the operation sets `active` to false and returns the updated resource with **200 OK**.

The lab's direct validation used the SCIM PATCH semantics:

```json
{
  "Operations": [
    {
      "op": "replace",
      "path": "active",
      "value": false
    }
  ]
}
```

The equivalent request path is:

```text
PATCH /scim/v2/Users/{user_id}
```

The user ID must be the current ID returned by the service. Do not reuse an ID from an earlier server process: the store is in memory and an application restart clears all resource IDs.

In the recorded exercise an initial attempt encountered the in-memory-store reset after the Flask server was restarted. The user was provisioned again to obtain a current ID, then deactivated successfully. This is an important limitation and troubleshooting observation.

Evidence:

![Leaver PATCH request](../evidence/06-lifecycle-testing/PROJECT-01-STEP-14-SCIM-LEAVER-PATCH-REQUEST.png)

![SCIM user deactivation verified](../evidence/06-lifecycle-testing/PROJECT-01-STEP-15-SCIM-USER-DEACTIVATION-VERIFIED.png)

![Okta user deactivation status](../evidence/06-lifecycle-testing/PROJECT-01-STEP-16-OKTA-USER-DEACTIVATION-STATUS.png)

## Step 16 — Run automated tests

Stop the Flask process only if required; pytest uses Flask's in-process test client and does not require a live ngrok tunnel.

From the project root with the virtual environment active:

```powershell
pytest -v
```

The test suite in `tests/test_scim.py` checks:
1. health endpoint returns HTTP 200;
2. unauthenticated SCIM user listing returns HTTP 401;
3. joiner user creation returns HTTP 201 and the expected profile;
4. mover PUT updates title and department;
5. leaver PATCH sets `active` to false;
6. group creation returns HTTP 201.

The recorded evidence shows six tests passing. Re-run the tests on your own checkout to validate your current code.

![Automated SCIM tests passed](../evidence/06-lifecycle-testing/PROJECT-01-STEP-13-AUTOMATED-SCIM-TESTS-PASSED.png)

## Step 17 — Generate deployment configuration with Terraform

Terraform is used here to write a JSON configuration file; it does not create the Flask server, cloud resources or the Okta integration.

The configuration is defined by:

- `terraform/versions.tf`: Terraform minimum version and HashiCorp Local provider constraint;
- `terraform/variables.tf`: project name, environment, SCIM URL and local port;
- `terraform/main.tf`: `local_file` resource writes `deployment/scim-lab-config.json`;
- `terraform/outputs.tf`: prints the generated file path and configured SCIM endpoint.

From the repository root:

```powershell
Set-Location terraform
terraform init
terraform fmt -check
terraform validate
terraform plan
terraform apply
```

At the approval prompt, inspect the plan and type `yes` to apply it.

**Command explanation**

- `terraform init` downloads the required provider and initialises the working directory.
- `terraform fmt -check` checks formatting without rewriting the files.
- `terraform validate` checks the configuration structure and internal consistency.
- `terraform plan` previews the local file operation.
- `terraform apply` creates or updates the generated JSON file.

Return to the project root and inspect the result:

```powershell
Set-Location ..
Get-Content deployment/scim-lab-config.json
```

The output includes project metadata, the configured SCIM endpoint, port, protocol, identity provider, runtime and authentication method. Do not insert secrets into this generated file.

Evidence:

![Terraform version validation](../evidence/04-terraform/PROJECT-01-TERRAFORM-VERSION-VALIDATION.png)

![Terraform validate and apply](../evidence/04-terraform/PROJECT-01-STEP-08-TERRAFORM-VALIDATE-AND-APPLY.png)

## Step 18 — Review Git, commit and push

Before staging, check that secrets, virtual environments, caches, Terraform state and local variable files are ignored:

```powershell
Set-Location C:\Projects\okta-scim-identity-lifecycle
git status
git diff
git check-ignore .env
```

Stage the documentation, code or evidence you intend to publish:

```powershell
git add README.md docs application tests terraform deployment evidence .gitignore requirements.txt
git diff --staged
git status
```

Commit a coherent unit of work:

```powershell
git commit -m "Complete Project 01 SCIM lifecycle lab documentation"
```

Push to GitHub:

```powershell
git push origin main
```

If Git rejects the push because the remote branch contains newer commits, do not force-push. Fetch and integrate the remote work first:

```powershell
git pull --rebase origin main
git push origin main
```

If conflicts appear, inspect and resolve them deliberately before continuing. The GitHub repository for this project is:

[https://github.com/yomiwumip/okta-scim-lifecycle-lab](https://github.com/yomiwumip/okta-scim-lifecycle-lab)

See [Git and GitHub workflow](docs/07-git-and-github-workflow.md) for further command explanations.

---

# Results and validation

| Area | Demonstration / observed result |
|---|---|
| Local service | Flask health endpoint returned running |
| Authentication | Protected SCIM request rejected without a valid bearer token |
| Connector verification | Okta connector authentication succeeded after configuration correction |
| Joiner | Okta assignment triggered SCIM user creation; HTTP 201 observed |
| Mover | User profile attributes updated; HTTP 200 observed |
| Leaver | User deactivation set `active=false`; HTTP 200 observed for PATCH |
| Automated tests | Six pytest tests passed in the captured evidence |
| Terraform | Validate/plan/apply completed and generated deployment JSON |

## Troubleshooting notes from this build

| Symptom | Likely cause to check | Resolution |
|---|---|---|
| Okta reports 401 Unauthorized | Token mismatch or missing Authorization header | Confirm local `SCIM_TOKEN` and the token configured in Okta match; never print the token |
| Okta reports 404 | Incorrect SCIM base URL | Include the full `/scim/v2` path |
| Okta cannot connect | Flask or ngrok is not running, or URL has changed | Start Flask, start the tunnel and update Okta to the current forwarding URL |
| User ID returns 404 after server restart | In-memory dictionaries were cleared | Reprovision the test identity to obtain a new ID; persistent storage is a future enhancement |
| Duplicate username returns 409 | User with same username remains in the current in-memory store | Query the users endpoint or restart only when appropriate for a disposable lab |
| Port 5000 is unavailable | Another process is already listening | Identify and stop the old lab process before restarting |
| Terraform cannot download provider | Network, provider registry or proxy issue | Check connectivity and rerun `terraform init` |

---

# Security and production-readiness review

### Controls demonstrated
- Protected SCIM routes require a bearer token.
- The token is supplied by an environment variable and stored locally in `.env`.
- `.gitignore` excludes `.env`, virtual environments, Python caches, Terraform state, plan files and `terraform.tfvars`.
- Public tunnel exposure is temporary and intended for a controlled lab.

### Gaps before production use
- Replace in-memory dictionaries with a durable database and transactional persistence.
- Implement and test complete SCIM 2.0 behaviour, filtering, pagination, PATCH semantics, error handling and conformance.
- Use a managed secret store and rotation process for credentials.
- Deploy behind a production ingress layer with TLS, rate limiting, network restrictions and monitored access.
- Add structured audit events, retention, alerting and operational monitoring.
- Use a production WSGI server rather than Flask's development server.
- Add integration tests against the actual Okta connector for all supported operations.
- Review privacy, retention and access controls for identity attributes.

## Supporting engineering documents

- [Architecture and design](docs/01-architecture-and-design.md)
- [Environment setup](docs/02-environment-setup.md)
- [SCIM API implementation](docs/03-scim-api-implementation.md)
- [Security and authentication](docs/04-security-and-authentication.md)
- [Terraform implementation](docs/05-terraform-implementation.md)
- [Testing and validation](docs/06-testing-and-validation.md)
- [Git and GitHub workflow](docs/07-git-and-github-workflow.md)
- [Terraform notes](terraform/README.md)

## Learning outcomes demonstrated

Okta application provisioning configuration, SCIM 2.0 resource handling, Python Flask API development, bearer-token authentication, ngrok-based connectivity for a cloud-to-local integration, Joiner–Mover–Leaver validation, pytest, Terraform configuration generation, Git workflows, evidence capture and security limitation analysis.
