# Terraform Pipeline - Checkbox Parameter Guide

## Overview

The Terraform pipeline now uses a **runtime checkbox parameter** that appears when you manually run the pipeline. This checkbox controls whether Terraform changes are actually applied to your infrastructure.

---

## 🎯 How It Works

### Pipeline Flow with Checkbox

```
When you run the pipeline manually:

┌────────────────────────────────────┐
│  Pipeline Run Dialog               │
├────────────────────────────────────┤
│                                    │
│  ☑️ Apply Terraform Changes       │  ← THIS CHECKBOX!
│  □ (unchecked by default)          │
│                                    │
│  Environment: [dev ▼]              │
│                                    │
│  [Run Pipeline]                    │
└────────────────────────────────────┘
```

---

## ✅ Checkbox CHECKED (default: unchecked)

### What Happens:

```
Stage 1: Plan ✅
├── Terraform Init
├── Terraform Validate
├── Security Scan (Checkov)
├── Terraform Plan
└── Show Plan Output

Stage 2: Apply ✅ (RUNS because checkbox is checked)
├── Terraform Apply
├── Deploy Infrastructure
└── Get AKS Credentials

Stage 3: Validate ✅ (RUNS because Apply ran)
├── Health Checks
└── Resource Verification
```

**Result:** Infrastructure is deployed! 🚀

---

## ❌ Checkbox UNCHECKED (default)

### What Happens:

```
Stage 1: Plan ✅
├── Terraform Init
├── Terraform Validate
├── Security Scan (Checkov)
├── Terraform Plan
└── Show Plan Output
    └── Notice: "Apply stage will be SKIPPED"

Stage 2: Apply ⏭️ (SKIPPED - checkbox not checked)

Stage 3: Validate ⏭️ (SKIPPED - Apply didn't run)
```

**Result:** Only plan is generated, NO infrastructure changes! ✋

---

## 📋 Step-by-Step Usage

### Scenario 1: Review Plan Only (Don't Deploy)

**Use Case:** You want to see what Terraform will do without actually deploying.

**Steps:**

1. Go to Azure DevOps → Pipelines
2. Select "Terraform Infrastructure Pipeline"
3. Click "Run pipeline"
4. **DON'T check** the "Apply Terraform Changes" box
5. Click "Run"

**Result:**
```
✅ Plan generated and shown
❌ No infrastructure changes made
⏭️ Apply stage skipped
⏭️ Validate stage skipped
```

**Perfect for:**
- Initial review of changes
- Checking what will happen
- Security/cost review
- Sharing plan with team

---

### Scenario 2: Deploy Infrastructure (After Reviewing Plan)

**Use Case:** You've reviewed the plan and want to deploy the changes.

**Steps:**

1. Go to Azure DevOps → Pipelines
2. Select "Terraform Infrastructure Pipeline"
3. Click "Run pipeline"
4. **✅ CHECK** the "Apply Terraform Changes" box
5. Select environment (dev/staging/production)
6. Click "Run"

**Result:**
```
✅ Plan generated
✅ Infrastructure deployed
✅ Health checks run
✅ AKS credentials saved
```

---

## 🎨 Visual Guide

### Pipeline Run Dialog

```
┌──────────────────────────────────────────────┐
│  Run pipeline                                │
├──────────────────────────────────────────────┤
│                                              │
│  Branch/tag                                  │
│  ┌────────────────────┐                     │
│  │ main            ▼  │                     │
│  └────────────────────┘                     │
│                                              │
│  Parameters                                  │
│                                              │
│  ☑️ Apply Terraform Changes                 │
│  └─ Check to deploy infrastructure          │
│     Default: unchecked                       │
│                                              │
│  Environment                                 │
│  ┌────────────────────┐                     │
│  │ dev             ▼  │                     │
│  └────────────────────┘                     │
│     Options: dev, staging, production        │
│                                              │
│  ┌──────────────────┐                       │
│  │  Run pipeline    │                       │
│  └──────────────────┘                       │
│                                              │
└──────────────────────────────────────────────┘
```

---

## 🔍 What You'll See in Pipeline Output

### When Checkbox is UNCHECKED

After the Plan stage completes:

```bash
========================================
TERRAFORM PLAN COMPLETE
========================================

Review the plan output above carefully.

⚠️  NEXT STEPS:

❌ 'Apply Terraform Changes' checkbox is NOT CHECKED
➡️  The Apply stage will be SKIPPED
➡️  No infrastructure changes will be made

To deploy infrastructure:
1. Review the plan output above
2. Re-run this pipeline
3. Check the 'Apply Terraform Changes' checkbox

========================================
```

### When Checkbox is CHECKED

After the Plan stage completes:

```bash
========================================
TERRAFORM PLAN COMPLETE
========================================

Review the plan output above carefully.

⚠️  NEXT STEPS:

✅ 'Apply Terraform Changes' checkbox is CHECKED
➡️  The Apply stage will run automatically
➡️  Infrastructure changes will be deployed

========================================
```

Then in the Apply stage:

```bash
========================================
TERRAFORM APPLY STARTING
========================================
Environment: dev
Apply Checkbox: true
This will deploy infrastructure changes!
========================================
```

---

## 💡 Best Practices

### ✅ DO:

1. **First run WITHOUT checkbox** (plan only)
   ```
   Run 1: □ Apply Terraform Changes
   → Review plan output
   → Check for issues
   ```

2. **Second run WITH checkbox** (deploy)
   ```
   Run 2: ☑️ Apply Terraform Changes
   → Deploy infrastructure
   → Verify deployment
   ```

