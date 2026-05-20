# GitHub Toolkit - Comprehensive Guide

## Table of Contents
1. [Overview](#overview)
2. [Installation](#installation)
3. [Components](#components)
4. [Usage Guide](#usage-guide)
5. [Advanced Features](#advanced-features)
6. [Security Considerations](#security-considerations)

## Overview

The GitHub Toolkit is a complete solution for:
- **Auditing** your repositories against best practices
- **Creating** new projects with production-ready structure
- **Automating** security and compliance settings

## Installation

### Prerequisites
- Python 3.7 or higher
- GitHub account
- Personal Access Token from GitHub

### Initial Setup

```bash
# 1. Clone/download this toolkit
cd github-toolkit

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create your GitHub token
# Visit: https://github.com/settings/tokens
# Scopes needed: repo, admin:repo_hook

# 4. Set environment variable (macOS/Linux)
export GITHUB_TOKEN='your_token_here'

# Or on Windows PowerShell:
$env:GITHUB_TOKEN = 'your_token_here'

# 5. Verify installation
python -c "import requests; print('✓ Ready to go!')"
```

## Components

### 1. GitHub Audit Script (`scripts/github_audit.py`)

**Purpose**: Scan all repositories for best practice compliance

**Features**:
- Documentation presence (README, LICENSE, SECURITY.md, CONTRIBUTING.md)
- Security configuration (branch protection, status checks)
- Repository metadata (descriptions, topics)
- Aggregate reporting

**Output**:
- JSON report with full details
- Console summary with statistics
- Lists missing items per repo

**Example**:
```bash
python scripts/github_audit.py
# Generates:
# - github_audit_report.json (full report)
# - Console output with summary
```

**Report Structure**:
```json
{
  "timestamp": "2025-02-25T10:30:00",
  "repositories": [...],
  "summary": {
    "total_repositories": 10,
    "documentation": {...},
    "security": {...},
    "missing_documentation": {...}
  }
}
```

### 2. Best Practice Template (`templates/best-practice-repo/`)

**Purpose**: Production-ready project template with all best practices included

**Includes**:
- Professional README.md with comprehensive documentation
- Security.md for vulnerability reporting
- Contributing.md for contribution guidelines
- MIT license
- Proper .gitignore
- GitHub Actions workflows (testing, security scanning)

**Usage**:
```bash
# Copy template
cp -r templates/best-practice-repo ~/new-project

# Customize
cd ~/new-project
# Edit files:
# - README.md (project name, description)
# - .github/workflows (adjust for your stack)
# - requirements.txt or package.json (dependencies)
```

**Customization**:
1. Update README with project details
2. Adjust workflows for your tech stack
3. Add your license information
4. Update contributing guidelines

### 3. GitHub Automation Script (`automation/github_automation.py`)

**Purpose**: Automatically apply security and best practice settings

**Capabilities**:
- Enable branch protection on default branch
- Configure PR review requirements
- Enable vulnerability scanning
- Enable secret scanning
- Add repository topics
- Update descriptions

**Protection Levels**:

| Level | Details |
|-------|---------|
| BASIC | Enforces admin reviews, allows force pushes |
| STANDARD | 1 PR review, status checks, no force pushes |
| STRICT | 2 PR reviews, status checks, code owner approval |

**Usage Examples**:

```bash
# Apply standard settings to one repo
python automation/github_automation.py --repo username/repo-name

# Apply to all repositories
python automation/github_automation.py --all

# Use STRICT protection level
python automation/github_automation.py --repo username/repo --protection-level STRICT

# Specify different branch
python automation/github_automation.py --repo username/repo --branch develop
```

**Output**:
- automation_changes.json with detailed change log
- Console output with status for each operation

## Usage Guide

### Scenario 1: Audit Your Current Repositories

**Goal**: See what needs improvement across all repos

```bash
# Step 1: Run audit
python scripts/github_audit.py

# Step 2: Review report
cat github_audit_report.json

# Step 3: Analyze results
# Look for:
# - Missing documentation
# - Repos without branch protection
# - Incomplete descriptions
# - Missing licenses
```

**Interpreting Results**:
- High documentation score: Most projects well-documented
- Low security score: Enable branch protection
- Many missing topics: Add relevant tags
- Missing descriptions: Update repository metadata

### Scenario 2: Create New Project

**Goal**: Start a new project with all best practices

```bash
# Step 1: Copy template
cp -r templates/best-practice-repo ~/my-new-project
cd ~/my-new-project

# Step 2: Customize main files
# Edit these files:
# - README.md: Project title and description
# - CONTRIBUTING.md: Your contribution guidelines
# - LICENSE: Update copyright year/name
# - .gitignore: Add language-specific patterns

# Step 3: Setup GitHub workflows
# For Python projects: workflows/tests.yml is ready
# For Node.js: Add npm test command
# For other languages: Create custom workflow

# Step 4: Initialize git and push
git init
git add .
git commit -m "Initial commit with best practices"
git branch -M main
git remote add origin https://github.com/USERNAME/REPO_NAME.git
git push -u origin main

# Step 5: Protect the branch (manual or via automation)
python ../automation/github_automation.py --repo USERNAME/REPO_NAME
```

### Scenario 3: Standardize Existing Repositories

**Goal**: Apply consistent settings to all projects

```bash
# Step 1: Review what will change
python automation/github_automation.py --all

# Step 2: Check the changes file
cat automation_changes.json

# Step 3: If satisfied, apply with specific level
python automation/github_automation.py --all --protection-level STANDARD

# Step 4: Verify results
python scripts/github_audit.py
# Compare with previous report
```

## Advanced Features

### Custom Audit Filtering

Modify `scripts/github_audit.py` to filter:
```python
def get_user_repos(self):
    # Add filter condition
    for repo in repos:
        if repo.get("language") == "Python":
            # Only audit Python repos
            detailed = self.get_repo_details(repo)
```

### Batch Operations

Run multiple operations:
```bash
# Audit and then automate
python scripts/github_audit.py
python automation/github_automation.py --all

# Or use batch runner
python run_batch.py --all
```

### Integration with CI/CD

Schedule regular audits:
```yaml
# In GitHub Actions
- name: Run monthly audit
  if: github.event_name == 'schedule'
  run: |
    python scripts/github_audit.py
    # Email report or upload to storage
```

### Custom Templates

Create organization-specific templates:
```bash
# Copy and modify
cp -r templates/best-practice-repo templates/my-org-template

# Customize for your organization
# - Add org-specific workflows
# - Modify README sections
# - Add team guidelines
```

## Security Considerations

### GitHub Token Management

**Best Practices**:
- Generate token with minimal required scopes
- Store token in environment variables only
- Never commit token to repositories
- Regenerate tokens regularly
- Use different tokens per machine

**Scopes Explained**:
- `repo` - Access to repositories
- `admin:repo_hook` - Repository webhooks
- `workflow` - GitHub Actions workflows

### Safe Usage

1. **Never log the token**:
   ```python
   # ❌ WRONG
   print("Credential: [REDACTED]")

   # ✅ CORRECT
   print("Token configured successfully")
   ```

2. **Use secure storage**:
   ```bash
   # ✅ Environment variable
   export GITHUB_TOKEN='...'

   # ❌ Never in code
   token = "ghp_xxx"
   ```

3. **Limit permissions**:
   - Only repo access
   - Not admin of organization
   - No user data access

### Audit Security

The audit script only reads:
- Public repository information
- Settings (branch protection)
- File presence (checked via API)

It does NOT:
- Read repository contents
- Access private data
- Modify anything
- Store credentials long-term

## Repository Configuration

### Recommended Settings

**For Public Projects**:
```
Protection Level: STANDARD
Require Reviews: 1
Require Status Checks: Yes
Dismiss Stale Reviews: Yes
```

**For Private Projects**:
```
Protection Level: STANDARD
Require Reviews: 1
Require Status Checks: Yes
Require Code Owner Review: Yes
```

**For Sensitive Projects**:
```
Protection Level: STRICT
Require Reviews: 2
Require Status Checks: Yes
Require Code Owner Review: Yes
Dismiss Stale Reviews: No
```

## Troubleshooting

### Common Issues

**"GITHUB_TOKEN not set"**
```bash
# Check token is set
echo $GITHUB_TOKEN  # macOS/Linux
echo $env:GITHUB_TOKEN  # Windows

# Set if missing
export GITHUB_TOKEN='your_token'
```

**"401 Unauthorized"**
- Token is invalid or expired
- Solution: Generate new token at https://github.com/settings/tokens

**"403 API Rate Limited"**
- Too many API calls in short time
- Solution: Wait 1 hour or upgrade GitHub plan

**"404 Repository Not Found"**
- Repository name is incorrect
- Solution: Verify exact repo name and owner

**"Workflow File Not Found"**
- GitHub Actions workflow doesn't exist
- Solution: Check .github/workflows directory exists

## Performance Tips

1. **Batch Operations**: Process multiple repos efficiently
2. **Schedule Audits**: Run during off-peak hours
3. **Cache Results**: Save reports to avoid repeated audits
4. **Monitor API**: Watch GitHub API usage

## Maintenance

### Regular Tasks

- Monthly: Run audit to track compliance
- Quarterly: Review and update templates
- Yearly: Audit protection level settings
- As needed: Update workflows and tools

### Updates

Stay informed of:
- GitHub API changes
- Security best practices
- Python package updates
- GitHub Actions updates

## Getting Help

- Read documentation in README.md
- Check GitHub Issues
- Review sample configurations
- Enable debug logging

## Next Steps

1. ✅ Set up GitHub token
2. ✅ Run first audit
3. ✅ Review audit results
4. ✅ Copy template for new projects
5. ✅ Apply automation to standardize repos
6. ✅ Schedule regular audits

---

**For questions or issues**: Review the README.md or check GitHub documentation.
