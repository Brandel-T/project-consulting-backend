resource "azurerm_resource_group" "rg" {
  name     = "project_consulting_rg"
  location = "North Europe"

  tags = {
    environment  = var.environment
    project_name = var.project_name
  }
}

resource "azurerm_user_assigned_identity" "assigned-identity" {
  name                = "db-access-user-assigned-identity"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
}

resource "azurerm_data_factory" "datafactory" {
  name                = "project-consulting-adf"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name

  identity {
    type = "UserAssigned"
    identity_ids = [
      azurerm_user_assigned_identity.assigned-identity.id,
    ]
  }

  vsts_configuration {
    account_name    = "DEC-Azure"
    project_name    = "DEC-Azure"
    repository_name = "DEC-ADF"
    branch_name     = "main"
    root_folder     = "/"
    tenant_id       = data.azurerm_client_config.current.tenant_id
  }

  tags = azurerm_resource_group.rg.tags
}

data "azurerm_client_config" "current" {}

resource "azurerm_api_management" "apim" {
  name                = "project-consulting-apim"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
  publisher_name      = var.apim_publisher_name
  publisher_email     = var.apim_publisher_email
  sku_name            = "Consumption_0"
}

resource "azurerm_api_management_api" "apim-api" {
  name                = "project-consulting-api"
  api_management_name = azurerm_api_management.apim.name
  resource_group_name = azurerm_resource_group.rg.name
  revision            = "1"
  display_name        = "Project Consulting API"

  path      = "matching"
  protocols = ["https"]
}

resource "azurerm_api_management_backend" "api-backend" {
  name                = "project-consulting-apim-backend"
  resource_group_name = azurerm_resource_group.rg.name
  api_management_name = azurerm_api_management.apim.name
  protocol            = "http"
  url                 = "https://${azurerm_function_app_flex_consumption.function-app-flex-consumption.name}.azurewebsites.net/api"

  credentials {
    header = {
      "x-function-key" = azurerm_function_app_flex_consumption.function-app-flex-consumption.storage_access_key
    }
  }
}

resource "azurerm_api_management_api_operation" "api-POST" {
  operation_id        = "find-or-create-customer"
  api_name            = azurerm_api_management_api.apim-api.name
  api_management_name = azurerm_api_management.apim.name
  resource_group_name = azurerm_resource_group.rg.name
  display_name        = "POST  /matching"
  method              = "POST"
  url_template        = "/matching"

  request {
    description = "Request body (JSON)"
    representation {
      content_type = "application/json"
    }
  }

  response {
    status_code = 200
    description = "Successful response"
  }

  response {
    status_code = 400
    description = "Bad Request"
  }

  response {
    status_code = 500
    description = "Internal Server Error"
  }

  response {
    status_code = 403
    description = "Forbidden"
  }
}

resource "azurerm_api_management_api_operation" "api-GET-customers" {
  operation_id        = "GET-all-customers"
  api_name            = azurerm_api_management_api.apim-api.name
  api_management_name = azurerm_api_management.apim.name
  resource_group_name = azurerm_resource_group.rg.name
  display_name        = "GET /customers"
  method              = "GET"
  url_template        = "/customers"

  request {
    representation {
      content_type = "application/json"
    }
  }

  response {
    status_code = 200
    description = "Successful response"
  }

  response {
    status_code = 400
    description = "Bad Request"
  }

  response {
    status_code = 500
    description = "Internal Server Error"
  }

  response {
    status_code = 403
    description = "Forbidden"
  }
}

resource "azurerm_api_management_api_operation" "api-GET-customer-by-id" {
  operation_id        = "GET-customer-by-id"
  api_name            = azurerm_api_management_api.apim-api.name
  api_management_name = azurerm_api_management.apim.name
  resource_group_name = azurerm_resource_group.rg.name
  display_name        = "GET /customer/{customerId}"
  method              = "GET"
  url_template        = "/customer/{customerId}"

  template_parameter {
    name        = "customerId"
    type        = "integer"
    required    = true
    description = "The ID of the customer"
  }

  request {
    representation {
      content_type = "application/json"
    }
  }

  response {
    status_code = 200
    description = "Successful response"
  }

  response {
    status_code = 400
    description = "Bad Request"
  }

  response {
    status_code = 500
    description = "Internal Server Error"
  }

  response {
    status_code = 403
    description = "Forbidden"
  }
}

