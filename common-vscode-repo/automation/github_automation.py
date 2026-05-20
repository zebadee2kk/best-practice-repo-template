#!/usr/bin/env python3
"""
GitHub Repository Settings Automation
Automatically apply security and best practice settings across repositories
"""

import os
import json
from typing import Dict, List, Any, Optional
import requests
from enum import Enum

class BranchProtectionLevel(Enum):
    """Levels of branch protection"""
    BASIC = 1
    STANDARD = 2
    STRICT = 3

class GitHubAutomation:
    """Automates GitHub repository settings"""

    def __init__(self, token: str):
        """
        Initialize with GitHub personal access token

        Args:
            token: GitHub personal access token
        """
        self.token = token
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }
        self.base_url = "https://api.github.com"
        self.changes_log = []

    def get_user_repos(self, filter_type: str = "all") -> List[Dict[str, Any]]:
        """
        Fetch repositories with optional filtering

        Args:
            filter_type: "all", "owner", "public", "private", "member"

        Returns:
            List of repository details
        """
        repos = []
        page = 1

        while True:
            url = f"{self.base_url}/user/repos?type={filter_type}&per_page=100&page={page}&sort=updated"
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

    def enable_branch_protection(
        self,
        owner: str,
        repo: str,
        branch: str = "main",
        level: BranchProtectionLevel = BranchProtectionLevel.STANDARD,
        dismiss_stale_reviews: bool = True,
        require_code_owner_review: bool = True
    ) -> bool:
        """
        Enable branch protection with specified rules

        Args:
            owner: Repository owner
            repo: Repository name
            branch: Branch to protect
            level: Protection level
            dismiss_stale_reviews: Auto-dismiss stale PR reviews
            require_code_owner_review: Require code owner approval

        Returns:
            True if successful
        """
        url = f"{self.base_url}/repos/{owner}/{repo}/branches/{branch}/protection"

        # Configure protection based on level
        if level == BranchProtectionLevel.BASIC:
            required_reviews = None
            required_checks = None
        elif level == BranchProtectionLevel.STANDARD:
            required_reviews = {
                "required_approving_review_count": 1,
                "dismiss_stale_reviews": dismiss_stale_reviews,
                "require_code_owner_reviews": require_code_owner_review
            }
            required_checks = {
                "strict": True,
                "contexts": []
            }
        else:  # STRICT
            required_reviews = {
                "required_approving_review_count": 2,
                "dismiss_stale_reviews": dismiss_stale_reviews,
                "require_code_owner_reviews": require_code_owner_review
            }
            required_checks = {
                "strict": True,
                "contexts": []
            }

        data = {
            "enforce_admins": True,
            "allow_force_pushes": False,
            "allow_deletions": False,
            "require_linear_history": True,
            "required_pull_request_reviews": required_reviews,
            "required_status_checks": required_checks,
            "restrictions": None
        }

        response = requests.put(url, headers=self.headers, json=data)

        if response.status_code == 200:
            self.changes_log.append(f"✓ Branch protection enabled for {owner}/{repo} ({branch})")
            return True
        else:
            self.changes_log.append(f"✗ Failed to enable branch protection for {owner}/{repo}: {response.text}")
            return False

    def add_repository_topics(self, owner: str, repo: str, topics: List[str]) -> bool:
        """
        Add topics/tags to repository

        Args:
            owner: Repository owner
            repo: Repository name
            topics: List of topics to add

        Returns:
            True if successful
        """
        url = f"{self.base_url}/repos/{owner}/{repo}/topics"

        headers = self.headers.copy()
        headers["Accept"] = "application/vnd.github.mercy-preview+json"

        data = {"names": topics}
        response = requests.put(url, headers=headers, json=data)

        if response.status_code == 200:
            self.changes_log.append(f"✓ Added topics to {owner}/{repo}: {', '.join(topics)}")
            return True
        else:
            self.changes_log.append(f"✗ Failed to add topics to {owner}/{repo}: {response.text}")
            return False

    def update_repository_description(self, owner: str, repo: str, description: str) -> bool:
        """
        Update repository description

        Args:
            owner: Repository owner
            repo: Repository name
            description: New description

        Returns:
            True if successful
        """
        url = f"{self.base_url}/repos/{owner}/{repo}"

        data = {"description": description}
        response = requests.patch(url, headers=self.headers, json=data)

        if response.status_code == 200:
            self.changes_log.append(f"✓ Updated description for {owner}/{repo}")
            return True
        else:
            self.changes_log.append(f"✗ Failed to update description for {owner}/{repo}: {response.text}")
            return False

    def enable_vulnerability_alerts(self, owner: str, repo: str) -> bool:
        """Enable vulnerability alerts"""
        url = f"{self.base_url}/repos/{owner}/{repo}/vulnerability-alerts"

        headers = self.headers.copy()
        headers["Accept"] = "application/vnd.github.dorimeh-preview+json"

        response = requests.put(url, headers=headers)

        if response.status_code == 204:
            self.changes_log.append(f"✓ Vulnerability alerts enabled for {owner}/{repo}")
            return True
        else:
            self.changes_log.append(f"✗ Failed to enable vulnerability alerts for {owner}/{repo}")
            return False

    def enable_secret_scanning(self, owner: str, repo: str) -> bool:
        """Enable secret scanning for private repos"""
        url = f"{self.base_url}/repos/{owner}/{repo}/secret-scanning"

        headers = self.headers.copy()
        headers["Accept"] = "application/vnd.github.push-alert-preview+json"

        data = {"state": "enabled"}
        response = requests.patch(url, headers=headers, json=data)

        if response.status_code in [200, 204]:
            self.changes_log.append(f"✓ Secret scanning enabled for {owner}/{repo}")
            return True
        else:
            self.changes_log.append(f"✗ Failed to enable secret scanning for {owner}/{repo}")
            return False

    def apply_standard_settings(self, owner: str, repo: str, config: Optional[Dict[str, Any]] = None):
        """
        Apply standard security and best practice settings to a repository

        Args:
            owner: Repository owner
            repo: Repository name
            config: Optional configuration overrides
        """
        config = config or {}
        print(f"\nApplying standard settings to {owner}/{repo}...")

        # Enable branch protection
        branch = config.get("branch", "main")
        protection_level = BranchProtectionLevel[config.get("protection_level", "STANDARD")]
        self.enable_branch_protection(owner, repo, branch, protection_level)

        # Add default topics
        default_topics = ["documentation-needed", "reviewed"]
        topics = config.get("topics", default_topics)
        if topics:
            self.add_repository_topics(owner, repo, topics)

        # Enable security features
        if config.get("enable_vulnerability_alerts", True):
            self.enable_vulnerability_alerts(owner, repo)

        if config.get("enable_secret_scanning", True):
            self.enable_secret_scanning(owner, repo)

    def generate_automation_report(self, output_file: str = "automation_changes.json"):
        """Generate report of all changes made"""
        report = {
            "changes": self.changes_log,
            "total_changes": len(self.changes_log),
            "successful": sum(1 for c in self.changes_log if c.startswith("✓")),
            "failed": sum(1 for c in self.changes_log if c.startswith("✗"))
        }

        with open(output_file, "w") as f:
            json.dump(report, f, indent=2)

        print(f"\nAutomation report saved to {output_file}")
        print("\n" + "="*60)
        print("AUTOMATION CHANGES")
        print("="*60)
        for change in self.changes_log:
            print(change)
        print("\n" + "="*60)
        print(f"Total: {report['total_changes']} | Success: {report['successful']} | Failed: {report['failed']}")
        print("="*60)


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description="Automate GitHub repository settings")
    parser.add_argument("--repo", help="Specific repository to update (owner/repo format)")
    parser.add_argument("--protection-level", choices=["BASIC", "STANDARD", "STRICT"], default="STANDARD")
    parser.add_argument("--all", action="store_true", help="Apply to all repositories")
    parser.add_argument("--branch", default="main", help="Branch to protect")

    args = parser.parse_args()

    token = os.getenv("GITHUB_TOKEN")
    if not token:
        print("Error: GITHUB_TOKEN environment variable not set")
        return

    automation = GitHubAutomation(token)

    if args.repo:
        owner, repo = args.repo.split("/")
        automation.apply_standard_settings(
            owner,
            repo,
            {
                "branch": args.branch,
                "protection_level": args.protection_level
            }
        )
    elif args.all:
        repos = automation.get_user_repos()
        for repo in repos:
            if not repo["archived"]:
                automation.apply_standard_settings(
                    repo["owner"]["login"],
                    repo["name"],
                    {"protection_level": args.protection_level}
                )

    automation.generate_automation_report()


if __name__ == "__main__":
    main()
