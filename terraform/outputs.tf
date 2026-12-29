output "deployment_config_path" {
  description = "Path to the generated SCIM deployment configuration."
  value       = local_file.scim_deployment_config.filename
}

output "scim_endpoint" {
  description = "Configured SCIM API endpoint."
  value       = var.scim_base_url
}
