#!/usr/bin/env python3
"""Display audit report summary"""
import json

with open('github_audit_report.json', 'r') as f:
    data = json.load(f)

s = data['summary']
print("\n" + "="*60)
print("GITHUB AUDIT RESULTS")
print("="*60)
print(f"\nTotal Repositories Scanned: {s['total_repositories']}")

print(f"\nDOCUMENTATION STATUS:")
print(f"  README files:        {s['documentation']['with_readme']}/{s['total_repositories']}")
print(f"  Licenses:            {s['documentation']['with_license']}/{s['total_repositories']}")
print(f"  Security Policies:   {s['documentation']['with_security_policy']}/{s['total_repositories']}")
print(f"  Contributing Guides: {s['documentation']['with_contributing']}/{s['total_repositories']}")
print(f"  .gitignore files:    {s['documentation']['with_gitignore']}/{s['total_repositories']}")

print(f"\nSECURITY CONFIGURATION:")
print(f"  Branch Protection:   {s['security']['with_branch_protection']}/{s['total_repositories']}")
print(f"  PR Review Required:  {s['security']['with_pr_reviews']}/{s['total_repositories']}")
print(f"  Status Checks:       {s['security']['with_status_checks']}/{s['total_repositories']}")

print(f"\nMISSING DOCUMENTATION (NEEDS ATTENTION):")
print(f"  No LICENSE:          {len(s['missing_documentation']['no_license'])} repos")
print(f"  No SECURITY.md:      {len(s['missing_documentation']['no_security_policy'])} repos")
print(f"  No Description:      {len(s['missing_documentation']['no_description'])} repos")

if s['missing_documentation']['no_license']:
    print(f"\n  Repos missing LICENSE:")
    for repo in s['missing_documentation']['no_license'][:5]:
        print(f"    - {repo}")
    if len(s['missing_documentation']['no_license']) > 5:
        print(f"    ... and {len(s['missing_documentation']['no_license']) - 5} more")

print("\n" + "="*60)
print("RECOMMENDATIONS:")
print("="*60)
print("\n1. Add LICENSE files to projects (especially public repos)")
print("2. Create SECURITY.md for security policies")
print("3. Enable branch protection on main branch")
print("4. Require PR reviews for all merge requests")
print("5. Add repository descriptions where missing")
print(f"\nFull report saved to: github_audit_report.json")
print("="*60 + "\n")
