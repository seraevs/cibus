terraform {
  required_version = ">= 1.5.0"
  
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.80"
    }
  }

  # TODO: Configure backend for state management (e.g., Azure Storage Account)
  # backend "azurerm" {
  #   resource_group_name  = "terraform-state-rg"
  #   storage_account_name = "tfstate<unique>"
  #   container_name       = "tfstate"
  #   key                  = "cibus.terraform.tfstate"
  # }
}

provider "azurerm" {
  features {
    resource_group {
      prevent_deletion_if_contains_resources = false
    }
  }
}

# Resource Group
resource "azurerm_resource_group" "main" {
  name     = var.resource_group_name
  location = var.location

  tags = var.tags
}

# Hub-Spoke Network Module
module "network" {
  source = "./modules/network"

  resource_group_name = azurerm_resource_group.main.name
  location            = azurerm_resource_group.main.location
  hub_vnet_name       = var.hub_vnet_name
  hub_address_space   = var.hub_address_space
  spoke_vnet_name     = var.spoke_vnet_name
  spoke_address_space = var.spoke_address_space
  firewall_placeholder_ip = var.firewall_placeholder_ip
  
  tags = var.tags
}

# AKS Module
module "aks" {
  source = "./modules/aks"

  resource_group_name     = azurerm_resource_group.main.name
  location                = azurerm_resource_group.main.location
  cluster_name            = var.aks_cluster_name
  dns_prefix              = var.aks_dns_prefix
  subnet_id               = module.network.aks_subnet_id
  kubernetes_version      = var.kubernetes_version
  node_count              = var.node_count
  vm_size                 = var.vm_size
  
  tags = var.tags
}

# Log Analytics Workspace for Monitoring
module "monitoring" {
  source = "./modules/monitoring"

  resource_group_name      = azurerm_resource_group.main.name
  location                 = azurerm_resource_group.main.location
  log_analytics_name       = var.log_analytics_name
  aks_cluster_id           = module.aks.cluster_id
  application_insights_name = var.application_insights_name
  
  tags = var.tags
}

# Private DNS Zone Module
module "dns" {
  source = "./modules/dns"

  resource_group_name = azurerm_resource_group.main.name
  dns_zone_name       = var.private_dns_zone_name
  vnet_ids            = [module.network.spoke_vnet_id]
  dns_records         = var.dns_records
  
  tags = var.tags
}
