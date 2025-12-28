variable "resource_group_name" {
  description = "Name of the resource group"
  type        = string
}

variable "dns_zone_name" {
  description = "Name of the private DNS zone"
  type        = string
}

variable "vnet_ids" {
  description = "List of VNet IDs to link to the DNS zone"
  type        = list(string)
}

variable "dns_records" {
  description = "Map of DNS A records to create"
  type = map(object({
    name = string
    ip   = string
  }))
  default = {}
}

variable "tags" {
  description = "Tags to apply to resources"
  type        = map(string)
}
