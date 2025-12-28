# Azure DevOps Pipelines Setup Guide

This document provides step-by-step instructions for setting up and running the Azure DevOps pipelines for Infrastructure as Code (Terraform) and ArgoCD deployment.

## Overview

We have created two pipelines:

1. **terraform-pipeline.yml** - Deploys Azure infrastructure (VNets, AKS, networking)
2. **argocd-pipeline.yml** - Installs ArgoCD and deploys the Hello World API

## Prerequisites

### 1. Azure Subscription
- Active Azure subscription with sufficient permissions (Contributor or Owner)
- Azure CLI installed locally

### 2. Azure DevOps Organization
- Azure DevOps organization and project created
- Git repository connected to Azure DevOps

### 3. Tools Required Locally
```bash
# Install Azure CLI
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash

# Install kubectl
az aks install-cli

# Install Terraform (optional, for local testing)
wget https://releases.hashicorp.com/terraform/1.6.0/terraform_1.6.0_linux_amd64.zip
unzip terraform_1.6.0_linux_amd64.zip
sudo mv terraform /usr/local/bin/
```

## Setup Steps

### Step 1: Bootstrap Terraform State Storage

Before running any pipelines, you need to create storage for Terraform state files.

```bash
# Navigate to the project directory
cd .azuredevops

# Make the bootstrap script executable
chmod +x bootstrap-terraform-state.sh

# Login to Azure
az login

# Set your subscription (if you have multiple)
az account set --subscription "YOUR_SUBSCRIPTION_ID"

# Run the bootstrap script
./bootstrap-terraform-state.sh
```

This creates:
- Resource Group: `tfstate-rg`
- Storage Account: `tfstatecibus`
- Blob Container: `tfstate`
- Resource lock to prevent accidental deletion

### Step 2: Create Azure Service Connection

1. Go to Azure DevOps → Project Settings → Service connections
2. Click "+ New service connection"
3. Select "Azure Resource Manager"
4. Choose "Service principal (automatic)"
5. Select your subscription
6. Name it: `azure-service-connection`
7. Grant access permission to all pipelines

**Save the connection name** - you'll need it for variable groups.

### Step 3: Create Azure Container Registry (ACR) Service Connection

1. Create an Azure Container Registry if you don't have one:
```bash
az acr create --resource-group YOUR_RG --name cibusacr --sku Basic
```

2. In Azure DevOps → Service connections
3. Click "+ New service connection"
4. Select "Docker Registry"
5. Choose "Azure Container Registry"
6. Select your ACR: `cibusacr`
7. Name it: `acr-service-connection`

### Step 4: Create Variable Groups

#### Variable Group 1: terraform-vars

1. Go to Pipelines → Library → + Variable group
2. Name: `terraform-vars`
3. Add variables:

| Variable Name | Value | Secret? |
|--------------|-------|---------|
| azureServiceConnection | azure-service-connection | No |
| aksResourceGroup | cibus-aks-rg | No |
| aksClusterName | cibus-aks-cluster | No |
| location | eastus | No |

4. Save the variable group
5. Grant pipeline permissions

#### Variable Group 2: argocd-vars

1. Create another variable group: `argocd-vars`
2. Add variables:

| Variable Name | Value | Secret? |
|--------------|-------|---------|
| azureServiceConnection | azure-service-connection | No |
| acrServiceConnection | acr-service-connection | No |
| aksResourceGroup | cibus-aks-rg | No |
| aksClusterName | cibus-aks-cluster | No |

### Step 5: Update Terraform Variables

Edit `terraform/variables.tf` if needed to match your environment:

```hcl
variable "location" {
  default = "eastus"  # Change if needed
}

variable "resource_group_name" {
  default = "cibus-aks-rg"
}
```

### Step 6: Create Pipeline Environments

1. Go to Pipelines → Environments
2. Create environment: `production`
3. Add approval gates (optional but recommended):
   - Click on environment → Approvals and checks
   - Add "Approvals"
   - Add yourself and/or team members as approvers

