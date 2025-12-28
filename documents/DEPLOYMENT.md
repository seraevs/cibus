# Deployment Guide

## Quick Start (< 30 minutes)

### Phase 1: Infrastructure Setup (10 minutes)

1. **Authenticate with Azure**
   ```bash
   az login
   az account set --subscription <SUBSCRIPTION_ID>
   ```

2. **Deploy Infrastructure**
   ```bash
   cd terraform
   terraform init
   terraform plan -out=tfplan
   terraform apply tfplan
   ```

3. **Get AKS Credentials**
   ```bash
   az aks get-credentials \
     --resource-group cibus-devops-rg \
     --name cibus-aks-cluster
   ```

### Phase 2: DNS Migration (5 minutes)

1. **Run Migration Script**
   ```bash
   cd ../scripts
   pip install -r requirements.txt
   
   python dns_migration.py \
     --inventory onprem_inventory.json \
     --output dns_records.auto.tfvars \
     --subscription-id $(az account show --query id -o tsv) \
     --resource-group cibus-devops-rg \
     --dns-zone cibus.internal
   ```

2. **Apply DNS Records**
   ```bash
   cd ../terraform
   terraform apply -var-file="../scripts/dns_records.auto.tfvars" -auto-approve
   ```

### Phase 3: Application Deployment (10 minutes)

1. **Create Azure Container Registry** (if not exists)
   ```bash
   ACR_NAME="cibusacr$(openssl rand -hex 4)"
   az acr create \
     --resource-group cibus-devops-rg \
     --name $ACR_NAME \
     --sku Standard
   ```

2. **Build and Push Container**
   ```bash
   cd ../kubernetes
   az acr login --name $ACR_NAME
   
   docker build -t $ACR_NAME.azurecr.io/hello-world-api:v1.0.0 .
   docker push $ACR_NAME.azurecr.io/hello-world-api:v1.0.0
   ```

3. **Attach ACR to AKS**
   ```bash
   az aks update \
     --resource-group cibus-devops-rg \
     --name cibus-aks-cluster \
     --attach-acr $ACR_NAME
   ```

4. **Update Image in Deployment**
   ```bash
   sed -i "s|<ACR_NAME>|$ACR_NAME|g" deployment.yaml
   ```

### Phase 4: ArgoCD Setup (5 minutes)

1. **Install ArgoCD**
   ```bash
   kubectl create namespace argocd
   kubectl apply -n argocd -f \
     https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
   
   # Wait for ArgoCD
   kubectl wait --for=condition=ready pod \
     -l app.kubernetes.io/name=argocd-server \
     -n argocd --timeout=300s
   ```

2. **Deploy Application**
   ```bash
   cd ../argocd
   kubectl apply -f application.yaml
   ```

3. **Verify Deployment**
   ```bash
   kubectl get pods -n cibus-app
   kubectl get applications -n argocd
   ```

## Validation Steps

### 1. Test Application

```bash
# Port forward
kubectl port-forward -n cibus-app svc/hello-world-api 8080:80 &

# Test endpoint
curl http://localhost:8080/
curl http://localhost:8080/health

# Stop port forward
kill %1
```

### 2. Verify ArgoCD Self-Heal

```bash
# Make manual change to deployment
kubectl scale deployment hello-world-api -n cibus-app --replicas=5

# Watch ArgoCD restore it back to 3 (configured replicas)
kubectl get deployment hello-world-api -n cibus-app -w
# After a few seconds, it should revert to 3 replicas
```

### 3. Check Monitoring

```bash
# Get Log Analytics Workspace ID
WORKSPACE_ID=$(az monitor log-analytics workspace show \
  --resource-group cibus-devops-rg \
  --workspace-name cibus-log-analytics \
  --query customerId -o tsv)

echo "Log Analytics Workspace ID: $WORKSPACE_ID"
echo "Use this in Azure Portal to run KQL queries"
```

## Post-Deployment Configuration

### Configure ArgoCD UI Access

```bash
# Get admin password
kubectl -n argocd get secret argocd-initial-admin-secret \
  -o jsonpath="{.data.password}" | base64 -d; echo

# Port forward to ArgoCD UI
kubectl port-forward svc/argocd-server -n argocd 8080:443

# Open browser to https://localhost:8080
# Username: admin
# Password: (from above command)
```

### Set Up Git Repository (for real deployment)

1. Create a Git repository for your Kubernetes manifests
2. Push the `kubernetes/` directory contents
3. Update `argocd/application.yaml`:
   ```yaml
   source:
     repoURL: https://github.com/your-org/your-repo.git
     targetRevision: main
     path: kubernetes
   ```
4. Apply the updated application manifest

## Cleanup

To destroy all resources:

```bash
cd terraform
terraform destroy -auto-approve
```

## Troubleshooting

### Issue: Cannot access AKS cluster

**Solution:**
```bash
# Reset credentials
az aks get-credentials \
  --resource-group cibus-devops-rg \
  --name cibus-aks-cluster \
  --overwrite-existing

# Verify
kubectl get nodes
```

### Issue: Docker push fails to ACR

**Solution:**
```bash
# Re-login to ACR
az acr login --name $ACR_NAME

# Check ACR status
az acr check-health --name $ACR_NAME
```

### Issue: ArgoCD not syncing

**Solution:**
```bash
# Check application status
kubectl describe application hello-world-api -n argocd

# Check ArgoCD logs
kubectl logs -n argocd -l app.kubernetes.io/name=argocd-application-controller

# Force sync
kubectl patch application hello-world-api -n argocd \
  --type merge \
  -p '{"metadata":{"annotations":{"argocd.argoproj.io/refresh":"hard"}}}'
```

### Issue: Pods not starting

**Solution:**
```bash
# Check pod status
kubectl get pods -n cibus-app

# Describe pod
kubectl describe pod -n cibus-app <POD_NAME>

# Check logs
kubectl logs -n cibus-app <POD_NAME>

# Common issues:
# - Image pull errors: Verify ACR is attached to AKS
# - Resource limits: Check cluster has sufficient resources
```

## Next Steps

1. **Set up CI/CD Pipeline**
   - Configure GitHub Actions or Azure DevOps
   - Automate image builds on commit
   - Update ArgoCD to track tags

2. **Configure Ingress**
   - Install NGINX Ingress Controller
   - Set up SSL/TLS certificates
   - Configure DNS for external access

3. **Enhance Security**
   - Enable Azure AD Pod Identity
   - Implement Key Vault integration
   - Configure Pod Security Standards

4. **Optimize Costs**
   - Review resource requests/limits
   - Enable AKS cluster autoscaler
   - Set up Azure Cost Management alerts
