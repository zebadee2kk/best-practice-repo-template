# GitHub Toolkit Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### Step 1: Create GitHub Token
1. Visit [GitHub Personal Access Tokens](https://github.com/settings/tokens)
2. Create a new token with scopes:
   - `repo` - Full control of repositories
   - `admin:repo_hook` - Write access to hooks
3. Copy your token (you won't see it again!)

### Step 2: Setup Toolkit
```bash
# On macOS/Linux
./setup.sh YOUR_GITHUB_TOKEN

# On Windows
python scripts/github_audit.py
# Then set the environment variable:
# $env:GITHUB_TOKEN = 'your_token_here'
```

### Step 3: Run Your First Audit
```bash
python scripts/github_audit.py
```

Check the output:
- `github_audit_report.json` - Complete audit results
- Console output - Summary statistics

### Step 4: Review Results
The audit checks for:
✓ README files
✓ Licenses
✓ Security policies
✓ Contributing guidelines
✓ Branch protection
✓ Repository descriptions

### Step 5: Automate Settings (Optional)
```bash
# Dry run - see what would happen
python automation/github_automation.py --help

# Apply to single repo
python automation/github_automation.py --repo USERNAME/REPO_NAME

# Apply to all repos
python automation/github_automation.py --all
```

## 📊 Understanding the Audit Report

### High-Level Overview
```
Total Repositories: 15
README files: 14/15
Licenses: 12/15
Security policies: 5/15
```

### Missing Items
The report shows repositories missing:
- README
- LICENSE
- SECURITY.md
- Contributing guidelines
- .gitignore

### Recommendations
Use the template to fill gaps:
```bash
cp -r templates/best-practice-repo ~/Desktop/my-new-repo
```

## 🔒 Protection Levels

### BASIC
- Enforces admin reviews
- Allows force pushes

### STANDARD (Recommended)
- Requires 1 PR review
- Enforces status checks
- Requires linear history

### STRICT
- Requires 2 PR reviews
- Enforces status checks
- Requires linear history
- Code owner approval mandatory

## 🛠️ Common Tasks

### Copy Template to New Repository
```bash
mkdir ~/my-new-project
cp -r templates/best-practice-repo/* ~/my-new-project/

# Customize it
cd ~/my-new-project
# Edit README.md, CONTRIBUTING.md, etc.
```

### Audit Only (No Changes)
```bash
python scripts/github_audit.py
# Safe - only reads data
```

### Apply Security Settings
```bash
# Single repository
python automation/github_automation.py --repo myuser/myrepo

# All repositories
python automation/github_automation.py --all --protection-level STANDARD
```

### Check What Would Change
```bash
# Review automation_changes.json after running
cat automation_changes.json
```

## 📋 Repository Checklist

After audit, ensure each repo has:

- [ ] README.md with clear description
- [ ] LICENSE file
- [ ] SECURITY.md policy
- [ ] CONTRIBUTING.md guidelines
- [ ] .gitignore configured
- [ ] Branch protection enabled
- [ ] PR review requirement
- [ ] Repository topics/tags
- [ ] Comprehensive description
- [ ] Vulnerability alerts enabled

## 🐛 Troubleshooting

### "401 Unauthorized"
Token is invalid or expired. Create a new one.

### "403 Rate Limited"
API limit exceeded. Wait 1 hour or upgrade GitHub plan.

### "404 Not Found"
Repository doesn't exist. Check spelling.

### Script won't run
Ensure Python 3.7+ and dependencies installed:
```bash
pip install -r requirements.txt
```

## 📚 Next Steps

1. **Run First Audit**: See current state
2. **Apply Template**: Copy to new projects
3. **Review Results**: Identify gaps
4. **Automate Settings**: Apply standards
5. **Monitor**: Run audits regularly

## 💡 Pro Tips

1. Run audit monthly to track progress
2. Use STANDARD security level for most projects
3. Add consistent topics to all repos
4. Require PR reviews for all production code
5. Keep documentation up-to-date

## 🆘 Need Help?

- Check `README.md` for detailed docs
- Review GitHub issue for common problems
- Enable verbose output for debugging

---
**Happy auditing! 🚀**
