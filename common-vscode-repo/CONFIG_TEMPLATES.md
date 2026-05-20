# Configuration Templates

This directory contains example configurations for the GitHub Toolkit.

## Environment Configuration

### .env File Template

```bash
# GitHub API Configuration
GITHUB_TOKEN=<set-in-local-env>

# Optional: Proxy settings
# HTTP_PROXY=http://proxy.example.com:8080
# HTTPS_PROXY=http://proxy.example.com:8080

# Optional: API Rate Limiting
# API_RATE_LIMIT_THRESHOLD=4000
```

### How to Create

1. Create `.env` file in toolkit root
2. Add your GitHub token
3. Source before running scripts:
   ```bash
   source .env
   python scripts/github_audit.py
   ```

## GitHub Automation Config

### Custom Repository Settings

Create `automation_config.json`:

```json
{
  "repositories": {
    "my-username/production-app": {
      "protection_level": "STRICT",
      "requires_reviews": 2,
      "requires_status_checks": true,
      "dismiss_stale_reviews": false,
      "require_code_owner_review": true,
      "topics": ["production", "critical"]
    },
    "my-username/experimental-project": {
      "protection_level": "BASIC",
      "requires_reviews": 1,
      "topics": ["experimental", "research"]
    }
  },
  "defaults": {
    "protection_level": "STANDARD",
    "enable_vulnerability_alerts": true,
    "enable_secret_scanning": true
  }
}
```

## Repository Template Customization

### Organization-Specific Template

```bash
# Create custom template
mkdir templates/myorg-template
cp -r templates/best-practice-repo/* templates/myorg-template/

# Customize README.md
# - Add company logo
# - Include company guidelines
# - Add link to internal docs

# Customize workflows
# - Add organization-specific checks
# - Integrate with internal tools
# - Add deployment workflows

# Customize .gitignore
# - Add organization-specific patterns
# - Include internal build artifacts
```

### GitHub Actions Workflow Customization

For Python projects:
```yaml
# .github/workflows/tests.yml
name: Tests
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ['3.8', '3.9', '3.10', '3.11']

    steps:
    - uses: actions/checkout@v3
    - uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}
    - run: pip install -r requirements.txt
    - run: pytest
```

## Audit Report Configuration

### Filtered Audit

Modify `scripts/github_audit.py`:

```python
def get_user_repos(self, language=None, archived=False):
    """Fetch repos with filter"""
    repos = []
    # ... existing code ...

    if not language and not archived:
        return repos

    filtered = []
    for repo in repos:
        if language and repo.get("language") != language:
            continue
        if archived and repo.get("archived"):
            continue
        filtered.append(repo)

    return filtered
```

Usage:
```python
audit = GitHubAudit(credential)
# Only audit Python repos
repos = audit.get_user_repos(language="Python")
```

## CI/CD Integration

### GitHub Actions: Monthly Audit

```yaml
name: Monthly Audit

on:
  schedule:
    - cron: '0 0 1 * *'  # First day of month

jobs:
  audit:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - uses: actions/setup-python@v4
      with:
        python-version: '3.10'

    - name: Run audit
      env:
        GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
      run: python scripts/github_audit.py

    - name: Upload report
      uses: actions/upload-artifact@v3
      with:
        name: audit-report
        path: github_audit_report.json
```

### GitLab CI: Automation

```yaml
automate-repos:
  stage: setup
  script:
    - pip install -r requirements.txt
    - python automation/github_automation.py --all
  artifacts:
    paths:
      - automation_changes.json
  only:
    - schedules
```

## Organization Policies

### Protection Policy

Apply to all org repositories:
```json
{
  "organization": "my-org",
  "policies": {
    "default_branch": "main",
    "branch_protection": {
      "required_status_checks": true,
      "required_pull_request_reviews": 1,
      "dismiss_stale_reviews": true
    },
    "required_topics": ["reviewed", "security-checked"],
    "require_description": true
  }
}
```

### Documentation Policy

Enforce across organization:
1. README.md - Required for all repos
2. LICENSE - MIT or Apache 2.0
3. SECURITY.md - For projects accepting contributions
4. CONTRIBUTING.md - For public projects

## Integration Examples

### Slack Notifications

```python
import slack

def send_audit_report(report, webhook_url):
    client = slack.WebhookClient(webhook_url)
    summary = report["summary"]

    message = f"""
    📊 GitHub Audit Report

    Total Repos: {summary['total_repositories']}
    With README: {summary['documentation']['with_readme']}
    With License: {summary['documentation']['with_license']}
    """

    client.send_text(message)
```

### Email Reports

```python
import smtplib

def email_report(report, recipient):
    # Build HTML email with report
    # Send via SMTP
    pass
```

### Dashboard Integration

Store reports for dashboard:
```bash
# Upload to cloud storage
aws s3 cp github_audit_report.json s3://my-bucket/reports/

# Or database
python -c "
import json, pymongo
with open('github_audit_report.json') as f:
    data = json.load(f)
    db.audits.insert_one(data)
"
```

---

See main README.md for usage instructions.
