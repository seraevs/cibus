# Quick Reference Guide

## Essential Commands

### Terraform Commands
```bash
# Initialize
terraform init

# Plan
terraform plan -out=tfplan

# Apply
terraform apply tfplan

# Destroy
terraform destroy

# Show outputs
terraform output

# Format code
terraform fmt -recursive

# Validate
terraform validate
```

### Azure CLI Commands
```bash
# Login
az login

# Set subscription
az account set --subscription <SUBSCRIPTION_ID>

# Get AKS credentials
az aks get-credentials --resource-group cibus-devops-rg --name cibus-aks-cluster

# List resources
az resource list --resource-group cibus-devops-rg --output table

# Create ACR
az acr create --resource-group cibus-devops-rg --name <ACR_NAME> --sku Standard

# Attach ACR to AKS
az aks update --resource-group cibus-devops-rg --name cibus-aks-cluster --attach-acr <ACR_NAME>
```

### kubectl Commands
```bash
# Get nodes
kubectl get nodes

# Get pods in namespace
kubectl get pods -n cibus-app

# Describe pod
kubectl describe pod <POD_NAME> -n cibus-app

# Get logs
kubectl logs <POD_NAME> -n cibus-app

# Follow logs
kubectl logs -f <POD_NAME> -n cibus-app

# Port forward
kubectl port-forward svc/hello-world-api -n cibus-app 8080:80

# Scale deployment
kubectl scale deployment hello-world-api -n cibus-app --replicas=5

# Get all resources
kubectl get all -n cibus-app

# Apply manifest
kubectl apply -f deployment.yaml

# Delete resources
kubectl delete -f deployment.yaml
```

### ArgoCD Commands
```bash
# Install ArgoCD
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# Get admin password
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d

# Port forward ArgoCD UI
kubectl port-forward svc/argocd-server -n argocd 8080:443

# Get applications
kubectl get applications -n argocd

# Describe application
kubectl describe application hello-world-api -n argocd

# Force sync
kubectl patch application hello-world-api -n argocd \
  --type merge \
  -p '{"metadata":{"annotations":{"argocd.argoproj.io/refresh":"hard"}}}'
```

### Docker Commands
```bash
# Build image
docker build -t <IMAGE_NAME>:<TAG> .

# Tag image
docker tag <IMAGE_NAME>:<TAG> <ACR_NAME>.azurecr.io/<IMAGE_NAME>:<TAG>

# Push image
docker push <ACR_NAME>.azurecr.io/<IMAGE_NAME>:<TAG>

# Login to ACR
az acr login --name <ACR_NAME>

# List images in ACR
az acr repository list --name <ACR_NAME> --output table

# Show image tags
az acr repository show-tags --name <ACR_NAME> --repository <IMAGE_NAME> --output table
```

### Python Script Commands
```bash
# Install dependencies
pip install -r requirements.txt

# Run DNS migration
python dns_migration.py \
  --inventory onprem_inventory.json \
  --output dns_records.auto.tfvars \
  --subscription-id <SUBSCRIPTION_ID> \
  --resource-group cibus-devops-rg \
  --dns-zone cibus.internal

# Run with help
python dns_migration.py --help
```

## Common Tasks

### Deploy Everything from Scratch
```bash
# 1. Deploy infrastructure
cd terraform
terraform init
terraform apply

# 2. Get AKS credentials
az aks get-credentials --resource-group cibus-devops-rg --name cibus-aks-cluster

# 3. Create and configure ACR
ACR_NAME="cibusacr$(openssl rand -hex 4)"
az acr create --resource-group cibus-devops-rg --name $ACR_NAME --sku Standard
az aks update --resource-group cibus-devops-rg --name cibus-aks-cluster --attach-acr $ACR_NAME

# 4. Build and push application
cd ../kubernetes
az acr login --name $ACR_NAME
docker build -t $ACR_NAME.azurecr.io/hello-world-api:v1.0.0 .
docker push $ACR_NAME.azurecr.io/hello-world-api:v1.0.0

# 5. Update deployment manifest
sed -i "s|<ACR_NAME>|$ACR_NAME|g" deployment.yaml

# 6. Install ArgoCD
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl wait --for=condition=ready pod -l app.kubernetes.io/name=argocd-server -n argocd --timeout=300s

# 7. Deploy application
cd ../argocd
kubectl apply -f application.yaml

# 8. Verify
kubectl get pods -n cibus-app
kubectl get applications -n argocd
```

### Test the Application
```bash
# Port forward
kubectl port-forward -n cibus-app svc/hello-world-api 8080:80 &

# Test endpoints
curl http://localhost:8080/
curl http://localhost:8080/health
curl http://localhost:8080/ready

# Kill port forward
kill %1
```

