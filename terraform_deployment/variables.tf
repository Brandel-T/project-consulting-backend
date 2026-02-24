variable "subscription_id" {
  type        = string
  description = "Subscription ID for hsalbsig"
  sensitive   = true
}

variable "environment" {
  type        = string
  description = "Environment name (e.g., development, production)"
  default     = "development"
}

variable "project_name" {
  type        = string
  description = "Project name"
  default     = "Cintellic"
}

variable "apim_publisher_name" {
  type        = string
  description = "Publisher name for API Management"
  default     = "Cintellic"
}

variable "apim_publisher_email" {
  type        = string
  description = "Publisher email for API Management"
  sensitive = true
}

variable "db_server_username" {
  type        = string
  description = "Username for the MS SQL database administrator"
  default     = "azureuser"
}

variable "db_server_password" {
  type        = string
  description = "Password for the MS SQL database administrator"
  sensitive   = true
}

variable "sql_database_name" {
  type        = string
  description = "DB Name"
  default     = "project-consulting-db"
}

variable "sql_server_fqdn" {
  description = "SQL Hostname"
  type        = string
  default     = "project-consulting-mssqlserver.database.windows.net"
}