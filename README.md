# Okta SCIM 2.0 — IAM Identity Lifecycle Automation Lab

> **Portfolio project:** Enterprise IAM engineering | Identity lifecycle automation | SCIM 2.0 | Okta | Python Flask | Terraform  
> **Status:** Functional engineering demonstration. Not production-ready.

## Project overview

This lab demonstrates how an identity provider can automate the lifecycle of identities in a downstream application using the System for Cross-domain Identity Management (SCIM) 2.0 standard.

Okta is the identity provider (IdP). A Python Flask service exposes a SCIM 2.0 API. When a user is assigned, updated or deactivated in Okta, Okta sends SCIM requests to the service. The service authenticates the request, processes the SCIM operation and returns a response.

The lab covers the three core identity lifecycle events:

- **Joiner:** create a user in the target application.
- **Mover:** update user attributes when their role or department changes.
- **Leaver:** deactivate the user's account when access is no longer required.

Terraform is included to generate a repeatable deployment configuration file using the HashiCorp Local provider. **It does not provision cloud infrastructure or configure the Okta application.**

## Business problem

Manual identity administration can create delays, inconsistent account attributes and excessive access risk. If joiner, mover and leaver activities depend on tickets and manual updates, an account may not be created on time, a role change may not be reflected in access, or a leaver may retain access longer than intended.

This project demonstrates a standards-based integration that lets the identity provider send lifecycle changes to a target service through a consistent API.

## Objectives

1. Implement a SCIM 2.0 API endpoint in Python Flask.
2. Protect SCIM requests with bearer-token authentication.
3. Integrate the API with an Okta SCIM 2.0 application.
4. Demonstrate user creation, attribute updates and deactivation.
5. Use Terraform to generate a repeatable lab deployment configuration.
6. Validate the implementation with API tests and observable request/response evidence.
7. Document the engineering workflow, limitations and production improvements.

## Detailed documentation

The root README is the project landing page. Detailed engineering notes are maintained separately:

| Document | Contents |
|---|---|
| [Architecture and design](docs/01-architecture-and-design.md) | Architecture, request flow, trust boundaries and design decisions |
| [Environment setup](docs/02-environment-setup.md) | Local development environment and dependencies |
| [SCIM API implementation](docs/03-scim-api-implementation.md) | Flask service and SCIM API implementation |
| [Git and GitHub workflow](docs/07-git-and-github-workflow.md) | Git commands, purpose, syntax and when to use them |
| [Terraform implementation](terraform/README.md) | Terraform Local provider configuration and outputs |

## Architecture and request flow

```mermaid
flowchart LR
    A[Administrator / HR identity change] --> B[Okta Identity Provider]
    B -->|SCIM 2.0 HTTPS request| C[Public tunnel endpoint]
    C -->|Forward request| D[Python Flask SCIM API]
    D --> E[Bearer token validation]
    E --> F[SCIM resource handler]
    F --> G[(In-memory user store)]
    F -->|SCIM response| B
    H[Terraform Local provider] -->|Generates deployment JSON| I[deployment/scim-lab-config.json]
    I -. configuration reference .-> D
```

### Components and responsibilities

| Component | Responsibility |
|---|---|
| Okta | Source identity provider; initiates provisioning requests |
| SCIM 2.0 | Standard protocol and resource model for identity provisioning |
| Public tunnel | Makes the local development API reachable by the Okta tenant |
| Flask | Hosts the SCIM API routes and request handlers |
| Bearer token | Authenticates requests to the lab API |
| In-memory store | Holds user records during the running process |
| Terraform Local provider | Generates the deployment configuration JSON |
| Pytest | Runs automated tests for application behaviour |
| Git and GitHub | Track and publish source code and documentation |

## Repository structure

