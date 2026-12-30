# Architecture and Design

## Purpose
This document explains the components and trust boundaries in the Okta SCIM 2.0 lifecycle lab. The service is a functional development demonstration, not a production deployment.

## Architecture

![Project 01 architecture](images/project-01-scim-architecture.png)

```mermaid
flowchart LR
    A[Administrator / identity change] --> B[Okta IdP]
    B -->|SCIM 2.0 HTTPS| C[ngrok public tunnel]
    C --> D[Flask API on 127.0.0.1:5000]
    D --> E[Bearer token validation]
    E --> F[Users and Groups handlers]
    F --> G[(In-memory dictionaries)]
    H[Terraform Local provider] --> I[deployment/scim-lab-config.json]
```

## Trust boundaries
1. Okta is the upstream identity provider.
2. ngrok exposes the local development service to the internet for the integration test.
3. Flask validates a bearer token before processing protected SCIM requests.
4. User and group data exist only in the current process.
5. Terraform generates local metadata and is not part of the live SCIM request path.

## Lifecycle flows

### Joiner
Okta sends a SCIM user-create request. The API validates the token, checks that `userName` is present, generates an ID and stores the user.

### Mover
Okta sends an update when mapped profile attributes change. The lab supports PUT replacement and selected PATCH operations on the user resource.

### Leaver
The user resource can be deactivated by setting `active=false`. The lifecycle exercise verified this state on the SCIM resource.

## Terraform design
Terraform uses the HashiCorp Local provider and a `local_file` resource to generate `deployment/scim-lab-config.json`. It does not provision cloud infrastructure or manage Okta application settings.

## Design limitations
- Process restarts clear in-memory user and group records.
- The ngrok temporary public URL can change.
- The service implements selected SCIM operations rather than full SCIM conformance.
- Production use requires persistent storage, managed secrets, hardened ingress, monitoring, audit and resilience controls.
