# Terraform Implementation

## Purpose
Terraform generates a local deployment metadata file for the SCIM lab. It does not provision cloud resources, create the Flask service or configure the Okta tenant.

## Files

| File | Responsibility |
|---|---|
| `versions.tf` | Requires Terraform >= 1.5.0 and HashiCorp Local provider ~> 2.5 |
| `variables.tf` | Project name, environment, SCIM base URL and local port |
| `main.tf` | Uses `local_file` to write `deployment/scim-lab-config.json` |
| `outputs.tf` | Prints the generated file path and SCIM endpoint |
| `terraform.tfvars.example` | Example variable overrides; no secrets |
| `.terraform.lock.hcl` | Records the selected provider dependency version |

## Configuration resource
The `local_file.scim_deployment_config` resource writes JSON generated from Terraform variables. Metadata includes project name, environment, SCIM base URL, application port, protocol, identity provider, runtime, authentication type and management label. Do not add bearer tokens or other secrets to this file.

## Run Terraform
From the project root in PowerShell:

```powershell
Set-Location terraform
terraform init
terraform fmt -check
terraform validate
terraform plan
terraform apply
```

Review the plan. At the apply confirmation prompt, type `yes`.

Then inspect the generated file:

```powershell
Set-Location ..
Get-Content deployment/scim-lab-config.json
```

## Command purpose
- `init`: initialises the working directory and installs the Local provider.
- `fmt -check`: verifies formatting without modifying source files.
- `validate`: checks syntax and internal consistency.
- `plan`: previews the local file operation.
- `apply`: performs the planned local file operation.

## State and generated files
Terraform state and the `.terraform/` directory are excluded from Git. The provider lock file is committed. Review generated metadata before publishing and ensure the endpoint is current and contains no secrets.

## Limitations
Only the Terraform Local provider is used. No cloud infrastructure, Okta app, identity workflow, network component or database is managed by this configuration.
