#!/usr/bin/env python3
"""
GitHub Repository Audit Script
Scans all repositories for security best practices and compliance checks
"""

import os
import json
from datetime import datetime
from typing import Dict, List, Any
import requests
from pathlib import Path

class GitHubAudit:
    """Audits GitHub repositories for best practices and security"""

    def __init__(self, token: str):
        """
        Initialize with GitHub personal access token

        Args:
            token: GitHub personal access token
        """
        self.token = token
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }
        self.base_url = "https://api.github.com"
        self.audit_results = {
            "timestamp": datetime.now().isoformat(),
            "repositories": [],
            "summary": {}
        }

    def get_user_repos(self) -> List[Dict[str, Any]]:
        """
        Fetch all repositories for the authenticated user

        Returns:
            List of repository details
        """
        repos = []
        page = 1
        while True:
            url = f"{self.base_url}/user/repos?per_page=100&page={page}&sort=updated"
            response = requests.get(url, headers=self.headers)

            if response.status_code != 200:
                print(f"Error fetching repos: {response.text}")
                break

            data = response.json()
            if not data:
                break

            repos.extend(data)
            page += 1

        return repos

    def check_readme(self, owner: str, repo: str) -> bool:
        """Check if repository has a README file"""
        url = f"{self.base_url}/repos/{owner}/{repo}/readme"
        response = requests.get(url, headers=self.headers)
        return response.status_code == 200

    def check_license(self, owner: str, repo: str) -> Dict[str, Any]:
        """Check if repository has a LICENSE file"""
        url = f"{self.base_url}/repos/{owner}/{repo}/license"
        response = requests.get(url, headers=self.headers)

        if response.status_code == 200:
            data = response.json()
            return {
                "exists": True,
                "type": data.get("license", {}).get("name", "Unknown")
            }
        return {"exists": False, "type": None}

    def check_branch_protection(self, owner: str, repo: str) -> Dict[str, Any]:
        """Check branch protection rules on default branch"""
        # Get default branch
        url = f"{self.base_url}/repos/{owner}/{repo}"
        response = requests.get(url, headers=self.headers)

        if response.status_code != 200:
            return {"exists": False, "branches": []}

        default_branch = response.json().get("default_branch", "main")

        # Check branch protection
        url = f"{self.base_url}/repos/{owner}/{repo}/branches/{default_branch}/protection"
        response = requests.get(url, headers=self.headers)

        if response.status_code == 200:
            data = response.json()
            return {
                "exists": True,
                "branch": default_branch,
                "require_pr_reviews": data.get("required_pull_request_reviews") is not None,
                "require_status_checks": data.get("required_status_checks") is not None,
                "dismiss_stale_reviews": data.get("required_pull_request_reviews", {}).get("dismiss_stale_reviews", False),
                "require_code_owner_review": data.get("required_pull_request_reviews", {}).get("require_code_owner_reviews", False)
            }

        return {"exists": False, "branch": default_branch}

    def check_security_policy(self, owner: str, repo: str) -> bool:
        """Check if SECURITY.md exists"""
        url = f"{self.base_url}/repos/{owner}/{repo}/contents/SECURITY.md"
        response = requests.get(url, headers=self.headers)
        return response.status_code == 200

    def check_gitignore(self, owner: str, repo: str) -> bool:
        """Check if .gitignore exists"""
        url = f"{self.base_url}/repos/{owner}/{repo}/contents/.gitignore"
        response = requests.get(url, headers=self.headers)
        return response.status_code == 200

    def check_contributing(self, owner: str, repo: str) -> bool:
        """Check if CONTRIBUTING.md exists"""
        url = f"{self.base_url}/repos/{owner}/{repo}/contents/CONTRIBUTING.md"
        response = requests.get(url, headers=self.headers)
        return response.status_code == 200

    def get_repo_details(self, repo: Dict[str, Any]) -> Dict[str, Any]:
        """Collect detailed audit information for a repository"""
        owner = repo["owner"]["login"]
        repo_name = repo["name"]

        print(f"Auditing {owner}/{repo_name}...")

        return {
            "name": repo_name,
            "owner": owner,
            "url": repo["html_url"],
            "description": repo.get("description") or "NO DESCRIPTION",
            "visibility": repo["visibility"],
            "last_updated": repo.get("updated_at"),
            "language": repo.get("language") or "Not specified",
            "topics": repo.get("topics", []),
            "checks": {
                "has_readme": self.check_readme(owner, repo_name),
                "has_license": self.check_license(owner, repo_name),
                "has_security_policy": self.check_security_policy(owner, repo_name),
                "has_gitignore": self.check_gitignore(owner, repo_name),
                "has_contributing": self.check_contributing(owner, repo_name),
                "branch_protection": self.check_branch_protection(owner, repo_name)
            }
        }

    def audit_all_repos(self) -> Dict[str, Any]:
        """Run complete audit on all user repositories"""
        print("Fetching repositories...")
        repos = self.get_user_repos()

        if not repos:
            print("No repositories found!")
            return self.audit_results

        print(f"Found {len(repos)} repositories. Starting audit...\n")

        for repo in repos:
            details = self.get_repo_details(repo)
            self.audit_results["repositories"].append(details)

        # Calculate summary
        self._calculate_summary()

        return self.audit_results

    def _calculate_summary(self):
        """Calculate summary statistics"""
        repos = self.audit_results["repositories"]
        total = len(repos)

        summary = {
            "total_repositories": total,
            "documentation": {
                "with_readme": sum(1 for r in repos if r["checks"]["has_readme"]),
                "with_license": sum(1 for r in repos if r["checks"]["has_license"]["exists"]),
                "with_security_policy": sum(1 for r in repos if r["checks"]["has_security_policy"]),
                "with_contributing": sum(1 for r in repos if r["checks"]["has_contributing"]),
                "with_gitignore": sum(1 for r in repos if r["checks"]["has_gitignore"]),
            },
            "security": {
                "with_branch_protection": sum(1 for r in repos if r["checks"]["branch_protection"].get("exists", False)),
                "with_pr_reviews": sum(1 for r in repos if r["checks"]["branch_protection"].get("require_pr_reviews", False)),
                "with_status_checks": sum(1 for r in repos if r["checks"]["branch_protection"].get("require_status_checks", False)),
            },
            "missing_documentation": {
                "no_readme": [r["name"] for r in repos if not r["checks"]["has_readme"]],
                "no_license": [r["name"] for r in repos if not r["checks"]["has_license"]["exists"]],
                "no_security_policy": [r["name"] for r in repos if not r["checks"]["has_security_policy"]],
                "no_description": [r["name"] for r in repos if r["description"] == "NO DESCRIPTION"],
            }
        }

        self.audit_results["summary"] = summary

    def generate_report(self, output_file: str = "github_audit_report.json"):
        """Generate audit report and save to file"""
        with open(output_file, "w") as f:
            json.dump(self.audit_results, f, indent=2)

        print(f"\nAudit complete! Report saved to {output_file}")
        self._print_summary()

    def _print_summary(self):
        """Print human-readable summary"""
        summary = self.audit_results["summary"]
        total = summary["total_repositories"]

        print("\n" + "="*60)
        print("GITHUB AUDIT SUMMARY")
        print("="*60)
        print(f"\nTotal Repositories: {total}")

        print("\n📚 DOCUMENTATION:")
        print(f"  README files:    {summary['documentation']['with_readme']}/{total}")
        print(f"  Licenses:        {summary['documentation']['with_license']}/{total}")
        print(f"  Security Policy: {summary['documentation']['with_security_policy']}/{total}")
        print(f"  Contributing:    {summary['documentation']['with_contributing']}/{total}")
        print(f"  .gitignore:      {summary['documentation']['with_gitignore']}/{total}")

        print("\n🔒 SECURITY:")
        print(f"  Branch Protection: {summary['security']['with_branch_protection']}/{total}")
        print(f"  PR Reviews:        {summary['security']['with_pr_reviews']}/{total}")
        print(f"  Status Checks:     {summary['security']['with_status_checks']}/{total}")

        print("\n⚠️  MISSING DOCUMENTATION:")
        for key, repos in summary["missing_documentation"].items():
            if repos:
                print(f"\n  {key.replace('_', ' ').title()}:")
                for repo in repos[:5]:
                    print(f"    - {repo}")
                if len(repos) > 5:
                    print(f"    ... and {len(repos)-5} more")

        print("\n" + "="*60)


def main():
    """Main entry point"""
    token = os.getenv("GITHUB_TOKEN")

    if not token:
        print("Error: GITHUB_TOKEN environment variable not set")
        print("Set your token: export GITHUB_TOKEN='your_token_here'")
        return

    audit = GitHubAudit(token)
    audit.audit_all_repos()
    audit.generate_report()


if __name__ == "__main__":
    main()