### Update Application Version
```bash
# Build new version
docker build -t $ACR_NAME.azurecr.io/hello-world-api:v1.1.0 .
docker push $ACR_NAME.azurecr.io/hello-world-api:v1.1.0

# Update deployment
kubectl set image deployment/hello-world-api \
  api=$ACR_NAME.azurecr.io/hello-world-api:v1.1.0 \
  -n cibus-app

# Or update via Git and let ArgoCD sync
```

### View Logs and Metrics
```bash
# Application logs
kubectl logs -n cibus-app -l app=hello-world-api --tail=100 -f

# AKS cluster logs (in Azure Portal)
# 1. Go to Log Analytics Workspace
# 2. Click "Logs"
# 3. Run KQL queries from monitoring/ directory

# Get workspace ID
az monitor log-analytics workspace show \
  --resource-group cibus-devops-rg \
  --workspace-name cibus-log-analytics \
  --query customerId -o tsv
```

### Troubleshoot Issues
```bash
# Check pod status
kubectl get pods -n cibus-app

# Describe pod
kubectl describe pod <POD_NAME> -n cibus-app

# Get events
kubectl get events -n cibus-app --sort-by='.lastTimestamp'

# Check ArgoCD application
kubectl describe application hello-world-api -n argocd

# Check ArgoCD logs
kubectl logs -n argocd -l app.kubernetes.io/name=argocd-application-controller --tail=100

# Check node status
kubectl get nodes
kubectl describe node <NODE_NAME>
```

### Cleanup Resources
```bash
# Delete application
kubectl delete -f argocd/application.yaml
kubectl delete namespace cibus-app

# Delete ArgoCD
kubectl delete namespace argocd

# Destroy infrastructure
cd terraform
terraform destroy
```

## File Locations

| Component | Location |
|-----------|----------|
| Main Terraform | `terraform/main.tf` |
| Network Module | `terraform/modules/network/` |
| AKS Module | `terraform/modules/aks/` |
| DNS Module | `terraform/modules/dns/` |
| Monitoring Module | `terraform/modules/monitoring/` |
| DNS Migration Script | `scripts/dns_migration.py` |
| Inventory File | `scripts/onprem_inventory.json` |
| Application Code | `kubernetes/app.py` |
| Dockerfile | `kubernetes/Dockerfile` |
| K8s Deployment | `kubernetes/deployment.yaml` |
| ArgoCD Application | `argocd/application.yaml` |
| KQL Queries | `monitoring/*.kql` |

## Important Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `resource_group_name` | `cibus-devops-rg` | Resource group name |
| `location` | `eastus` | Azure region |
| `hub_address_space` | `10.0.0.0/16` | Hub VNet CIDR |
| `spoke_address_space` | `10.1.0.0/16` | Spoke VNet CIDR |
| `aks_cluster_name` | `cibus-aks-cluster` | AKS cluster name |
| `kubernetes_version` | `1.28` | Kubernetes version |
| `node_count` | `2` | Initial node count |
| `vm_size` | `Standard_D2s_v3` | Node VM size |
| `private_dns_zone_name` | `cibus.internal` | DNS zone name |

## Network Architecture

```
Hub VNet (10.0.0.0/16)
├── Firewall Subnet (10.0.1.0/24)
├── Gateway Subnet (10.0.2.0/24)
└── Bastion Subnet (10.0.3.0/24)

Spoke VNet (10.1.0.0/16)
├── AKS Subnet (10.1.0.0/22)
└── App Subnet (10.1.4.0/24)
```

## URLs and Endpoints

| Service | URL/Endpoint |
|---------|--------------|
| Application (local) | `http://localhost:8080/` |
| Health Check | `/health` |
| Readiness Check | `/ready` |
| ArgoCD UI (local) | `https://localhost:8080` |
| Azure Portal | `https://portal.azure.com` |

## Monitoring Queries

### 95th Percentile Latency
```kql
requests
| where timestamp > ago(24h)
| summarize percentile(duration, 95) by bin(timestamp, 1h)
```

### 5xx Error Rate
```kql
requests
| where timestamp > ago(1h)
| summarize 
    total = count(),
    errors_5xx = countif(resultCode startswith "5")
    by bin(timestamp, 5m)
| extend error_rate = (todouble(errors_5xx) / total) * 100
```

## Support Contacts

- DevOps Team: devops@cibus.com
- Azure Support: https://portal.azure.com (Support + troubleshooting)

## Additional Resources

- [Azure Documentation](https://docs.microsoft.com/azure/)
- [Terraform Azure Provider](https://registry.terraform.io/providers/hashicorp/azurerm/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [ArgoCD Documentation](https://argo-cd.readthedocs.io/)
