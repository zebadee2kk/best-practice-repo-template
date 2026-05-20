#!/usr/bin/env python3
"""
Single Repository Test for GitHub Automation
Applies changes to ONE repo so you can verify before rolling out
"""

import os
import sys
import getpass
import requests
from typing import List, Dict, Any

class GitHubAutomationTest:
    """Test automation on a single repository"""

    def __init__(self, token: str):
        self.token = token
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }
        self.base_url = "https://api.github.com"
        self.changes = []

    def get_user_repos(self) -> List[Dict[str, Any]]:
        """Fetch user repositories"""
        repos = []
        page = 1

        while True:
            url = f"{self.base_url}/user/repos?per_page=100&page={page}&sort=updated"
            response = requests.get(url, headers=self.headers)

            if response.status_code != 200:
                print(f"Error fetching repos: {response.status_code}")
                return []

            data = response.json()
            if not data:
                break

            repos.extend(data)
            page += 1

        return repos

    def select_repo(self, repos: List[Dict]) -> Dict:
        """Let user select a repo to test"""
        print("\n" + "="*70)
        print("SELECT A REPOSITORY TO TEST")
        print("="*70)

        # Show non-archived repos only
        available = [r for r in repos if not r.get("archived")]

        for i, repo in enumerate(available[:15], 1):  # Show first 15
            owner = repo["owner"]["login"]
            name = repo["name"]
            lang = repo.get("language") or "N/A"
            visibility = repo["visibility"]
            print(f"  [{i:2d}] {owner}/{name:<30} ({lang:<10} {visibility})")

        if len(available) > 15:
            print(f"  ... and {len(available) - 15} more repos")

        print("\nEnter number to test (1 to exit):")
        try:
            choice = int(input("Choose repo number: "))
            if choice == 1 and len(available) > 0:
                return available[0]
            elif 1 <= choice <= len(available):
                return available[choice - 1]
            else:
                print("Invalid choice")
                sys.exit(0)
        except ValueError:
            print("Invalid input")
            sys.exit(0)

    def enable_branch_protection(self, owner: str, repo: str, branch: str = "main") -> bool:
        """Enable branch protection"""
        url = f"{self.base_url}/repos/{owner}/{repo}/branches/{branch}/protection"

        data = {
            "enforce_admins": True,
            "allow_force_pushes": False,
            "allow_deletions": False,
            "require_linear_history": True,
            "required_pull_request_reviews": {
                "required_approving_review_count": 1,
                "dismiss_stale_reviews": True,
                "require_code_owner_reviews": False
            },
            "required_status_checks": {
                "strict": True,
                "contexts": []
            },
            "restrictions": None
        }

        response = requests.put(url, headers=self.headers, json=data)

        if response.status_code == 200:
            self.changes.append(f"✓ Branch protection enabled on {branch}")
            return True
        else:
            self.changes.append(f"✗ Failed to enable branch protection: {response.status_code}")
            return False

    def add_topics(self, owner: str, repo: str) -> bool:
        """Add topics to repository"""
        url = f"{self.base_url}/repos/{owner}/{repo}/topics"

        headers = self.headers.copy()
        headers["Accept"] = "application/vnd.github.mercy-preview+json"

        topics = ["reviewed", "production-ready"]
        data = {"names": topics}

        response = requests.put(url, headers=headers, json=data)

        if response.status_code == 200:
            self.changes.append(f"✓ Topics added: {', '.join(topics)}")
            return True
        else:
            self.changes.append(f"✗ Failed to add topics: {response.status_code}")
            return False

    def enable_vulnerability_alerts(self, owner: str, repo: str) -> bool:
        """Enable vulnerability alerts"""
        url = f"{self.base_url}/repos/{owner}/{repo}/vulnerability-alerts"

        headers = self.headers.copy()
        headers["Accept"] = "application/vnd.github.dorimeh-preview+json"

        response = requests.put(url, headers=headers)

        if response.status_code == 204:
            self.changes.append(f"✓ Vulnerability alerts enabled")
            return True
        else:
            self.changes.append(f"✗ Failed to enable vulnerability alerts")
            return False

    def test_single_repo(self, owner: str, repo: str):
        """Apply changes to a single repository"""
        print("\n" + "="*70)
        print(f"TESTING AUTOMATION ON: {owner}/{repo}")
        print("="*70)

        print(f"\nApplying changes...")

        # Apply changes
        self.enable_branch_protection(owner, repo)
        self.add_topics(owner, repo)
        self.enable_vulnerability_alerts(owner, repo)

        # Show results
        print("\n" + "="*70)
        print("RESULTS:")
        print("="*70)

        for change in self.changes:
            print(f"  {change}")

        success_count = sum(1 for c in self.changes if c.startswith("✓"))
        print(f"\nCompleted: {success_count}/{len(self.changes)} changes applied")

        print("\n" + "="*70)
        print("NEXT STEPS:")
        print("="*70)
        print(f"\n1. Check {owner}/{repo} on GitHub:")
        print(f"   https://github.com/{owner}/{repo}/settings/branches")
        print("\n2. Verify changes:")
        print("   - Branch protection is enabled")
        print("   - Topics include 'reviewed' and 'production-ready'")
        print("   - Vulnerability alerts are on")
        print("\n3. If everything looks good:")
        print("   - Run full audit: c:/python314/python.exe scripts/github_audit.py")
        print("   - Apply to all repos: c:/python314/python.exe automation/github_automation.py --all")
        print("\n4. If something's wrong:")
        print("   - Branch protection can be disabled in repo settings")
        print("   - Review the changes before running on all repos")
        print(f"\n{'='*70}\n")

def main():
    print("\n" + "="*70)
    print("  Single Repository Automation Test")
    print("="*70)
    print("\nThis will apply automation to ONE repository so you can test")
    print("before rolling out to all 26 repos\n")

    # Get token
    print("Enter your GitHub Personal Access Token:")
    print("(Your input will be hidden)\n")

    credential = getpass.getpass("GitHub credential: ")

    if not credential:
        print("No token provided. Exiting.")
        sys.exit(1)

    # Get repos
    print("\nFetching repositories...")
    tester = GitHubAutomationTest(token)
    repos = tester.get_user_repos()

    if not repos:
        print("No repositories found!")
        sys.exit(1)

    # Select repo
    selected = tester.select_repo(repos)
    owner = selected["owner"]["login"]
    repo = selected["name"]

    print(f"\nSelected: {owner}/{repo}")
    print(f"Language: {selected.get('language', 'N/A')}")
    print(f"Visibility: {selected['visibility']}")
    print(f"URL: {selected['html_url']}")

    # Confirm
    confirm = input("\nApply automation to this repo? (yes/no): ").strip().lower()

    if confirm != "yes":
        print("Cancelled. No changes made.")
        sys.exit(0)

    # Apply
    tester.test_single_repo(owner, repo)

    # Clear token
    del token

if __name__ == "__main__":
    main()
