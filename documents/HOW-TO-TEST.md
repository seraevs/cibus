# How to Run Tests - Quick Guide

## ✅ Simplest Way (Recommended)

**Just double-click:** `test.bat`

Or from command line:
```bash
test.bat
```

This automatically runs the Python-based test script.

---

## 🐍 Python Test Script (Cross-Platform)

**Works on:** Windows, Linux, macOS

```bash
# Basic test
python test-solution.py

# With detailed output
python test-solution.py --verbose

# Skip Docker tests (if Docker not installed)
python test-solution.py --skip-docker
```

**Requirements:** Python 3.7+ (already needed for the assignment)

---

## 🔧 What Gets Tested

The test script validates:

1. **Project Structure** - Verify all directories exist
2. **Required Tools** - Check Python, Docker, Terraform, kubectl, Azure CLI
3. **Python Script** - Validate DNS migration script
4. **Docker Build** - Build and run container
5. **Terraform** - Validate configuration
6. **Kubernetes** - Validate manifests
7. **Documentation** - Check all docs exist
8. **Solution Structure** - Analyze file counts

---

## 📊 Expected Output

```
========================================
Cibus DevOps Assignment - Local Validation
========================================

[1/8] Checking project structure...
✅ PASS: Project Structure

[2/8] Checking required tools...
✅ PASS: Python 3.10+
✅ PASS: Docker
✅ PASS: Terraform
✅ PASS: kubectl
✅ PASS: Azure CLI

... (more tests)

========================================
Test Summary
========================================

Total Tests: 20
Passed: 20
Failed: 0
Success Rate: 100%

🎉 All tests passed! Solution is ready for deployment.
```

---

## ❌ Troubleshooting

### "Python not found"
```bash
# Install Python 3.10+
# Download from: https://www.python.org/downloads/

# Verify installation
python --version
```

### "Docker not found" or "Docker daemon not running"
```bash
# Option 1: Install Docker Desktop
# Download from: https://www.docker.com/products/docker-desktop

# Option 2: Skip Docker tests
python test-solution.py --skip-docker
```

### "Terraform not found"
```bash
# Windows
winget install Hashicorp.Terraform

# Or download from: https://www.terraform.io/downloads
```

### "kubectl not found"
```bash
# Install via Azure CLI
az aks install-cli

# Or download from: https://kubernetes.io/docs/tasks/tools/
```

---

## 📖 More Information

- **Detailed testing guide:** `LOCAL-TESTING.md`
- **Quick reference:** `TESTING-QUICKSTART.md`
- **Main README:** `README.md`
- **Pipeline setup:** `.azuredevops/PIPELINE-SETUP.md`

---

## 🚀 Quick Start

```bash
# 1. Install Python (if not already installed)
# 2. Run tests
test.bat

# 3. If all tests pass, you're ready to deploy!
```

That's it! 🎉
