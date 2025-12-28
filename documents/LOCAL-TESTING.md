# Local Testing Guide

This guide explains how to test and run the entire solution on your local computer before deploying to Azure.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Local Environment Setup](#local-environment-setup)
3. [Testing Individual Components](#testing-individual-components)
4. [Full Local Deployment](#full-local-deployment)
5. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Tools

Install these tools on your local machine:

```bash
# 1. Azure CLI
# Windows (PowerShell as Administrator)
winget install Microsoft.AzureCLI

# Verify installation
az --version

# 2. Terraform
# Windows
winget install Hashicorp.Terraform

# Verify installation
terraform --version

# 3. Docker Desktop
# Download from: https://www.docker.com/products/docker-desktop
# After installation, verify:
docker --version

# 4. kubectl
az aks install-cli

# Verify installation
kubectl version --client

# 5. Python 3.10+
# Download from: https://www.python.org/downloads/
python --version

# 6. Git
winget install Git.Git

# 7. VS Code (recommended)
winget install Microsoft.VisualStudioCode
```

### Azure Account Setup

```bash
# Login to Azure
az login

# Set your subscription
az account list --output table
az account set --subscription "YOUR_SUBSCRIPTION_ID"

# Verify current subscription
az account show
```

---

## Local Environment Setup

### 1. Clone/Navigate to Project

```powershell
# Navigate to your project
cd D:\My-Documents\Cibus\Cibus

# Verify structure
dir
```

### 2. Set Up Python Environment

```powershell
# Navigate to scripts directory
cd scripts

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows PowerShell
.\venv\Scripts\Activate.ps1

# If you get execution policy error:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Install dependencies
pip install -r requirements.txt

# Test the script
python dns_migration.py --help
```

---

## Testing Individual Components

### Test 1: Python DNS Migration Script

```powershell
# Make sure you're in the scripts directory with venv activated
cd D:\My-Documents\Cibus\Cibus\scripts
.\venv\Scripts\Activate.ps1

# Test with sample inventory (without Azure connection)
# First, let's just verify the script loads correctly
python -c "from dns_migration import DNSMigrationTool; print('Script loads successfully!')"

# Test with mock data (will fail on Azure connection, but validates logic)
python dns_migration.py `
  --inventory onprem_inventory.json `
  --output test-output.tfvars `
  --subscription-id "FAKE-SUB-ID" `
  --resource-group "test-rg" `
  --dns-zone "test.local"

# This will fail at Azure connection, but validates:
# ✅ Script syntax
# ✅ Argument parsing
# ✅ File reading
```

**Expected Output:**
```
Loading inventory from onprem_inventory.json...
Found 5 servers in inventory
Error: ... (Azure authentication will fail - this is expected)
```

### Test 2: Docker Image Build

```powershell
# Navigate to kubernetes directory
cd D:\My-Documents\Cibus\Cibus\kubernetes

# Build Docker image locally
docker build -t hello-world-api:local .

# Run container locally
docker run -d -p 8080:8080 --name test-api hello-world-api:local

# Test the API
curl http://localhost:8080/
curl http://localhost:8080/health
curl http://localhost:8080/ready

# Check logs
docker logs test-api

# Stop and remove
docker stop test-api
docker rm test-api
```

**Expected Output:**
```json
{
  "message": "Hello World from Cibus!",
  "timestamp": "2024-01-15T10:30:00.123456",
  "version": "1.0.0"
}
```

### Test 3: Terraform Validation (Dry Run)

```powershell
# Navigate to terraform directory
cd D:\My-Documents\Cibus\Cibus\terraform

# Initialize Terraform (local backend for testing)
terraform init

# Validate configuration
terraform validate

# Format check
terraform fmt -check -recursive

# If format issues found, auto-fix:
terraform fmt -recursive

# Create a test variables file
New-Item -Path terraform.tfvars -ItemType File -Value @"
location            = "eastus"
resource_group_name = "cibus-test-rg"
hub_vnet_name      = "hub-vnet-test"
spoke_vnet_name    = "spoke-vnet-test"
"@

# Run plan (won't create resources, just validates)
terraform plan

# Review the plan output - should show:
# ✅ Network resources
# ✅ AKS cluster
# ✅ Monitoring resources
# ✅ No errors
```

### Test 4: Kubernetes Manifests Validation

```powershell
# Install kubeval for manifest validation
# Download from: https://github.com/instrumenta/kubeval/releases

# Or use kubectl dry-run
cd D:\My-Documents\Cibus\Cibus\kubernetes

# Validate deployment manifest
kubectl apply --dry-run=client -f deployment.yaml

# Validate ArgoCD application
cd ..\argocd
kubectl apply --dry-run=client -f application.yaml
kubectl apply --dry-run=client -f appproject.yaml
```

**Expected:** No errors, just "created (dry run)" messages

### Test 5: KQL Queries (Mock Test)

```powershell
# You can't test KQL queries locally without Azure,
# but you can validate syntax

cd D:\My-Documents\Cibus\Cibus\monitoring

# Just verify files are readable
Get-Content latency_p95_query.kql
Get-Content error_rate_query.kql

# Check for common syntax issues (manually review)
```

---

## Full Local Deployment (Minikube/Kind)

If you want to test Kubernetes deployment locally without Azure:

### Option 1: Using Minikube

```powershell
# Install Minikube
winget install Kubernetes.minikube

# Start Minikube
minikube start --driver=docker --cpus=4 --memory=8192

# Verify cluster
kubectl cluster-info
kubectl get nodes

# Deploy application
cd D:\My-Documents\Cibus\Cibus\kubernetes

# Apply manifests (modify for local use)
kubectl apply -f deployment.yaml

# Check deployment
kubectl get pods -n cibus-app
kubectl get svc -n cibus-app

# Port forward to test
kubectl port-forward -n cibus-app svc/hello-world-api 8080:80

# Test
curl http://localhost:8080/

# Install ArgoCD locally
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# Wait for ArgoCD to be ready
kubectl wait --for=condition=available --timeout=600s deployment/argocd-server -n argocd

# Get ArgoCD password
$ARGOCD_PASSWORD = kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | ForEach-Object { [System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String($_)) }
Write-Host "ArgoCD Password: $ARGOCD_PASSWORD"

# Port forward ArgoCD UI
kubectl port-forward svc/argocd-server -n argocd 8081:443

# Open browser: https://localhost:8081
# Username: admin
# Password: (from variable above)

# Deploy application via ArgoCD
kubectl apply -f ..\argocd\application.yaml

# Cleanup
minikube delete
```

### Option 2: Using Docker Desktop Kubernetes

```powershell
# Enable Kubernetes in Docker Desktop
# Settings → Kubernetes → Enable Kubernetes

# Wait for Kubernetes to start
kubectl cluster-info

# Follow same steps as Minikube option above
```

---

## Testing Azure Deployment (Small Scale)

### Create Minimal Test Environment

```powershell
# This creates minimal resources for testing (lower cost)

cd D:\My-Documents\Cibus\Cibus\terraform

# Create test variables file
New-Item -Path test.tfvars -ItemType File -Force -Value @"
location            = "eastus"
resource_group_name = "cibus-test-rg"
hub_vnet_name      = "hub-vnet-test"
spoke_vnet_name    = "spoke-vnet-test"

# Use smaller/cheaper AKS configuration for testing
aks_cluster_name          = "cibus-test-aks"
aks_node_count            = 1  # Minimal for testing
aks_vm_size              = "Standard_B2s"  # Cheaper VM
aks_enable_auto_scaling  = false
"@

# Initialize with local state (for testing only)
terraform init

# Plan
terraform plan -var-file=test.tfvars -out=test.tfplan

# Review the plan carefully
terraform show test.tfplan

# Apply (CREATES REAL AZURE RESOURCES - WILL INCUR COSTS)
# Only run if you want to test on real Azure
terraform apply test.tfplan

# Get AKS credentials
$RG = "cibus-test-rg"
$AKS = "cibus-test-aks"
az aks get-credentials --resource-group $RG --name $AKS --overwrite-existing

# Test connection
kubectl get nodes

# Deploy application
kubectl apply -f ..\kubernetes\deployment.yaml

# Check status
kubectl get all -n cibus-app

# IMPORTANT: Cleanup to avoid costs
terraform destroy -var-file=test.tfvars -auto-approve
```

**⚠️ WARNING:** This creates real Azure resources and will incur costs!

---

## Complete Local Test Checklist

Run through this checklist to validate everything works:

### ✅ Pre-Deployment Tests (No Azure needed)

```powershell
# 1. Python Script Validation
cd D:\My-Documents\Cibus\Cibus\scripts
.\venv\Scripts\Activate.ps1
python -c "from dns_migration import DNSMigrationTool; print('✅ Python script OK')"

# 2. Docker Build Test
cd ..\kubernetes
docker build -t test-api:local .
Write-Host "✅ Docker build OK"

# 3. Terraform Validation
cd ..\terraform
terraform init
terraform validate
terraform fmt -check -recursive
Write-Host "✅ Terraform validation OK"

# 4. Kubernetes Manifest Validation
cd ..\kubernetes
kubectl apply --dry-run=client -f deployment.yaml
cd ..\argocd
kubectl apply --dry-run=client -f application.yaml
Write-Host "✅ Kubernetes manifests OK"

# 5. Documentation Check
cd ..
Get-ChildItem -Recurse -Filter "*.md" | ForEach-Object { 
    Write-Host "Found: $($_.FullName)" 
}
Write-Host "✅ Documentation complete"
```

### ✅ Local Kubernetes Tests (Minikube/Docker Desktop)

```powershell
# 1. Start local cluster
minikube start

# 2. Deploy application
cd D:\My-Documents\Cibus\Cibus\kubernetes
kubectl apply -f deployment.yaml

# 3. Verify deployment
kubectl get pods -n cibus-app
kubectl get svc -n cibus-app

# 4. Test application
kubectl port-forward -n cibus-app svc/hello-world-api 8080:80
# In another terminal:
curl http://localhost:8080/

# 5. Test self-healing
kubectl scale deployment hello-world-api -n cibus-app --replicas=5
Start-Sleep -Seconds 10
kubectl get deployment hello-world-api -n cibus-app
# Should show current replicas

# 6. Cleanup
minikube delete
```

### ✅ Azure Integration Tests (Optional - Costs Money)

Only run if you need to test actual Azure deployment:

```powershell
# See "Testing Azure Deployment" section above
```

---

## Quick Test Scripts

### PowerShell Quick Test Script

Save this as `test-local.ps1`:

```powershell
# Quick Local Test Script
Write-Host "=== Cibus DevOps Assignment - Local Tests ===" -ForegroundColor Cyan

# Test 1: Python
Write-Host "`n[1/4] Testing Python Script..." -ForegroundColor Yellow
cd scripts
if (Test-Path venv) {
    .\venv\Scripts\Activate.ps1
    python -c "from dns_migration import DNSMigrationTool; print('✅ Python OK')"
} else {
    Write-Host "❌ Virtual environment not found. Run: python -m venv venv" -ForegroundColor Red
}
cd ..

# Test 2: Docker
Write-Host "`n[2/4] Testing Docker Build..." -ForegroundColor Yellow
cd kubernetes
docker build -t test-api:local . -q
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Docker build OK" -ForegroundColor Green
} else {
    Write-Host "❌ Docker build failed" -ForegroundColor Red
}
cd ..

# Test 3: Terraform
Write-Host "`n[3/4] Testing Terraform..." -ForegroundColor Yellow
cd terraform
terraform init -backend=false > $null
terraform validate
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Terraform OK" -ForegroundColor Green
} else {
    Write-Host "❌ Terraform validation failed" -ForegroundColor Red
}
cd ..

# Test 4: Kubernetes Manifests
Write-Host "`n[4/4] Testing Kubernetes Manifests..." -ForegroundColor Yellow
cd kubernetes
kubectl apply --dry-run=client -f deployment.yaml > $null 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Kubernetes manifests OK" -ForegroundColor Green
} else {
    Write-Host "❌ Kubernetes manifest validation failed" -ForegroundColor Red
}
cd ..