```text
okta-scim-lifecycle-lab/
├── application/
│   ├── authentication.py       # Bearer-token authentication
│   └── scim_server.py          # Flask SCIM API and resource handlers
├── deployment/
│   ├── README.md               # Generated configuration guidance
│   └── scim-lab-config.json    # Terraform-generated lab configuration
├── docs/
│   ├── 02-environment-setup.md # Local environment setup
│   └── 03-scim-api-implementation.md
├── terraform/
│   ├── versions.tf             # Terraform and provider requirements
│   ├── variables.tf            # Configurable lab inputs
│   ├── main.tf                 # Local file resource
│   ├── outputs.tf              # Useful deployment outputs
│   ├── terraform.tfvars.example
│   ├── .terraform.lock.hcl     # Provider dependency lock file
│   └── README.md
├── tests/
│   └── test_scim.py            # Automated SCIM tests
├── .gitignore                  # Excludes secrets and generated local files
├── requirements.txt            # Python dependencies
└── README.md
```

## Implementation stages and evidence

Evidence is kept in one `evidence/` directory, grouped by project stage. Screenshots should be saved in the named folders and embedded directly below the stage they prove. Do not scatter screenshots across the repository root or unrelated folders.

> The image links below are planned evidence locations. Add the corresponding screenshot files before treating the visual evidence as complete.

### Stage 1 — Environment and prerequisites

**Purpose:** establish a repeatable local Python development environment and install the application dependencies.

**Evidence folder:** `evidence/01-environment/`

<!-- Screenshot slot: add the reviewed image file at this path to display it here. -->
![Environment setup evidence](evidence/01-environment/PROJECT-01-STEP-01-ENVIRONMENT-SETUP.png)

### Stage 2 — SCIM API implementation

**Purpose:** implement the SCIM service and its user resource operations.

The SCIM service is implemented in `application/scim_server.py`. The API base path used in the lab is:

`/scim/v2`

**Evidence folder:** `evidence/02-scim-api/`

<!-- Add reviewed SCIM API screenshots here, in implementation order. -->

### Stage 3 — API authentication

**Purpose:** ensure that SCIM requests carry the expected bearer token before the application processes them.

The token is loaded from local environment configuration. The token itself must never be committed or shown in screenshots.

**Evidence folder:** `evidence/03-authentication/`

<!-- Add reviewed authentication screenshots here, ensuring no token is visible. -->

### Stage 4 — Terraform configuration

**Purpose:** use Terraform to generate the lab deployment metadata consistently.

The configuration uses the HashiCorp Local provider and a `local_file` resource. Inputs are declared in `variables.tf`, the generated JSON is defined in `main.tf`, and useful values are exposed through `outputs.tf`.

Typical workflow, run from the `terraform/` directory:

```powershell
terraform fmt
terraform init
terraform validate
terraform plan -out=.\scim-lab.tfplan
terraform apply .\scim-lab.tfplan
terraform output
```

| Command | Purpose | What success means |
|---|---|---|
| `terraform fmt` | Formats Terraform files consistently. | Files are formatted; Terraform may report changed filenames. |
| `terraform init` | Initialises the working directory and downloads providers. | Provider dependencies are ready. |
| `terraform validate` | Checks Terraform configuration syntax and internal consistency. | Configuration is valid; this does not prove the live application works. |
| `terraform plan -out=.\scim-lab.tfplan` | Calculates and saves the proposed changes. | Terraform has prepared an execution plan. |
| `terraform apply .\scim-lab.tfplan` | Applies the saved plan. | The declared local resource is created or updated. |
| `terraform output` | Displays declared Terraform outputs. | The generated configuration path and SCIM endpoint are displayed. |

**Important:** this Terraform implementation manages a local configuration file only. It is not a cloud landing zone, server deployment, Okta app provisioning or production infrastructure-as-code implementation.

**Evidence folder:** `evidence/04-terraform/`

<!-- Screenshot slot: add the reviewed image file at this path to display it here. -->
![Terraform validation and apply evidence](evidence/04-terraform/PROJECT-01-STEP-08-TERRAFORM-VALIDATE-APPLY.png)

### Stage 5 — Okta integration

**Purpose:** configure Okta to use the SCIM API as the target provisioning service and verify the connection.

The lab uses an Okta SCIM 2.0 application with bearer-token authentication. The provisioning capabilities enabled for the demonstration are user creation, attribute updates and deactivation.

**Evidence folder:** `evidence/05-okta-integration/`

