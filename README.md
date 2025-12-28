# Cibus DevOps Assignment - Azure Migration Solution

This repository contains the complete infrastructure and deployment solution for migrating the Cibus Python API from on-premises to Azure.

## 📖 Documentation

**👉 START HERE:** [documents/START_HERE.md](documents/START_HERE.md)

All documentation is organized in the `documents/` folder:

- **[START_HERE.md](documents/START_HERE.md)** - Navigation guide (start here!)
- **[SOLUTION_SUMMARY.md](documents/SOLUTION_SUMMARY.md)** - Quick overview & highlights
- **[CHECKLIST.md](documents/CHECKLIST.md)** - Requirements verification
- **[ARCHITECTURE.md](documents/ARCHITECTURE.md)** - Architecture details
- **[DEPLOYMENT.md](documents/DEPLOYMENT.md)** - Step-by-step deployment
- **[QUICK_REFERENCE.md](documents/QUICK_REFERENCE.md)** - Command reference
- **[HOW-TO-TEST.md](documents/HOW-TO-TEST.md)** - Testing guide
- **[TESTING-QUICKSTART.md](documents/TESTING-QUICKSTART.md)** - Quick test guide
- **[INSTALL-TOOLS.md](documents/INSTALL-TOOLS.md)** - Prerequisites setup
- **[LOCAL-TESTING.md](documents/LOCAL-TESTING.md)** - Local testing guide
- **[TEST-RESULTS-EXPLAINED.md](documents/TEST-RESULTS-EXPLAINED.md)** - Test output guide

## 📁 Project Structure

```
.
├── documents/             # 📚 All documentation files
│   ├── START_HERE.md      # 👉 Begin here!
│   ├── SOLUTION_SUMMARY.md
│   ├── CHECKLIST.md
│   ├── ARCHITECTURE.md
│   ├── DEPLOYMENT.md
│   └── ... (more docs)
├── terraform/              # Infrastructure as Code
│   ├── main.tf            # Root module
│   ├── variables.tf       # Variable definitions
│   ├── outputs.tf         # Output values
│   └── modules/           # Terraform modules
│       ├── network/       # Hub-Spoke VNet architecture
│       ├── aks/           # Azure Kubernetes Service
│       ├── monitoring/    # Log Analytics & Alerts
│       └── dns/           # Private DNS Zone
├── scripts/               # Migration scripts
│   ├── dns_migration.py   # DNS discovery and migration
│   ├── onprem_inventory.json  # Sample inventory
│   └── requirements.txt   # Python dependencies
├── kubernetes/            # Application manifests
│   ├── app.py            # Hello World Python API
│   ├── Dockerfile        # Container image
│   ├── deployment.yaml   # Kubernetes deployment
│   └── requirements.txt  # App dependencies
├── argocd/               # GitOps configuration
│   ├── application.yaml  # ArgoCD application
│   └── appproject.yaml   # ArgoCD project
└── monitoring/           # Monitoring queries
    ├── latency_p95_query.kql    # 95th percentile latency
    └── error_rate_query.kql     # 5xx error monitoring
```

## 🚀 Quick Start

### Option 1: Test Locally First (Recommended)

**Run automated tests to validate everything works:**

```bash
# Windows - Double-click or run from command line:
test.bat

# Or run Python test script directly:
python test-solution.py

# With verbose output:
python test-solution.py --verbose

# Skip Docker tests if Docker not installed:
python test-solution.py --skip-docker
```

This validates:
✅ All dependencies installed
✅ Python script works
✅ Docker builds successfully
✅ Terraform configuration is valid
✅ Kubernetes manifests are correct

📖 **For detailed local testing guide, see:** [documents/LOCAL-TESTING.md](documents/LOCAL-TESTING.md)

### Option 2: Deploy with Azure DevOps Pipelines (Production)

**Automated deployment using CI/CD:**

1. Run bootstrap script (one-time setup)
2. Configure Azure DevOps service connections
3. Create variable groups
4. Run pipelines

📖 **For complete pipeline setup, see:** [.azuredevops/PIPELINE-SETUP.md](.azuredevops/PIPELINE-SETUP.md)

### Option 3: Manual Deployment to Azure

**Prerequisites:**
- Azure CLI installed and authenticated
- Terraform >= 1.5.0
- Python 3.10+
- kubectl
- Docker (for building container images)

#### 1. Deploy Infrastructure

```bash
cd terraform

# Initialize Terraform
terraform init

# Review the plan
terraform plan

# Apply the infrastructure
terraform apply

# Save outputs for later use
terraform output -json > ../outputs.json
```

### 2. Configure kubectl

```bash
# Get AKS credentials
az aks get-credentials \
  --resource-group cibus-devops-rg \
  --name cibus-aks-cluster

# Verify connection
kubectl get nodes
```

### 3. Run DNS Migration Script

```bash
cd scripts

# Install dependencies
pip install -r requirements.txt

# Run the migration tool
python dns_migration.py \
  --inventory onprem_inventory.json \
  --output dns_records.auto.tfvars \
  --subscription-id <YOUR_SUBSCRIPTION_ID> \
  --resource-group cibus-devops-rg \
  --dns-zone cibus.internal

# Apply the generated DNS records
cd ../terraform
terraform apply -var-file="../scripts/dns_records.auto.tfvars"
```

### 4. Build and Push Container Image

```bash
cd kubernetes

# Login to Azure Container Registry (create one first)
az acr login --name <YOUR_ACR_NAME>

# Build the image
docker build -t <YOUR_ACR_NAME>.azurecr.io/hello-world-api:latest .

# Push the image
docker push <YOUR_ACR_NAME>.azurecr.io/hello-world-api:latest
```

### 5. Install ArgoCD