Write-Host "`n=== Tests Complete ===" -ForegroundColor Cyan
```

Run it:
```powershell
cd D:\My-Documents\Cibus\Cibus
.\test-local.ps1
```

---

## Troubleshooting

### Common Issues

#### 1. "python: command not found"
```powershell
# Add Python to PATH
# Windows Settings → System → About → Advanced system settings
# → Environment Variables → Path → Add Python installation directory
```

#### 2. "docker: command not found"
```powershell
# Ensure Docker Desktop is running
# Start Docker Desktop from Start menu
```

#### 3. "terraform: command not found"
```powershell
# Verify installation
where.exe terraform

# If not found, reinstall or add to PATH
```

#### 4. "kubectl: command not found"
```powershell
# Install kubectl
az aks install-cli

# Or download manually from:
# https://kubernetes.io/docs/tasks/tools/install-kubectl-windows/
```

#### 5. PowerShell Execution Policy
```powershell
# If scripts won't run:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### 6. Minikube won't start
```powershell
# Delete and recreate
minikube delete
minikube start --driver=docker --cpus=4 --memory=8192

# If still fails, try different driver:
minikube start --driver=hyperv
```

#### 7. Docker Desktop Kubernetes not starting
```
# Reset Kubernetes
# Docker Desktop → Settings → Kubernetes → Reset Kubernetes Cluster
```

