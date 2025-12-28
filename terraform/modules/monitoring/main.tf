# Log Analytics Workspace
resource "azurerm_log_analytics_workspace" "main" {
  name                = var.log_analytics_name
  location            = var.location
  resource_group_name = var.resource_group_name
  sku                 = "PerGB2018"
  retention_in_days   = 30

  tags = var.tags
}

# Application Insights
resource "azurerm_application_insights" "main" {
  name                = var.application_insights_name
  location            = var.location
  resource_group_name = var.resource_group_name
  application_type    = "web"
  workspace_id        = azurerm_log_analytics_workspace.main.id

  tags = var.tags
}

# Azure Monitor Alert Rule for 5xx errors
resource "azurerm_monitor_metric_alert" "http_5xx" {
  name                = "high-5xx-error-rate"
  resource_group_name = var.resource_group_name
  scopes              = [var.aks_cluster_id]
  description         = "Alert when 5xx error rate exceeds 5%"
  severity            = 2
  frequency           = "PT1M"
  window_size         = "PT5M"

  criteria {
    metric_namespace = "Microsoft.ContainerService/managedClusters"
    metric_name      = "kube_pod_status_phase"
    aggregation      = "Average"
    operator         = "GreaterThan"
    threshold        = 5

    # TODO: Adjust metric and threshold based on actual application metrics
    # This is a placeholder - in production, you'd want to monitor actual HTTP 5xx responses
    # Consider using Application Insights metrics instead
  }

  action {
    action_group_id = azurerm_monitor_action_group.main.id
  }

  tags = var.tags
}

# Action Group for Alert Notifications
resource "azurerm_monitor_action_group" "main" {
  name                = "cibus-alert-action-group"
  resource_group_name = var.resource_group_name
  short_name          = "cibus-ag"

  # Email notification
  email_receiver {
    name          = "DevOps Team"
    email_address = "devops@cibus.com"
  }

  # TODO: Add webhook for integration with PagerDuty, Slack, or other systems
  # webhook_receiver {
  #   name        = "slack-webhook"
  #   service_uri = "https://hooks.slack.com/services/YOUR/WEBHOOK/URL"
  # }

  tags = var.tags
}

# Diagnostic Settings for AKS
resource "azurerm_monitor_diagnostic_setting" "aks" {
  name                       = "aks-diagnostics"
  target_resource_id         = var.aks_cluster_id
  log_analytics_workspace_id = azurerm_log_analytics_workspace.main.id

  enabled_log {
    category = "kube-apiserver"
  }

  enabled_log {
    category = "kube-controller-manager"
  }

  enabled_log {
    category = "kube-scheduler"
  }

  enabled_log {
    category = "kube-audit"
  }

  enabled_log {
    category = "cluster-autoscaler"
  }

  metric {
    category = "AllMetrics"
    enabled  = true
  }
}

# TODO: Create custom log queries for application-specific monitoring
# TODO: Set up alerting for resource utilization (CPU, memory, disk)
# TODO: Configure application performance monitoring dashboards
