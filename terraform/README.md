# Terraform — SCIM 2.0 Lab

This configuration uses Terraform and the HashiCorp Local provider to
generate a repeatable deployment configuration for the local SCIM lab.

It manages the deployment metadata file at:
deployment/scim-lab-config.json

It does not provision cloud infrastructure or manage the Okta application.
The SCIM API itself is implemented in Python Flask.