```bash
# Create ArgoCD namespace
kubectl create namespace argocd

# Install ArgoCD
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# Wait for ArgoCD to be ready
kubectl wait --for=condition=ready pod -l app.kubernetes.io/name=argocd-server -n argocd --timeout=300s

# Get ArgoCD admin password
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d
```

### 6. Deploy Application via ArgoCD

```bash
cd argocd

# Create the AppProject (optional but recommended)
kubectl apply -f appproject.yaml

# Create the Application
kubectl apply -f application.yaml

# Watch the sync status
kubectl get applications -n argocd -w
```

## 🔍 Monitoring

### View Logs

```bash
# Get pod logs
kubectl logs -n cibus-app -l app=hello-world-api --tail=100 -f
```

### Run KQL Queries

1. Open Azure Portal
2. Navigate to your Log Analytics Workspace
3. Click on "Logs"
4. Copy and paste queries from `monitoring/` directory

### Test the Application

```bash
# Port forward to test locally
kubectl port-forward -n cibus-app svc/hello-world-api 8080:80

# Test the endpoint
curl http://localhost:8080/
```

## 🔒 Security Features

### Network Security
- **Hub-Spoke Architecture**: Isolated network segments
- **User-Defined Routes (UDR)**: Traffic flows through firewall placeholder
- **Network Security Groups**: Least privilege access rules
- **Network Policies**: Pod-level network segmentation
- **Private AKS Cluster**: API server not exposed to internet

### Application Security
- **Non-root containers**: Runs as user 1000
- **Read-only root filesystem**: Prevents tampering
- **Resource limits**: Prevents resource exhaustion
- **Security contexts**: Drops all capabilities
- **RBAC**: Azure AD integration for access control

### Monitoring Security
- **Diagnostic logging**: All AKS control plane logs collected
- **Alert on 5xx errors**: Detects application failures
- **Latency monitoring**: Identifies performance issues

## 📊 Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│                     Azure Cloud                         │
│                                                          │
│  ┌─────────────┐           ┌──────────────────────┐    │
│  │  Hub VNet   │◄─────────►│    Spoke VNet        │    │
│  │  10.0.0.0/16│           │    10.1.0.0/16       │    │
│  │             │           │                      │    │
│  │  ┌────────┐ │           │  ┌─────────────────┐│    │
│  │  │Firewall│ │           │  │  AKS Cluster    ││    │
│  │  │Subnet  │ │           │  │  ┌───────────┐  ││    │
│  │  └────────┘ │           │  │  │  Pods     │  ││    │
│  │             │           │  │  │  +UDR     │  ││    │
│  │  ┌────────┐ │           │  │  └───────────┘  ││    │
│  │  │Gateway │ │           │  └─────────────────┘│    │
│  │  │Subnet  │ │           │                      │    │
│  │  └────────┘ │           │  ┌─────────────────┐│    │
│  └─────────────┘           │  │Private DNS Zone ││    │
│                             │  │cibus.internal   ││    │
│                             │  └─────────────────┘│    │
│                             └──────────────────────┘    │
│                                                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │         Monitoring & Logging                     │  │
│  │  ┌─────────────────┐  ┌────────────────────┐   │  │
│  │  │Log Analytics    │  │Application Insights│   │  │
│  │  │Workspace        │  │                    │   │  │
│  │  └─────────────────┘  └────────────────────┘   │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## 🔧 Customization

### Modify Network Configuration

Edit `terraform/variables.tf`:
```hcl
variable "spoke_address_space" {
  default = ["10.1.0.0/16"]  # Change to your desired CIDR
}
```

### Adjust AKS Node Size

Edit `terraform/variables.tf`:
```hcl
variable "vm_size" {
  default = "Standard_D4s_v3"  # Larger VM size
}

variable "node_count" {
  default = 3  # More nodes
}
```

### Configure Application Replicas

Edit `kubernetes/deployment.yaml`:
```yaml
spec:
  replicas: 5  # Increase replicas
```

## 🐛 Troubleshooting

### Terraform Issues

```bash
# Check current state
terraform state list

# Refresh state
terraform refresh

# Fix state drift
terraform apply -refresh-only
```

### AKS Access Issues

```bash
# Verify credentials
az aks get-credentials \
  --resource-group cibus-devops-rg \
  --name cibus-aks-cluster \
  --overwrite-existing

# Check cluster status
az aks show \
  --resource-group cibus-devops-rg \
  --name cibus-aks-cluster \
  --query "powerState"
```

### ArgoCD Sync Issues

```bash
# Check application status
kubectl describe application hello-world-api -n argocd

# Force sync
kubectl patch application hello-world-api -n argocd \
  --type merge \
  -p '{"operation":{"initiatedBy":{"username":"admin"},"sync":{"revision":"HEAD"}}}'
```

## 📝 TODO Items for Production

- [ ] Configure Azure Firewall in Hub VNet
- [ ] Set up Azure Container Registry with vulnerability scanning
- [ ] Implement Azure Key Vault for secrets management
- [ ] Configure backup and disaster recovery
- [ ] Set up CI/CD pipeline (Azure DevOps or GitHub Actions)
- [ ] Implement pod security policies
- [ ] Configure Azure Application Gateway for ingress
- [ ] Set up Azure Front Door for global load balancing
- [ ] Implement Azure Policy for governance
- [ ] Configure cost management and budgets

## 📚 References

- [Azure AKS Documentation](https://docs.microsoft.com/en-us/azure/aks/)
- [Terraform Azure Provider](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs)
- [ArgoCD Documentation](https://argo-cd.readthedocs.io/)
- [Azure Monitor KQL Reference](https://docs.microsoft.com/en-us/azure/data-explorer/kusto/query/)

## 👥 Contributors

- DevOps Team

## 📄 License

Internal use only - Cibus Organization
