# Pipeline Flow Diagram

This document contains visual diagrams of the CI/CD pipeline flow.

## Overall Pipeline Flow

```mermaid
graph TB
    Start[Developer Commits to main] --> TriggerTF{Changes in<br/>terraform/?}
    TriggerTF -->|Yes| TFPlan[Terraform Plan Stage]
    TriggerTF -->|No| TriggerArgo{Changes in<br/>argocd/ or<br/>kubernetes/?}
    
    TFPlan --> TFValidate[Validate & Security Scan]
    TFValidate --> TFPlanOutput[Generate Plan]
    TFPlanOutput --> Approval[Manual Approval Gate]
    
    Approval -->|Approved| TFApply[Terraform Apply]
    Approval -->|Rejected| End1[Pipeline Stopped]
    
    TFApply --> TFValidation[Post-Deployment Validation]
    TFValidation --> PublishKube[Publish kubeconfig]
    PublishKube --> InfraComplete[Infrastructure Ready]
    
    TriggerArgo -->|Yes| ArgoInstall[Install ArgoCD on AKS]
    InfraComplete --> ArgoInstall
    
    ArgoInstall --> ArgoConfigure[Configure ArgoCD]
    ArgoConfigure --> BuildDocker[Build Docker Image]
    BuildDocker --> PushACR[Push to ACR]
    PushACR --> DeployApp[Deploy via GitOps]
    DeployApp --> TestSelfHeal[Test Self-Healing]
    TestSelfHeal --> End2[Deployment Complete]
    
    style Start fill:#90EE90
    style Approval fill:#FFD700
    style TFApply fill:#87CEEB
    style DeployApp fill:#87CEEB
    style End2 fill:#90EE90
    style End1 fill:#FF6B6B
```

## Terraform Pipeline Stages

```mermaid
graph LR
    A[Plan Stage] --> B[Terraform Init]
    B --> C[Terraform Validate]
    C --> D[Format Check]
    D --> E[Security Scan<br/>Checkov]
    E --> F[Terraform Plan]
    F --> G[Publish Artifacts]
    
    G --> H[Approval Stage]
    H --> I{Review & Approve}
    
    I -->|Approved| J[Apply Stage]
    I -->|Rejected| Z[Stop]
    
    J --> K[Download Artifacts]
    K --> L[Terraform Init]
    L --> M[Terraform Apply]
    M --> N[Get AKS Credentials]
    N --> O[Publish kubeconfig]
    
    O --> P[Validate Stage]
    P --> Q[Check Node Status]
    Q --> R[Verify System Pods]
    R --> S[Network Validation]
    
    style I fill:#FFD700
    style M fill:#87CEEB
    style S fill:#90EE90
    style Z fill:#FF6B6B
```

## ArgoCD Pipeline Stages

```mermaid
graph TB
    A1[Install ArgoCD Stage] --> A2[Get AKS Credentials]
    A2 --> A3[Create Namespace]
    A3 --> A4[Install ArgoCD]
    A4 --> A5[Expose Server]
    A5 --> A6[Get Admin Password]
    
    A6 --> B1[Configure Stage]
    B1 --> B2[Apply AppProject]
    B2 --> B3[Configure Settings]
    
    B3 --> C1[Deploy App Stage]
    C1 --> C2[Create App Namespace]
    C2 --> C3[Build Docker Image]
    C3 --> C4[Push to ACR]
    C4 --> C5[Update Manifest]
    C5 --> C6[Apply ArgoCD App]
    C6 --> C7[Wait for Sync]
    C7 --> C8[Verify Deployment]
    
    C8 --> D1[Test Self-Healing]
    D1 --> D2[Scale Deployment<br/>Manual Change]
    D2 --> D3[Wait for ArgoCD<br/>to Revert]
    D3 --> D4{Self-Heal<br/>Successful?}
    
    D4 -->|Yes| E1[Success]
    D4 -->|No| E2[Failure]
    
    style C4 fill:#87CEEB
    style C6 fill:#87CEEB
    style E1 fill:#90EE90
    style E2 fill:#FF6B6B
```

## State Management Architecture