resource "azurerm_api_management_api_operation_policy" "api-operation-policy" {
  api_name            = azurerm_api_management_api.apim-api.name
  api_management_name = azurerm_api_management.apim.name
  resource_group_name = azurerm_resource_group.rg.name
  operation_id        = azurerm_api_management_api_operation.api-POST.operation_id

  xml_content = <<XML
    <policies>
      <inbound>
        <base />
        <set-backend-service base-url="https://${azurerm_function_app_flex_consumption.function-app-flex-consumption.default_hostname}/api" />
      </inbound>
      <backend>
        <base />
      </backend>
      <outbound>
        <base />
      </outbound>
      <on-error>
        <base />
      </on-error>
    </policies>
  XML
}

resource "azurerm_storage_account" "storage-account" {
  name                     = "projectconsultingstorage"
  resource_group_name      = azurerm_resource_group.rg.name
  location                 = azurerm_resource_group.rg.location
  account_tier             = "Standard"
  account_replication_type = "LRS"

  tags = azurerm_resource_group.rg.tags
}

resource "azurerm_storage_container" "storage-container" {
  name                  = "storage-container"
  storage_account_id    = azurerm_storage_account.storage-account.id
  container_access_type = "blob"
}

resource "azurerm_mssql_server" "db-server" {
  name                         = "project-consulting-mssqlserver"
  resource_group_name          = azurerm_resource_group.rg.name
  location                     = azurerm_resource_group.rg.location
  version                      = "12.0"
  administrator_login          = var.db_server_username
  administrator_login_password = var.db_server_password

  azuread_administrator {
    login_username = azurerm_user_assigned_identity.assigned-identity.name
    object_id      = azurerm_user_assigned_identity.assigned-identity.principal_id
  }
}

resource "azurerm_mssql_firewall_rule" "mssql-server-firewall-rule" {
  name             = "allow-azure-services"
  server_id        = azurerm_mssql_server.db-server.id
  start_ip_address = "0.0.0.0"
  end_ip_address   = "0.0.0.0"
}

resource "azurerm_mssql_database" "db" {
  name         = "project-consulting-db"
  server_id    = azurerm_mssql_server.db-server.id
  collation    = "SQL_Latin1_General_CP1_CI_AS"
  license_type = "LicenseIncluded"
  max_size_gb  = 2
  sku_name     = "Basic"

  lifecycle {
    prevent_destroy = false
  }

  tags = azurerm_resource_group.rg.tags
}

resource "azurerm_service_plan" "service-plan" {
  name                = "project-consulting-service-plan"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  os_type             = "Linux"
  sku_name            = "FC1"

  tags = azurerm_resource_group.rg.tags
}

resource "azurerm_function_app_flex_consumption" "function-app-flex-consumption" {
  name                = "project-consulting-function-app"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  service_plan_id     = azurerm_service_plan.service-plan.id

  storage_container_type      = "blobContainer"
  storage_container_endpoint  = "${azurerm_storage_account.storage-account.primary_blob_endpoint}${azurerm_storage_container.storage-container.name}"
  storage_authentication_type = "StorageAccountConnectionString"
  storage_access_key          = azurerm_storage_account.storage-account.primary_access_key
  runtime_name                = "python"
  runtime_version             = "3.11"
  maximum_instance_count      = 50
  instance_memory_in_mb       = 2048

  app_settings = {
    "MANAGED_IDENTITY_CLIENT_ID" = azurerm_user_assigned_identity.assigned-identity.client_id
    "SQL_DATABASE"               = var.sql_database_name
    "SQL_SERVER"                 = var.sql_server_fqdn
  }

  site_config {
    cors {
      allowed_origins = ["https://project-consulting-frontend.azurewebsites.net"]
    }
  }

  identity {
    type = "UserAssigned"
    identity_ids = [
      azurerm_user_assigned_identity.assigned-identity.id,
    ]
  }
}

# Front End Web App
resource "azurerm_service_plan" "asp-frontend" {
  name                = "frontend-asp"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
  os_type             = "Linux"
  sku_name            = "B1"
}

resource "azurerm_linux_web_app" "frontend-webapp" {
  name                = "project-consulting-frontend"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
  service_plan_id     = azurerm_service_plan.asp-frontend.id
  public_network_access_enabled = true

  site_config {
    always_on     = false
    http2_enabled = false

    application_stack {
      python_version = "3.11"
    }
  }
}

resource "azurerm_app_service_source_control" "sourcecontrol" {
  app_id             = azurerm_linux_web_app.frontend-webapp.id
  repo_url           = "https://github.com/danielsaiger1/project-consulting-frontend"
  branch             = "master"
  use_manual_integration = false
  use_mercurial      = false
}