3. **Always review the plan** before checking the box
4. **Use appropriate environment** (dev → staging → production)
5. **Document why you're deploying** in the run description

### ❌ DON'T:

1. **Don't blindly check the box** without reviewing plan
2. **Don't deploy to production** without testing in dev first
3. **Don't ignore warnings** in the plan output
4. **Don't check the box for initial review** runs

---

## 🔄 Typical Workflow

### Development Cycle

```
Day 1: Make Terraform Changes
├── Edit terraform code
├── Commit to feature branch
├── Create PR
└── PR validation pipeline runs (plan only)

Day 2: Review and Merge
├── Review PR and plan output
├── Merge to main branch
└── Main pipeline triggers automatically (plan only, checkbox unchecked by default)

Day 3: Deploy to Dev
├── Review plan from automatic run
├── Manually run pipeline
├── ☑️ Check "Apply Terraform Changes"
├── Select "dev" environment
└── Click Run → Infrastructure deployed to dev

Day 4: Deploy to Staging
├── Test in dev environment
├── Manually run pipeline
├── ☑️ Check "Apply Terraform Changes"
├── Select "staging" environment
└── Click Run → Infrastructure deployed to staging

Day 5: Deploy to Production
├── Test in staging environment
├── Get approval from team
├── Manually run pipeline
├── ☑️ Check "Apply Terraform Changes"
├── Select "production" environment
└── Click Run → Infrastructure deployed to production
```

---

## 📊 Comparison with Manual Approval

| Feature | Checkbox Parameter | Manual Approval |
|---------|-------------------|-----------------|
| **When decided** | Before pipeline starts | During pipeline run |
| **Who decides** | Person running pipeline | Designated approver |
| **Flexibility** | Quick to change | Fixed process |
| **Best for** | Dev/testing environments | Production deployments |
| **Email notification** | No | Yes |
| **Audit trail** | Pipeline run parameters | Approval history |
| **Wait time** | None | Minutes to days |

---

## 🎯 Example Scenarios

### Scenario 1: "I just want to see what will change"

```
☑️ Steps:
1. Run pipeline
2. Leave checkbox UNCHECKED
3. Review plan output
4. No deployment happens
```

**Output:**
```
Plan: 15 to add, 2 to change, 0 to destroy
[Apply stage skipped]
```

---

### Scenario 2: "I'm confident, deploy immediately"

```
☑️ Steps:
1. Run pipeline  
2. CHECK the checkbox ✅
3. Select environment
4. Click Run
5. Infrastructure deployed automatically
```

**Output:**
```
Plan: 15 to add, 2 to change, 0 to destroy
Apply: Running...
Apply complete! Resources: 15 added, 2 changed, 0 destroyed
```

---

### Scenario 3: "Review first, then deploy"

```
☑️ Run 1 - Review:
1. Run pipeline
2. Checkbox UNCHECKED
3. Review plan
4. Looks good!

☑️ Run 2 - Deploy:
1. Run pipeline again
2. Checkbox CHECKED ✅
3. Deploy happens
```

---

## 🛠️ Configuration Details

### Pipeline YAML

```yaml
# Runtime Parameters
parameters:
  - name: terraformApply
    displayName: '☑️ Apply Terraform Changes (check to deploy infrastructure)'
    type: boolean
    default: false  # Unchecked by default (safe!)
  
  - name: environment
    displayName: 'Environment'
    type: string
    default: 'dev'
    values:
      - dev
      - staging
      - production

# Apply stage only runs if checkbox is checked
- stage: Apply
  condition: and(succeeded(), eq('${{ parameters.terraformApply }}', 'true'))
```

---

## 🔐 Security Considerations

### Safe by Default

✅ Checkbox is **unchecked by default**
- Prevents accidental deployments
- Forces intentional action
- First run is always plan-only

### Environment Selection

✅ Separate environments for safe progression
- Dev: Test changes safely
- Staging: Verify before production
- Production: Final deployment

### Audit Trail

✅ Every deployment is logged
- Who ran the pipeline
- Which parameters were selected
- When deployment occurred
- What changes were made

---

## 🚀 Quick Reference

### To Review Plan Only:
```
Run pipeline
□ Apply Terraform Changes (leave unchecked)
[Run]
```

### To Deploy Infrastructure:
```
Run pipeline
☑️ Apply Terraform Changes (CHECK THIS!)
Select environment
[Run]
```

---

## 📖 Summary

**The checkbox parameter gives you:**

✅ **Full control** - Deploy only when you explicitly choose to
✅ **Safety** - Default is no deployment (unchecked)
✅ **Flexibility** - Review first, deploy later
✅ **Simplicity** - One checkbox, clear behavior
✅ **Speed** - No waiting for approvals
✅ **Clarity** - Pipeline shows what will happen

**Key Point:**
> **Unchecked = Plan only, Checked = Plan + Deploy**

It's that simple! 🎯

---

## 🆘 Troubleshooting

### Issue: Apply stage always skipped

**Cause:** Checkbox is unchecked

**Solution:** 
1. Re-run pipeline
2. ✅ Check "Apply Terraform Changes"
3. Run pipeline

---

### Issue: Can't find the checkbox

**Cause:** Running from automated trigger (PR/commit)

**Solution:**
1. Go to Pipelines
2. Click "Run pipeline" manually
3. Checkbox will appear in dialog

---

### Issue: Want to require approval for production

**Solution:**
Configure Azure DevOps Environment approvals:
1. Go to Pipelines → Environments
2. Select "production"
3. Add Approvals and checks
4. Require manual approval

---

**That's it! The checkbox gives you simple, powerful control over your deployments.** 🎉
