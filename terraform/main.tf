resource "local_file" "scim_deployment_config" {
  filename = "${path.module}/../deployment/scim-lab-config.json"

  content = jsonencode({
    project_name      = var.project_name
    environment       = var.environment
    scim_base_url     = var.scim_base_url
    application_port  = var.application_port
    protocol          = "SCIM 2.0"
    identity_provider = "Okta"
    api_runtime       = "Python Flask"
    authentication    = "Bearer token"
    managed_by        = "Terraform"
  })
}