---

## What Can You Test Locally vs. Azure

| Component | Local Testing | Azure Required |
|-----------|---------------|----------------|
| Python Script Syntax | ✅ Yes | ❌ No |
| Python Azure SDK Calls | ❌ No (needs DNS zone) | ✅ Yes |
| Docker Build | ✅ Yes | ❌ No |
| Docker Run | ✅ Yes | ❌ No |
| Terraform Validate | ✅ Yes | ❌ No |
| Terraform Plan | ✅ Yes (syntax) | ⚠️ Partial (needs auth) |
| Terraform Apply | ❌ No | ✅ Yes (costs money) |
| K8s Manifests Validation | ✅ Yes | ❌ No |
| K8s Deployment (Minikube) | ✅ Yes | ❌ No |
| AKS Deployment | ❌ No | ✅ Yes (costs money) |
| ArgoCD Local | ✅ Yes (Minikube) | ❌ No |
| ArgoCD on AKS | ❌ No | ✅ Yes (costs money) |
| KQL Queries | ❌ No | ✅ Yes (needs Log Analytics) |
| Azure Pipelines | ❌ No | ✅ Yes (needs Azure DevOps) |

---

## Recommended Testing Path

### For Assignment Review (No Azure Costs):

1. ✅ Run all pre-deployment tests
2. ✅ Test Docker build and run locally
3. ✅ Validate Terraform syntax
4. ✅ Test on Minikube (optional)
5. ✅ Review documentation

