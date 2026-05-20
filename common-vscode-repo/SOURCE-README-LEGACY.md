# GitHub Toolkit

A comprehensive suite of tools for managing, auditing, and automating GitHub repositories with best practices and security standards.

## 🎯 Overview

This toolkit includes three main components:

### 1. GitHub Audit Script
Scans all your repositories and generates a comprehensive report on:
- Documentation completeness (README, LICENSE, CONTRIBUTING, SECURITY.md)
- Security configuration (branch protection, PR reviews)
- Repository metadata (descriptions, topics)

### 2. Best Practice Repository Template
A complete template with production-ready structure including:
- Professional README with badges and examples
- Security policy and code of conduct
- Contributing guidelines
- GitHub Actions workflows for testing and security
- Proper .gitignore configuration
- MIT License

### 3. GitHub Automation Script
Automatically applies security settings across repositories:
- Branch protection rules
- Vulnerability alerts
- Secret scanning
- Repository metadata updates
- Bulk configuration management

## 📋 Prerequisites

- Python 3.7+
- GitHub Personal Access Token with `repo` and `admin:repo_hook` scopes
- packages in `requirements.txt`

## 🚀 Quick Start

### Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Set your GitHub token
export GITHUB_TOKEN='your_personal_access_token_here'
```

### Option 1: Audit Your Repositories

```bash
# Run the audit script
python scripts/github_audit.py

# View the JSON report
cat github_audit_report.json
```

### Option 2: Copy Best Practice Template

```bash
# Copy template to your new repository
cp -r templates/best-practice-repo /path/to/new/repo

# Customize with your project details
# - Update README.md with your project name and description
# - Update CONTRIBUTING.md with your guidelines
# - Customize GitHub workflows
```

### Option 3: Automate Repository Settings

```bash
# Apply standard settings to a single repository
python automation/github_automation.py --repo YOUR_USERNAME/REPO_NAME

# Apply to all repositories
python automation/github_automation.py --all

# With custom protection level
python automation/github_automation.py --repo YOUR_USERNAME/REPO_NAME --protection-level STRICT

# View automation changes
cat automation_changes.json
```

## 📁 Directory Structure

```
github-toolkit/
├── scripts/
│   └── github_audit.py           # Main audit script
├── automation/
│   └── github_automation.py       # Automation script
├── templates/
│   └── best-practice-repo/        # Repository template
│       ├── README.md
│       ├── CONTRIBUTING.md
│       ├── SECURITY.md
│       ├── LICENSE
│       ├── .gitignore
│       └── .github/
│           └── workflows/
│               ├── tests.yml
│               └── security.yml
├── requirements.txt               # Python dependencies
└── README.md                      # This file
```

## 🔧 Configuration

### GitHub Token Setup

1. Go to https://github.com/settings/tokens
2. Click "Generate new token"
3. Select scopes:
   - `repo` (full control of private repositories)
   - `admin:repo_hook` (write access to hooks)
   - `workflow` (update GitHub Actions workflows)
4. Generate and copy the token
5. Set as environment variable: `export GITHUB_TOKEN='token_here'`

### Audit Configuration

The audit script generates a report with:
- Repository listing
- Documentation status
- Security configuration
- Summary statistics

### Automation Configuration

Customize automation behavior:

```python
config = {
    "branch": "main",
    "protection_level": "STANDARD",  # BASIC, STANDARD, or STRICT
    "enable_vulnerability_alerts": True,
    "enable_secret_scanning": True,
    "topics": ["reviewed", "production-ready"]
}
```

## 📊 Audit Report Example

```json
{
  "timestamp": "2025-02-25T10:30:00",
  "repositories": [
    {
      "name": "my-project",
      "checks": {
        "has_readme": true,
        "has_license": {"exists": true, "type": "MIT"},
        "has_security_policy": false,
        "branch_protection": {"exists": true}
      }
    }
  ],
  "summary": {
    "total_repositories": 10,
    "documentation": {
      "with_readme": 9,
      "with_license": 8
    }
  }
}
```

## 🔒 Security Features

### Branch Protection
- Enforce admin reviews
- Require status checks
- Dismiss stale reviews
- Code owner review requirements

### Scanning
- Vulnerability alerts
- Secret scanning
- Dependency checks
- OWASP scanning

### Best Practices
- Comprehensive documentation
- Code of conduct
- Security policy
- Contributing guidelines

## 📈 Audit Checklist

When running audits, the script checks:

- ✅ README exists and is comprehensive
- ✅ LICENSE file present
- ✅ Security.md security policy
- ✅ Contributing guidelines
- ✅ .gitignore properly configured
- ✅ Branch protection enabled
- ✅ PR review requirements
- ✅ Repository description populated
- ✅ Topics/tags assigned
- ✅ Vulnerability alerts enabled

## 🤝 Usage Examples

### Audit Single Repository
```bash
python scripts/github_audit.py
```

### Bulk Automation with Specific Branch
```bash
python automation/github_automation.py --all --branch main --protection-level STRICT
```

### Automation with Custom Config
Create a `config.json`:
```json
{
  "branch": "develop",
  "protection_level": "STANDARD",
  "enable_vulnerability_alerts": true
}
```

## ⚙️ Advanced Usage

### Filtering Repositories
Modify the script to filter by:
- Visibility (public/private)
- Language
- Topic
- Last updated date
- Archive status

### Custom Metrics
Track additional metrics:
- Code coverage
- Open issues
- Pull requests
- Contributors
- Commit frequency

### Integration
Use with:
- CI/CD pipelines
- Organization management tools
- Repository monitoring systems
- Compliance tools

## 🐛 Troubleshooting

### Authentication Error
```
Error: 401 Unauthorized
```
Solution: Check GITHUB_TOKEN is set and valid

### Rate Limiting
```
Error: 403 API rate limit exceeded
```
Solution: Wait 1 hour or upgrade your GitHub plan

### Branch Not Found
```
Error: 404 Branch main not found
```
Solution: Adjust branch name in --branch parameter

## 📚 Documentation

- [GitHub API Documentation](https://docs.github.com/en/rest)
- [Best Practices Guide](./docs/BEST_PRACTICES.md)
- [Security Guidelines](./docs/SECURITY.md)

## 🎓 Learning Resources

- [GitHub Security Best Practices](https://docs.github.com/en/code-security)
- [Branch Protection Guide](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)

## 📝 License

This toolkit is licensed under MIT License - see [LICENSE](LICENSE) for details.

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 💡 Tips

1. Run audit regularly (weekly/monthly) to monitor compliance
2. Start with STANDARD protection level, upgrade to STRICT as needed
3. Review audit reports for missing documentation
4. Use the template for all new repositories
5. Keep GitHub token secure - never commit it

## 🆘 Support

- Check existing issues on GitHub
- Review documentation files
- Run scripts with `--help` for options
- Enable verbose logging for debugging

## 🗺️ Roadmap

Future enhancements:
- Dashboard for audit results
- Scheduled automated audits
- Organization-level management
- Custom templates
- Compliance reporting
- Webhook integrations

---

**Version**: 1.0.0
**Last Updated**: February 2025
**Maintained by**: Your Organization
