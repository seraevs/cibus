# Local Testing - Quick Summary

## 🎯 How to Test Your Solution Locally

You have **3 options** for testing:

---

## Option 1: Automated Test Script (Easiest) ⭐

### Python-based Testing (Cross-Platform)

```bash
# Windows/Linux/Mac - Simplest way:
test.bat

# Or run Python test directly:
python test-solution.py

# With options:
python test-solution.py --verbose
python test-solution.py --skip-docker
```

**Why this method?**
- ✅ Works on Windows, Linux, and macOS
- ✅ No PowerShell required
- ✅ Colored output
- ✅ Comprehensive testing
- ✅ Fast and reliable

### What It Tests:
✅ Project structure  
✅ Required tools (Python, Docker, Terraform, kubectl, Azure CLI)  
✅ Python DNS migration script  
✅ Docker image build and run  
✅ Terraform validation  
✅ Kubernetes manifest validation  
✅ Documentation completeness  
✅ Solution structure  

**Duration:** ~2-3 minutes

---

## Option 2: Manual Component Testing

### Test Python Script
```powershell
cd scripts
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python dns_migration.py --help
```

### Test Docker Build
```powershell
cd kubernetes
docker build -t test-api:local .
docker run -d -p 8080:8080 --name test-api test-api:local
curl http://localhost:8080/
docker stop test-api
docker rm test-api
```

### Test Terraform
```powershell
cd terraform
terraform init
terraform validate
terraform fmt -check -recursive
```

### Test Kubernetes Manifests
```powershell
kubectl apply --dry-run=client -f kubernetes/deployment.yaml
kubectl apply --dry-run=client -f argocd/application.yaml
```

**Duration:** ~10-15 minutes

---

## Option 3: Full Local Kubernetes Deployment

### Using Minikube
```powershell
# Install and start Minikube
minikube start --driver=docker --cpus=4 --memory=8192

# Deploy application
cd kubernetes
kubectl apply -f deployment.yaml

# Check status
kubectl get pods -n cibus-app

# Test application
kubectl port-forward -n cibus-app svc/hello-world-api 8080:80
curl http://localhost:8080/

# Install ArgoCD
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# Deploy via ArgoCD
kubectl apply -f ../argocd/application.yaml

# Cleanup
minikube delete
```

**Duration:** ~20-30 minutes

---

## What Can You Test Locally?

| Component | Local Test | Result |
|-----------|-----------|---------|
| Python Script Syntax | ✅ Yes | Validates imports and logic |
| Docker Build | ✅ Yes | Builds and runs container |
| Docker API | ✅ Yes | Tests endpoints locally |
| Terraform Syntax | ✅ Yes | Validates HCL code |
| Terraform Plan | ⚠️ Partial | Needs Azure auth for full plan |
| K8s Manifests | ✅ Yes | Validates YAML syntax |
| K8s Deployment (Minikube) | ✅ Yes | Full deployment test |
| ArgoCD (Minikube) | ✅ Yes | GitOps functionality |
| Azure Deployment | ❌ No | Requires Azure (costs money) |
| Azure Pipelines | ❌ No | Requires Azure DevOps |

---

## Prerequisites

### Required Tools:

1. **Python 3.10+**
   ```powershell
   python --version
   # If not installed: https://www.python.org/downloads/
   ```

2. **Docker Desktop**
   ```powershell
   docker --version
   # If not installed: https://www.docker.com/products/docker-desktop
   ```

3. **Terraform**
   ```powershell
   terraform --version
   # If not installed: winget install Hashicorp.Terraform
   ```

4. **kubectl**
   ```powershell
   kubectl version --client
   # If not installed: az aks install-cli
   ```

5. **Azure CLI** (optional for local testing)
   ```powershell
   az --version
   # If not installed: winget install Microsoft.AzureCLI
   ```

---

## Expected Test Results

### ✅ All Tests Pass:
```
========================================
Test Summary
========================================

Total Tests: 20
Passed: 20
Failed: 0
Success Rate: 100%

🎉 All tests passed! Solution is ready for deployment.
```

### ⚠️ Some Tests Fail:
Common failures and fixes:

1. **Docker not running**
   - Start Docker Desktop
   - Or run with: `.\test-local.ps1 -SkipDocker`

2. **Python venv not found**
   ```powershell
   cd scripts
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. **Terraform not initialized**
   ```powershell
   cd terraform
   terraform init
   ```

---

## Quick Troubleshooting

### Issue: "Execution policy error"
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Issue: "Python not found"
- Install Python 3.10+ from python.org
- Add to PATH in system environment variables

### Issue: "Docker command not found"
- Install Docker Desktop
- Ensure Docker Desktop is running

### Issue: "Terraform validation failed"
```powershell
cd terraform
terraform fmt -recursive
terraform validate
```

---

## Next Steps After Local Testing

### For Assignment Submission:
1. ✅ Run `test-local.bat`
2. ✅ Take screenshot of results
3. ✅ Package the solution
4. ✅ Submit with test results

### For Azure Deployment:
1. ✅ Confirm all local tests pass
2. ✅ Read: `.azuredevops/PIPELINE-SETUP.md`
3. ✅ Set up Azure DevOps pipelines
4. ✅ Deploy to Azure

### For Production Use:
1. ✅ Run local tests
2. ✅ Deploy to test environment
3. ✅ Validate in Azure
4. ✅ Set up monitoring
5. ✅ Deploy to production via pipelines

---

## Documentation Index

| Document | Purpose | When to Read |
|----------|---------|--------------|
| **LOCAL-TESTING.md** | Detailed local testing guide | Before testing |
| **README.md** | Project overview | First read |
| **DEPLOYMENT.md** | Manual deployment steps | For manual Azure deploy |
| **ARCHITECTURE.md** | Solution architecture | Understanding design |
| **CHECKLIST.md** | Assignment requirements | Verification |
| **.azuredevops/PIPELINE-SETUP.md** | CI/CD setup | For automated deploy |
| **.azuredevops/README.md** | Pipeline overview | Understanding pipelines |

---

## Time Estimates

| Activity | Duration |
|----------|----------|
| **Prerequisites Installation** | 15-30 min (one-time) |
| **Automated Test Script** | 2-3 min |
| **Manual Component Tests** | 10-15 min |
| **Full Minikube Deployment** | 20-30 min |
| **Azure Test Deployment** | 40-60 min |
| **Production Pipeline Setup** | 30-45 min |

---

## Cost Warning ⚠️

**Local Testing:** FREE (no Azure resources created)  
**Azure Testing:** ~$0.10/hour (~$2.40/day if left running)  
**Production Deployment:** Varies based on AKS node size and count

**Always destroy test resources after testing!**
```powershell
terraform destroy -auto-approve
```

---

## Support

- **Detailed guide:** `LOCAL-TESTING.md`
- **Troubleshooting:** See "Troubleshooting" section in LOCAL-TESTING.md
- **Architecture questions:** See `ARCHITECTURE.md`
- **Deployment help:** See `DEPLOYMENT.md`

---

**Start with the automated test script for quickest validation!** 🚀

```bash
test.bat
# or
python test-solution.py
```
