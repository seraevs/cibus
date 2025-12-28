# Private DNS Zone
resource "azurerm_private_dns_zone" "main" {
  name                = var.dns_zone_name
  resource_group_name = var.resource_group_name

  tags = var.tags
}

# Link DNS Zone to VNets
resource "azurerm_private_dns_zone_virtual_network_link" "main" {
  count                 = length(var.vnet_ids)
  name                  = "dns-link-${count.index}"
  resource_group_name   = var.resource_group_name
  private_dns_zone_name = azurerm_private_dns_zone.main.name
  virtual_network_id    = var.vnet_ids[count.index]
  registration_enabled  = false

  tags = var.tags
}

# DNS A Records
resource "azurerm_private_dns_a_record" "records" {
  for_each = var.dns_records

  name                = each.value.name
  zone_name           = azurerm_private_dns_zone.main.name
  resource_group_name = var.resource_group_name
  ttl                 = 300
  records             = [each.value.ip]

  tags = var.tags
}

# TODO: Add DNS records for internal services dynamically
# TODO: Consider implementing DNS auto-registration for AKS workloads