<!-- Add reviewed Okta integration and successful credential verification screenshots here. -->

### Stage 6 — Identity lifecycle testing

**Purpose:** demonstrate the joiner, mover and leaver workflows end to end.

#### 6.1 Joiner — create a user

1. Assign the test identity to the Okta SCIM application.
2. Okta sends a SCIM `POST /scim/v2/Users` request.
3. The Flask service creates the user resource and returns a successful response.
4. Confirm the user record and request log.

**Expected evidence:** successful SCIM user creation (HTTP 201).

#### 6.2 Mover — update user attributes

1. Change a test user's department, title or another mapped attribute in Okta.
2. Okta sends a SCIM `PUT` or `PATCH` request.
3. The Flask service updates the corresponding SCIM resource.
4. Confirm the updated attributes.

**Expected evidence:** successful update request (HTTP 200) and the changed attributes.

#### 6.3 Leaver — deactivate a user

1. Deactivate or unassign the test identity using the configured Okta lifecycle workflow.
2. Okta sends a SCIM `PATCH` request setting the user's `active` attribute to `false`.
3. The Flask service updates the user resource.
4. Confirm that the resource remains present but is inactive.

**Expected evidence:** successful deactivation request (HTTP 200) and `active: false`.

**Evidence folder:** `evidence/06-lifecycle-testing/`

<!-- Add reviewed joiner, mover and leaver images here in that order, each directly beneath its workflow. -->

## API and protocol notes

SCIM 2.0 represents users as resources and uses HTTP methods to perform lifecycle operations. In this lab, the principal operations are:

| Operation | Typical HTTP method | Meaning |
|---|---|---|
| Create user | POST | Creates a new SCIM user resource |
| Read user | GET | Retrieves a SCIM user resource |
| Replace user | PUT | Replaces the user representation with the supplied representation |
| Partial update | PATCH | Applies specified changes, such as setting `active` to `false` |
| Delete | DELETE | Deletes a resource if the endpoint supports and permits it |

The exact supported routes and response behaviour are implemented in `application/scim_server.py`. Consult that source for the current implementation rather than assuming every SCIM capability is fully supported.

## Security considerations

- The bearer token is held in a local `.env` file and is excluded by `.gitignore`.
- Do not paste tokens, credentials or private tenant details into screenshots, issue reports or public documentation.
- Use a dedicated test identity and non-production tenant for the lab.
- The public tunnel is a development convenience, not a production ingress design.
- Rotate any token that has been exposed.
- The current in-memory data store is not durable and is not suitable for production identity records.

## Local setup

### Prerequisites

- Windows 11 or another supported development environment
- Python 3.12 or compatible Python version
- Git
- Terraform
- An Okta developer/trial tenant with SCIM provisioning capability
- A secure way to expose the local API to the Okta tenant during the lab

### Install Python dependencies

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

**What these commands do:**

| Command | Purpose |
|---|---|
| `python -m venv .venv` | Creates an isolated Python environment for this project. |
| ` .\.venv\Scripts\Activate.ps1` | Activates that environment in PowerShell. |
| `python -m pip install -r requirements.txt` | Installs the dependencies listed in the requirements file. |

### Configure local environment variables

Create a local `.env` file and define the bearer token expected by the application, using a securely generated value. Do not commit the file.

The application must be configured with the same token that is entered into the Okta SCIM application's authentication settings.

### Start the SCIM service

From the repository root, with the virtual environment active:

```powershell
python application/scim_server.py
```

Keep the service running while testing. If a public tunnel is used, run it in a separate terminal and configure Okta with the current public SCIM base URL.

## Testing

Run the automated tests from the repository root:

```powershell
pytest -v
```

This runs the tests in `tests/` and displays individual test outcomes. A passing local test suite does not, by itself, prove full SCIM protocol conformance or successful integration with every Okta provisioning scenario.

Record actual test output and integration evidence in the evidence folders. Do not report a test as passing unless it has been run successfully.

## Git and GitHub workflow

Git is the version-control system used to track project changes locally. GitHub hosts the remote repository. The commands below are the practical workflow used for this project.

### Check the current repository state

```powershell
git status
```