### For Production Deployment:

1. ✅ Complete all local tests above
2. ✅ Create test Azure environment (minimal resources)
3. ✅ Run Terraform with test.tfvars
4. ✅ Deploy to test AKS
5. ✅ Validate everything works
6. ✅ **Destroy test resources** (avoid costs)
7. ✅ Set up Azure DevOps pipelines
8. ✅ Deploy via pipelines to production

---

## Next Steps

After local testing:

1. **For Assignment Submission**: 
   - Package the code
   - Include test results/screenshots
   - Reference this guide

2. **For Production Deployment**:
   - Follow `.azuredevops/PIPELINE-SETUP.md`
   - Use pipelines for deployment
   - Monitor costs in Azure Portal

---

## Cost Estimation

If you do test on Azure:

| Resource | Estimated Cost/Hour | Notes |
|----------|-------------------|-------|
| AKS (1 node, B2s) | ~$0.08/hour | ~$60/month if left running |
| VNets | Free | First 50 VNets free |
| Storage (Terraform state) | ~$0.001/hour | Negligible |
| Log Analytics | ~$0.01/hour | Pay per GB ingested |
| **Total Test Environment** | **~$0.10/hour** | **~$2.40/day** |

**💡 TIP**: Always destroy test resources after testing!

```powershell
terraform destroy -var-file=test.tfvars -auto-approve
```

---

**You're now ready to test the entire solution locally!** 🚀

Start with the quick test script, then progressively test more complex scenarios as needed.
