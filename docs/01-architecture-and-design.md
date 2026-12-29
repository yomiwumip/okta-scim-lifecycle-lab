# Architecture and Design

## Purpose

This document describes the design of the Okta SCIM 2.0 IAM lifecycle lab. The implementation is a functional demonstration of identity provisioning, not a production service.

## Logical architecture

```mermaid
flowchart LR
    HR[Identity change / administrator] --> OKTA[Okta IdP]
    OKTA -->|SCIM 2.0| TUNNEL[Development tunnel]
    TUNNEL --> API[Flask SCIM API]
    API --> AUTH[Bearer token validation]
    AUTH --> HANDLER[SCIM resource handlers]
    HANDLER --> STORE[(In-memory user store)]
    TF[Terraform Local provider] --> CONFIG[deployment/scim-lab-config.json]
```

## Trust boundaries

1. Okta is the upstream identity provider.
2. The public tunnel exposes the local development service to Okta. It is not a production ingress control.
3. The Flask API validates the bearer token before processing protected requests.
4. The in-memory store is process-local and is not durable.

## Lifecycle flows

### Joiner

Okta sends a SCIM user creation request. The API authenticates the request, processes the user representation and returns a SCIM response.

### Mover

Okta sends an update request when mapped user attributes change. The API updates the resource attributes and returns the updated representation or a success response.

### Leaver

Okta sends a partial update setting the SCIM `active` attribute to `false`. The lab demonstrates deactivation rather than requiring physical deletion of the resource.

## Terraform design

Terraform uses the HashiCorp Local provider and a local file resource to generate `deployment/scim-lab-config.json`. Variables define the lab name, environment, endpoint and application port. Outputs expose the generated path and configured endpoint.

This is configuration generation only. Terraform does not provision a VM, container platform, cloud network, database or Okta application.

## Design limitations

- User data is stored in memory and is lost when the Flask process restarts.
- The tunnel URL may change and must match the URL configured in Okta.
- The lab demonstrates selected SCIM operations; full protocol conformance requires broader testing.
- Production use requires durable storage, hardened ingress, managed secrets, monitoring, resilience and operational controls.
