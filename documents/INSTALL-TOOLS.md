# Quick Setup Guide - Install Missing Tools

This guide will help you install the missing tools identified by the test.

## Current Status

From your test results:
- ✅ Python 3.10 - Installed
- ✅ Project Structure - Good
- ✅ Documentation - Complete
- ❌ Docker - Not installed or not in PATH
- ❌ Terraform - Not installed
- ❌ kubectl - Not installed
- ❌ Azure CLI - Not installed
- ❌ Python venv - Not created

---

## 🔧 Installation Steps

### Step 1: Create Python Virtual Environment (Required)

```powershell
# Navigate to scripts directory
cd D:\My-Documents\Cibus\Cibus\scripts

# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# If you get execution policy error, run this first:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Install dependencies
pip install -r requirements.txt

# Go back to project root
cd ..
```

**This is REQUIRED for the Python DNS script to work.**

---

### Step 2: Install Docker Desktop (Recommended)

**Required for:** Building and testing containers locally

```powershell
# Option 1: Using winget
winget install Docker.DockerDesktop

# Option 2: Manual download
# Go to: https://www.docker.com/products/docker-desktop
# Download and install Docker Desktop for Windows
```

**After installation:**
1. Start Docker Desktop from Start menu
2. Wait for Docker engine to start (whale icon in system tray should be stable)
3. Test: `docker --version`

**⏭️ Can skip if:** You only want to validate code without building containers

---

### Step 3: Install Terraform (Recommended)

**Required for:** Infrastructure deployment and validation

```powershell
# Option 1: Using winget
winget install Hashicorp.Terraform

# Option 2: Using Chocolatey
choco install terraform

# Option 3: Manual download
# Go to: https://www.terraform.io/downloads
# Download, extract, and add to PATH
```

**After installation:**
1. Close and reopen PowerShell/Terminal
2. Test: `terraform --version`

**⏭️ Can skip if:** You only want to review the solution without deploying

---

### Step 4: Install kubectl (Recommended)

**Required for:** Kubernetes manifest validation and deployment

```powershell
# Option 1: Using Azure CLI (install Azure CLI first)
az aks install-cli

# Option 2: Using winget
winget install Kubernetes.kubectl

# Option 3: Manual download
# Go to: https://kubernetes.io/docs/tasks/tools/install-kubectl-windows/
```

**After installation:**
1. Test: `kubectl version --client`

**⏭️ Can skip if:** You only want to validate Terraform/Python components

---

### Step 5: Install Azure CLI (Optional for local testing)

**Required for:** Azure deployment and management

```powershell
# Option 1: Using winget
winget install Microsoft.AzureCLI

# Option 2: Using MSI installer
# Go to: https://aka.ms/installazurecliwindows
# Download and run the MSI installer
```

**After installation:**
1. Test: `az --version`
2. Login: `az login` (only when deploying to Azure)

**⏭️ Can skip if:** You're only testing locally without Azure deployment

---

## 🎯 Recommended Installation Order

### For Basic Testing (Minimum Requirements):

1. ✅ **Python venv** (REQUIRED - 2 minutes)
   ```powershell
   cd scripts
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   cd ..
   ```

After this, re-run tests:
```powershell
python test-solution.py --skip-docker
```

You should see: **6/14 tests passing**

---

### For Full Local Testing:

1. ✅ **Python venv** (2 min)
2. ✅ **Docker Desktop** (10 min - includes download time)
3. ✅ **Terraform** (2 min)
4. ✅ **kubectl** (2 min)

After installing all:
```powershell
python test-solution.py
```

You should see: **All tests passing!**

---

### For Azure Deployment:

Install everything above, plus:

5. ✅ **Azure CLI** (5 min)

---

## 📊 Test Again After Each Installation

```powershell
# After creating Python venv
python test-solution.py

# The script will automatically show which tests now pass
```

---

## 🚀 Quick Start (Minimal Setup)

**If you just want to validate the solution without full deployment:**

```powershell
# 1. Create Python virtual environment
cd D:\My-Documents\Cibus\Cibus\scripts
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd ..

# 2. Run tests (skip Docker)
python test-solution.py --skip-docker
```

**Expected result:** ~50% tests passing (enough to validate code quality)

---

## ✅ Verification Commands

After installation, verify each tool:

```powershell
# Python (you already have this)
python --version
# Should show: Python 3.10.x

# Docker
docker --version
# Should show: Docker version 24.x.x

# Terraform
terraform --version
# Should show: Terraform v1.6.x

# kubectl
kubectl version --client
# Should show: Client Version: v1.x.x

# Azure CLI
az --version
# Should show: azure-cli 2.x.x
```

---

## 🎯 What You Can Do Now vs. After Installation

| Activity | Now (Minimal Setup) | After Full Setup |
|----------|-------------------|------------------|
| Review code | ✅ Yes | ✅ Yes |
| Validate Python script | ❌ Need venv | ✅ Yes |
| Build Docker image | ❌ Need Docker | ✅ Yes |
| Test API locally | ❌ Need Docker | ✅ Yes |
| Validate Terraform | ❌ Need Terraform | ✅ Yes |
| Validate K8s manifests | ❌ Need kubectl | ✅ Yes |
| Deploy to Azure | ❌ Need all tools | ✅ Yes |

---

## 💡 Troubleshooting

### Python venv activation fails
```powershell
# Error: "Execution policy..."
# Fix:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then try again:
.\venv\Scripts\Activate.ps1
```

### Docker command not found after installation
```powershell
# 1. Restart PowerShell/Terminal
# 2. Make sure Docker Desktop is running
# 3. Check Docker Desktop settings → General → "Use Docker Compose V2"
```

### Terraform command not found after installation
```powershell
# 1. Restart PowerShell/Terminal
# 2. Verify PATH includes Terraform:
$env:PATH -split ';' | Select-String terraform

# If not found, add manually:
# Windows Settings → System → About → Advanced system settings
# → Environment Variables → Path → Add Terraform folder
```

---

## 📝 Next Steps

### After Installing Tools:

1. **Create Python venv** (most important!)
   ```powershell
   cd scripts
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   cd ..
   ```

2. **Run tests again**
   ```powershell
   python test-solution.py
   ```

3. **Review results**
   - All tests should pass if everything is installed
   - If some fail, check installation of specific tool

4. **Test individual components**
   ```powershell
   # Test Docker build
   cd kubernetes
   docker build -t test-api:local .
   docker run -d -p 8080:8080 test-api:local
   curl http://localhost:8080/
   
   # Test Terraform
   cd ..\terraform
   terraform init
   terraform validate
   ```

---

## 🎓 For Assignment Review

**Minimum needed for code review:**
- ✅ Python venv created
- ✅ All files present (already done ✅)

**To demonstrate working solution:**
- ✅ All tools installed
- ✅ All tests passing
- ✅ Docker container running
- ✅ Screenshots of test results

---

**Start with Step 1 (Python venv) - it only takes 2 minutes!** 🚀

```powershell
cd D:\My-Documents\Cibus\Cibus\scripts
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd ..
python test-solution.py --skip-docker
```
