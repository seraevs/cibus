# Network Outputs
output "hub_vnet_id" {
  description = "ID of the hub VNet"
  value       = module.network.hub_vnet_id
}

output "spoke_vnet_id" {
  description = "ID of the spoke VNet"
  value       = module.network.spoke_vnet_id
}

output "aks_subnet_id" {
  description = "ID of the AKS subnet"
  value       = module.network.aks_subnet_id
}

# AKS Outputs
output "aks_cluster_name" {
  description = "Name of the AKS cluster"
  value       = module.aks.cluster_name
}

output "aks_cluster_id" {
  description = "ID of the AKS cluster"
  value       = module.aks.cluster_id
}

output "aks_kube_config" {
  description = "Kubeconfig for AKS cluster"
  value       = module.aks.kube_config
  sensitive   = true
}

# Monitoring Outputs
output "log_analytics_workspace_id" {
  description = "ID of the Log Analytics workspace"
  value       = module.monitoring.workspace_id
}

output "application_insights_instrumentation_key" {
  description = "Application Insights instrumentation key"
  value       = module.monitoring.instrumentation_key
  sensitive   = true
}

# DNS Outputs
output "private_dns_zone_id" {
  description = "ID of the private DNS zone"
  value       = module.dns.dns_zone_id
}
