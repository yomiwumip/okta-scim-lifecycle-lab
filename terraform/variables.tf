variable "project_name" {
  description = "Name of the SCIM engineering lab."
  type        = string
  default     = "Enterprise IAM SCIM 2.0 Lab"
}

variable "environment" {
  description = "Deployment environment."
  type        = string
  default     = "development"
}

variable "scim_base_url" {
  description = "Public SCIM API base URL."
  type        = string
  default     = "https://richly-jukebox-empty.ngrok-free.dev/scim/v2"
}

variable "application_port" {
  description = "Local Flask application port."
  type        = number
  default     = 5000
}
