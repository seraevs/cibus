resource "azurerm_kubernetes_cluster" "main" {
  name                = var.cluster_name
  location            = var.location
  resource_group_name = var.resource_group_name
  dns_prefix          = var.dns_prefix
  kubernetes_version  = var.kubernetes_version

  # Use system-assigned managed identity (recommended over service principal)
  identity {
    type = "SystemAssigned"
  }

  default_node_pool {
    name                = "default"
    node_count          = var.node_count
    vm_size             = var.vm_size
    vnet_subnet_id      = var.subnet_id
    enable_auto_scaling = true
    min_count           = var.node_count
    max_count           = var.node_count + 2
    
    # Enable node security features
    upgrade_settings {
      max_surge = "33%"
    }
  }

  network_profile {
    network_plugin     = "azure"
    network_policy     = "azure"
    service_cidr       = "172.16.0.0/16"
    dns_service_ip     = "172.16.0.10"
    load_balancer_sku  = "standard"
    outbound_type      = "userDefinedRouting"
  }

  # Enable Azure AD integration for RBAC
  azure_active_directory_role_based_access_control {
    managed            = true
    azure_rbac_enabled = true
  }

  # Enable private cluster for security
  private_cluster_enabled = true

  # Enable monitoring
  oms_agent {
    log_analytics_workspace_id = var.log_analytics_workspace_id
  }

  # Security features
  local_account_disabled = false # Set to true in production after setting up Azure AD auth

  tags = var.tags

  # TODO: Configure Azure Key Vault integration for secrets management
  # key_vault_secrets_provider {
  #   secret_rotation_enabled = true
  # }
}

# Role assignment for AKS to pull images from ACR
# TODO: Create Azure Container Registry and assign AcrPull role
# resource "azurerm_role_assignment" "aks_acr" {
#   principal_id         = azurerm_kubernetes_cluster.main.kubelet_identity[0].object_id
#   role_definition_name = "AcrPull"
#   scope                = azurerm_container_registry.main.id
# }