**Purpose:** shows the current branch and whether files are untracked, modified, staged or committed.

**When to use:** before staging, committing, merging or pushing.

### Review changes before staging

```powershell
git diff
```

**Purpose:** shows line-by-line changes to tracked files that have not yet been staged.

**When to use:** to review edits and catch accidental changes before committing.

### Stage selected files

```powershell
git add README.md
```

**Purpose:** places the README changes in Git's staging area.

**When to use:** when you want to stage one specific file. Use `git add .` to stage eligible changes throughout the current project directory, after checking `.gitignore`.

### Commit staged changes

```powershell
git commit -m "Document SCIM lifecycle lab"
```

**Purpose:** records the staged snapshot in local Git history with a descriptive message.

**When to use:** after completing a logical unit of work.

### Inspect configured remote repositories

```powershell
git remote -v
```

**Purpose:** displays the remote names and fetch/push URLs. In this project, `origin` refers to the GitHub repository.

**When to use:** to confirm that the local project points to the intended remote.

### Download remote history

```powershell
git fetch origin
```

**Purpose:** downloads remote commits and updates remote-tracking references such as `origin/main`, without merging them into the current branch.

**When to use:** before inspecting or integrating changes made on GitHub.

### Integrate remote changes

```powershell
git pull origin main
```

**Purpose:** fetches and integrates the remote `main` branch into the current branch.

**When to use:** before pushing when the remote branch may contain changes not present locally. Review and resolve any merge conflicts before continuing.

### Push local commits

```powershell
git push
```

**Purpose:** uploads local commits to the configured upstream branch.

**When to use:** after committing changes that should be published to GitHub. The first push for a branch may require `git push -u origin main` to set the upstream tracking relationship.

### Inspect commit history

```powershell
git log --oneline
```

**Purpose:** displays a compact list of commits and their messages.

**When to use:** to review project milestones and trace how the implementation evolved.

### Rename the current branch

```powershell
git branch -M main
```

**Purpose:** renames the current local branch to `main`. The `-M` option forces the rename if necessary.

**When to use:** when aligning a local branch name with the repository's default branch.

### Initialise a repository and connect it to GitHub

```powershell
git init
git remote add origin https://github.com/yomiwumip/okta-scim-lifecycle-lab.git
git fetch origin
```

**Purpose:** `git init` creates local Git metadata; `git remote add origin` records the remote URL; `git fetch origin` retrieves remote branch history.

**When to use:** when setting up version control for an existing local project and connecting it to an existing GitHub repository.

## Known limitations

1. **In-memory storage:** user data is lost when the Flask process restarts.
2. **Development tunnel:** the public tunnel is for lab connectivity, not production ingress.
3. **Terraform scope:** Terraform generates a local JSON configuration file; it does not provision the application runtime or Okta resources.
4. **Protocol coverage:** this lab demonstrates selected SCIM operations and should not be described as fully SCIM-conformant without a broader conformance test suite.
5. **Operational readiness:** production monitoring, audit retention, availability, rate limiting and operational recovery require further implementation.

## Production engineering roadmap

Before production use, the design would need at least:

- Persistent database storage with backups and recovery testing.
- Full SCIM schema, filtering, pagination, PATCH and error-response conformance tests.
- TLS termination and hardened network ingress.
- Managed secrets storage and token rotation.
- Structured audit events, monitoring, alerting and correlation IDs.
- Rate limiting, request validation and abuse protection.
- Deployment automation, health checks and rollback strategy.
- Resilience, performance and security testing.
- A documented operational support and incident-response model.

## Skills demonstrated

- Identity lifecycle management (Joiner, Mover, Leaver)
- Okta provisioning integration
- SCIM 2.0 API concepts and implementation
- REST API development with Python and Flask
- Bearer-token authentication
- Terraform configuration and provider management
- Automated testing with Pytest
- Git version control and GitHub collaboration
- Technical documentation and evidence-based validation
- Security awareness and production-readiness assessment

## Repository

[ yomiwumip/okta-scim-lifecycle-lab ](https://github.com/yomiwumip/okta-scim-lifecycle-lab)

