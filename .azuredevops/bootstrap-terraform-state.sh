#!/bin/bash
# Bootstrap script to create Azure resources for Terraform state management
#
# This script creates:
# 1. Resource Group for Terraform state
# 2. Storage Account for Terraform state
# 3. Blob Container for state files
#
# Run this script once before running the Terraform pipeline

set -e

# Configuration
LOCATION="eastus"
RESOURCE_GROUP="tfstate-rg"
STORAGE_ACCOUNT="tfstatecibus"
CONTAINER_NAME="tfstate"
SUBSCRIPTION_ID="${AZURE_SUBSCRIPTION_ID:-$(az account show --query id -o tsv)}"

echo "=== Terraform State Storage Bootstrap ==="
echo "Subscription ID: $SUBSCRIPTION_ID"
echo "Resource Group: $RESOURCE_GROUP"
echo "Storage Account: $STORAGE_ACCOUNT"
echo "Container: $CONTAINER_NAME"
echo "Location: $LOCATION"
echo ""

# Verify Azure CLI login
echo "Checking Azure CLI authentication..."
az account show > /dev/null 2>&1 || {
    echo "Error: Not logged in to Azure CLI"
    echo "Please run: az login"
    exit 1
}

# Set subscription
echo "Setting subscription context..."
az account set --subscription "$SUBSCRIPTION_ID"

# Create resource group
echo "Creating resource group '$RESOURCE_GROUP'..."
az group create \
    --name "$RESOURCE_GROUP" \
    --location "$LOCATION" \
    --tags "Purpose=TerraformState" "ManagedBy=DevOps" \
    || echo "Resource group already exists"

# Create storage account
echo "Creating storage account '$STORAGE_ACCOUNT'..."
az storage account create \
    --name "$STORAGE_ACCOUNT" \
    --resource-group "$RESOURCE_GROUP" \
    --location "$LOCATION" \
    --sku Standard_LRS \
    --encryption-services blob \
    --https-only true \
    --min-tls-version TLS1_2 \
    --allow-blob-public-access false \
    --tags "Purpose=TerraformState" "ManagedBy=DevOps" \
    || echo "Storage account already exists"

# Enable versioning (recommended for state file recovery)
echo "Enabling blob versioning..."
az storage account blob-service-properties update \
    --account-name "$STORAGE_ACCOUNT" \
    --resource-group "$RESOURCE_GROUP" \
    --enable-versioning true

# Get storage account key
echo "Retrieving storage account key..."
ACCOUNT_KEY=$(az storage account keys list \
    --resource-group "$RESOURCE_GROUP" \
    --account-name "$STORAGE_ACCOUNT" \
    --query '[0].value' -o tsv)

# Create blob container
echo "Creating blob container '$CONTAINER_NAME'..."
az storage container create \
    --name "$CONTAINER_NAME" \
    --account-name "$STORAGE_ACCOUNT" \
    --account-key "$ACCOUNT_KEY" \
    --public-access off \
    || echo "Container already exists"

# Enable soft delete for container (7 days retention)
echo "Enabling soft delete for blobs (7 days retention)..."
az storage account blob-service-properties update \
    --account-name "$STORAGE_ACCOUNT" \
    --resource-group "$RESOURCE_GROUP" \
    --enable-delete-retention true \
    --delete-retention-days 7

# Lock resource group to prevent accidental deletion
echo "Adding resource lock to prevent accidental deletion..."
az lock create \
    --name "DoNotDelete" \
    --lock-type CanNotDelete \
    --resource-group "$RESOURCE_GROUP" \
    --notes "Prevents deletion of Terraform state storage" \
    || echo "Lock already exists"

echo ""
echo "=== Bootstrap Complete ==="
echo ""
echo "Terraform backend configuration:"
echo "================================"
echo "resource_group_name  = \"$RESOURCE_GROUP\""
echo "storage_account_name = \"$STORAGE_ACCOUNT\""
echo "container_name       = \"$CONTAINER_NAME\""
echo "key                  = \"cibus-infrastructure.tfstate\""
echo ""
echo "Next steps:"
echo "1. Update terraform-pipeline.yml variables if needed"
echo "2. Create Azure DevOps Service Connection"
echo "3. Create Variable Group 'terraform-vars' in Azure DevOps"
echo "4. Run the Terraform pipeline"

# TODO: Add backup configuration for state files
# TODO: Configure lifecycle management for old state versions
# TODO: Set up Azure Key Vault for sensitive state data
