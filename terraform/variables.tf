# General Variables
variable "resource_group_name" {
  description = "Name of the resource group"
  type        = string
  default     = "cibus-devops-rg"
}

variable "location" {
  description = "Azure region for resources"
  type        = string
  default     = "eastus"
}

variable "tags" {
  description = "Tags to apply to all resources"
  type        = map(string)
  default = {
    Environment = "Production"
    Project     = "Cibus-Migration"
    ManagedBy   = "Terraform"
  }
}

# Network Variables
variable "hub_vnet_name" {
  description = "Name of the hub VNet"
  type        = string
  default     = "hub-vnet"
}

variable "hub_address_space" {
  description = "Address space for hub VNet"
  type        = list(string)
  default     = ["10.0.0.0/16"]
}

variable "spoke_vnet_name" {
  description = "Name of the spoke VNet"
  type        = string
  default     = "spoke-vnet"
}

variable "spoke_address_space" {
  description = "Address space for spoke VNet"
  type        = list(string)
  default     = ["10.1.0.0/16"]
}

variable "firewall_placeholder_ip" {
  description = "Placeholder IP for firewall in hub (for UDR)"
  type        = string
  default     = "10.0.1.4"
}

# AKS Variables
variable "aks_cluster_name" {
  description = "Name of the AKS cluster"
  type        = string
  default     = "cibus-aks-cluster"
}

variable "aks_dns_prefix" {
  description = "DNS prefix for AKS cluster"
  type        = string
  default     = "cibus-aks"
}

variable "kubernetes_version" {
  description = "Kubernetes version"
  type        = string
  default     = "1.28"
}

variable "node_count" {
  description = "Number of nodes in the default node pool"
  type        = number
  default     = 2
}

variable "vm_size" {
  description = "VM size for AKS nodes"
  type        = string
  default     = "Standard_D2s_v3"
}

# Monitoring Variables
variable "log_analytics_name" {
  description = "Name of the Log Analytics workspace"
  type        = string
  default     = "cibus-log-analytics"
}

variable "application_insights_name" {
  description = "Name of the Application Insights instance"
  type        = string
  default     = "cibus-app-insights"
}

# DNS Variables
variable "private_dns_zone_name" {
  description = "Name of the private DNS zone"
  type        = string
  default     = "cibus.internal"
}

variable "dns_records" {
  description = "DNS A records to create"
  type = map(object({
    name = string
    ip   = string
  }))
  default = {}
}