```mermaid
graph TB
    Dev[Developer] -->|git push| Repo[Git Repository]
    Repo -->|triggers| Pipeline[Azure Pipeline]
    
    Pipeline -->|init| State{Terraform State}
    State -->|stored in| Storage[Azure Storage<br/>Blob Container]
    
    Storage -->|versioning| Versions[State Versions<br/>v1, v2, v3...]
    Storage -->|soft delete| Recovery[Deleted States<br/>7 days retention]
    Storage -->|locked by| Lock[State Lock<br/>Blob Lease]
    
    Pipeline -->|reads/writes| State
    Lock -->|prevents| Conflict[Concurrent<br/>Modifications]
    
    ResourceGroup[Resource Group<br/>tfstate-rg] -->|contains| Storage
    ResourceLock[Resource Lock<br/>CanNotDelete] -->|protects| ResourceGroup
    
    style Storage fill:#87CEEB
    style Lock fill:#FFD700
    style ResourceLock fill:#FF6B6B
```

## GitOps Flow with ArgoCD

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant Pipeline as Azure Pipeline
    participant ACR as Azure Container Registry
    participant ArgoCD as ArgoCD
    participant K8s as Kubernetes (AKS)
    
    Dev->>Git: Push code changes
    Git->>Pipeline: Trigger pipeline
    Pipeline->>Pipeline: Build Docker image
    Pipeline->>ACR: Push image
    Pipeline->>Git: Update manifest with new tag
    Git->>ArgoCD: Webhook/Poll detects change
    ArgoCD->>Git: Fetch latest manifests
    ArgoCD->>ArgoCD: Compare desired vs actual state
    ArgoCD->>K8s: Sync (apply manifests)
    K8s->>K8s: Deploy pods
    ArgoCD->>K8s: Monitor health
    
    Note over Dev,K8s: Self-Healing Process
    Dev->>K8s: Manual change (kubectl scale)
    K8s->>ArgoCD: State drift detected
    ArgoCD->>Git: Check desired state
    ArgoCD->>K8s: Revert to desired state
    K8s->>K8s: Restore correct config
```

## Network Architecture Created by Pipeline

```mermaid
graph TB
    subgraph Hub VNet [Hub VNet - 10.0.0.0/16]
        FW[Firewall Subnet<br/>10.0.1.0/24<br/>Placeholder: 10.0.1.4]
        GW[Gateway Subnet<br/>10.0.2.0/24]
        Bastion[Bastion Subnet<br/>10.0.3.0/24]
    end
    
    subgraph Spoke VNet [Spoke VNet - 10.1.0.0/16]
        AKS[AKS Subnet<br/>10.1.0.0/22]
        App[Application Subnet<br/>10.1.4.0/24]
    end
    
    Hub <-->|VNet Peering| Spoke
    
    AKS -->|UDR<br/>Next Hop| FW
    
    subgraph AKS Cluster
        System[System Nodes]
        User[User Nodes]
        Pods[Application Pods]
    end
    
    AKS -.->|runs on| System
    AKS -.->|runs on| User
    User -.->|hosts| Pods
    
    style FW fill:#FF6B6B
    style AKS fill:#87CEEB
    style Pods fill:#90EE90
```

## Deployment Timeline

```mermaid
gantt
    title Pipeline Execution Timeline
    dateFormat HH:mm
    axisFormat %H:%M
    
    section Bootstrap
    Run bootstrap script    :done, bootstrap, 00:00, 5m
    
    section Terraform Pipeline
    Plan Stage             :active, plan, 00:05, 5m
    Manual Approval        :crit, approval, 00:10, 5m
    Apply Stage            :apply, 00:15, 15m
    Validation Stage       :validate, 00:30, 2m
    
    section ArgoCD Pipeline
    Install ArgoCD         :argocd-install, 00:32, 5m
    Configure ArgoCD       :argocd-config, 00:37, 2m
    Deploy Application     :argocd-deploy, 00:39, 5m
    Test Self-Healing      :argocd-test, 00:44, 3m
    
    section Complete
    Deployment Complete    :milestone, complete, 00:47, 0m
```

## How to View These Diagrams

### Option 1: GitHub
If you push this to GitHub, the Mermaid diagrams will render automatically in the browser.

### Option 2: VS Code
1. Install "Markdown Preview Mermaid Support" extension
2. Open this file
3. Press `Ctrl+Shift+V` to preview

### Option 3: Online Tools
Copy any diagram to: https://mermaid.live/

### Option 4: Azure DevOps Wiki
Azure DevOps wiki supports Mermaid diagrams natively - just paste the code blocks.

---

## Legend

- 🟢 **Green boxes** = Success/Complete states
- 🔵 **Blue boxes** = Active processing/deployment
- 🟡 **Yellow boxes** = Approval/waiting
- 🔴 **Red boxes** = Failures/protective measures