This enables manual approval before Terraform apply and ArgoCD deployments.

### Step 7: Create the Pipelines in Azure DevOps

#### Create Terraform Pipeline

1. Go to Pipelines → New pipeline
2. Select your repository
3. Choose "Existing Azure Pipelines YAML file"
4. Select: `.azuredevops/terraform-pipeline.yml`
5. Click "Run" to save and trigger the first run

#### Create ArgoCD Pipeline

1. Go to Pipelines → New pipeline
2. Select your repository
3. Choose "Existing Azure Pipelines YAML file"
4. Select: `.azuredevops/argocd-pipeline.yml`
5. Click "Save" (don't run yet - Terraform must complete first)

## Running the Pipelines

### Pipeline Execution Order

**IMPORTANT:** Pipelines must run in this order:

1. **First:** `terraform-pipeline.yml` - Deploys infrastructure
2. **Second:** `argocd-pipeline.yml` - Installs ArgoCD and app

### Run Terraform Pipeline

1. Go to Pipelines → Select "Terraform Pipeline"
2. Click "Run pipeline"
3. Select branch: `main`
4. Click "Run"

**Pipeline stages:**
1. **Plan** - Validates and creates execution plan (~5 min)
2. **Approval** - Manual review of plan (wait for your approval)
3. **Apply** - Deploys infrastructure (~15-20 min)
4. **Validate** - Checks deployment health (~2 min)

**What to check during approval:**
- Review the Terraform plan output
- Check resources being created
- Verify network configuration
- Confirm no unexpected deletions

### Run ArgoCD Pipeline

After Terraform pipeline completes successfully:

1. Go to Pipelines → Select "ArgoCD Pipeline"
2. Click "Run pipeline"
3. Select branch: `main`
4. Click "Run"

**Pipeline stages:**
1. **InstallArgoCD** - Installs ArgoCD on AKS (~5 min)
2. **ConfigureArgoCD** - Configures settings (~2 min)
3. **DeployApplication** - Deploys Hello World API (~5 min)
4. **TestSelfHealing** - Verifies auto-recovery (~3 min)

## Verification

### Verify Infrastructure

```bash
# Get AKS credentials
az aks get-credentials --resource-group cibus-aks-rg --name cibus-aks-cluster

# Check nodes
kubectl get nodes

# Check namespaces
kubectl get namespaces
```

### Verify ArgoCD

```bash
# Check ArgoCD pods
kubectl get pods -n argocd

# Get ArgoCD password
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d

# Port-forward to access ArgoCD UI
kubectl port-forward svc/argocd-server -n argocd 8080:443

# Open browser: https://localhost:8080
# Username: admin
# Password: (from command above)
```

### Verify Application

```bash
# Check application pods
kubectl get pods -n cibus-app

# Check ArgoCD application status
kubectl get application -n argocd

# Test the API
kubectl port-forward svc/hello-world-api -n cibus-app 8081:80
curl http://localhost:8081/
```

## Pipeline Features

### Terraform Pipeline Features

✅ **State Management**
- Remote state in Azure Storage
- State locking
- Versioning enabled

✅ **Security**
- Checkov security scanning
- Terraform format validation
- Manual approval gates

✅ **Outputs**
- Publishes kubeconfig for ArgoCD pipeline
- Infrastructure summary

### ArgoCD Pipeline Features

✅ **GitOps**
- Automatic sync from Git
- Self-healing enabled
- Drift detection

✅ **CI/CD**
- Docker image build and push to ACR
- Automated deployment
- Health checks

✅ **Testing**
- Self-healing verification
- Pod health checks

## Triggering Pipelines

### Automatic Triggers

**Terraform Pipeline** triggers on:
- Commits to `main` branch
- Changes in `terraform/**` directory
- Changes to pipeline YAML

**ArgoCD Pipeline** triggers on:
- Commits to `main` branch
- Changes in `argocd/**` or `kubernetes/**` directory
- Changes to pipeline YAML

### Manual Triggers

Run pipelines manually from Azure DevOps UI:
1. Pipelines → Select pipeline → Run pipeline

## Troubleshooting

### Common Issues

#### 1. "Terraform backend initialization failed"
**Solution:** Ensure bootstrap script ran successfully
```bash
az storage account show --name tfstatecibus --resource-group tfstate-rg
```

#### 2. "AKS cluster not found"
**Solution:** Check variable group values match Terraform outputs
```bash
cd terraform
terraform output
```

#### 3. "Docker push failed"
**Solution:** Verify ACR service connection
```bash
az acr login --name cibusacr
```

#### 4. "ArgoCD server not responding"
**Solution:** Check ArgoCD pod status
```bash
kubectl get pods -n argocd
kubectl logs -n argocd deployment/argocd-server
```

#### 5. "Self-healing test failed"
**Solution:** ArgoCD may need more time. Check sync policy:
```bash
kubectl get application hello-world-api -n argocd -o yaml
```

### Pipeline Logs

View detailed logs:
1. Azure DevOps → Pipelines → Select run
2. Click on failed stage/job
3. Expand tasks to see detailed logs

### Access Pipeline Artifacts

Download artifacts (Terraform plan, kubeconfig):
1. Pipeline run → Related → Artifacts
2. Download specific artifacts

## Cleanup

### Destroy Infrastructure

To tear down all resources:

```bash
# Navigate to terraform directory
cd terraform

# Login to Azure
az login

# Initialize Terraform
terraform init \
  -backend-config="resource_group_name=tfstate-rg" \
  -backend-config="storage_account_name=tfstatecibus" \
  -backend-config="container_name=tfstate" \
  -backend-config="key=cibus-infrastructure.tfstate"

# Destroy infrastructure
terraform destroy -auto-approve
```

### Delete State Storage (Optional)

```bash
# Remove resource lock first
az lock delete --name DoNotDelete --resource-group tfstate-rg

# Delete resource group
az group delete --name tfstate-rg --yes
```

## Best Practices

### Security

1. **Secrets Management**
   - Never commit secrets to Git
   - Use Azure Key Vault for sensitive data
   - Mark sensitive variables as "Secret" in variable groups

2. **Service Principals**
   - Use least privilege principle
   - Rotate credentials regularly
   - Monitor service principal usage

3. **State Files**
   - Enable versioning
   - Configure soft delete
   - Lock state storage resource group

### Pipeline Management

1. **Branch Strategy**
   - Use feature branches for development
   - Require PR reviews before merging to main
   - Set up branch policies

2. **Approvals**
   - Always require approval for production
   - Multiple approvers for critical changes
   - Set timeout policies

3. **Monitoring**
   - Enable pipeline notifications (email, Teams, Slack)
   - Review pipeline analytics regularly
   - Set up alerts for pipeline failures

## Next Steps

After successful deployment:

1. **Configure DNS** - Point domain to ArgoCD/application
2. **Set up TLS** - Use cert-manager for HTTPS
3. **Enable Monitoring** - Deploy Prometheus/Grafana
4. **Configure Backups** - Set up AKS backup policies
5. **Implement Secrets** - Integrate Azure Key Vault
6. **Add Applications** - Deploy additional services via ArgoCD

## Support

For issues or questions:
1. Check troubleshooting section above
2. Review pipeline logs in Azure DevOps
3. Consult Azure DevOps documentation
4. Check ArgoCD documentation: https://argo-cd.readthedocs.io/

## Additional Resources

- [Azure DevOps Documentation](https://docs.microsoft.com/azure/devops/)
- [Terraform Azure Provider](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs)
- [ArgoCD Documentation](https://argo-cd.readthedocs.io/)
- [AKS Documentation](https://docs.microsoft.com/azure/aks/)

---

**Assignment Enhancement Complete!** 🎉

This pipeline setup demonstrates production-grade DevOps practices including:
- Infrastructure as Code with state management
- GitOps with ArgoCD
- CI/CD automation
- Security scanning
- Manual approval gates
- Self-healing verification
