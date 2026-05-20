#!/usr/bin/env python3
"""
Automated Single Repo Test - No Interactive Input
Applies automation to a specific test repository
"""

import os
import sys
import getpass
import requests
import json

class GitHubAutomationOneShot:
    """Apply automation to one specific repo"""

    def __init__(self, token: str):
        self.token = token
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }
        self.base_url = "https://api.github.com"
        self.results = []

    def get_user_repos(self):
        """Get first few repos"""
        repos = []
        url = f"{self.base_url}/user/repos?per_page=10&sort=updated"
        response = requests.get(url, headers=self.headers)

        if response.status_code == 200:
            return response.json()
        return []

    def enable_branch_protection(self, owner: str, repo: str) -> bool:
        """Enable branch protection"""
        branch = "main"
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
            self.results.append(f"SUCCESS: Branch protection enabled on {branch}")
            return True
        else:
            self.results.append(f"FAILED: Branch protection - {response.status_code}")
            return False

    def add_topics(self, owner: str, repo: str) -> bool:
        """Add topics"""
        url = f"{self.base_url}/repos/{owner}/{repo}/topics"

        headers = self.headers.copy()
        headers["Accept"] = "application/vnd.github.mercy-preview+json"

        data = {"names": ["reviewed", "production-ready", "tested"]}
        response = requests.put(url, headers=headers, json=data)

        if response.status_code == 200:
            self.results.append(f"SUCCESS: Topics added")
            return True
        else:
            self.results.append(f"FAILED: Topics - {response.status_code}")
            return False

    def enable_vulnerability_alerts(self, owner: str, repo: str) -> bool:
        """Enable vulnerability alerts"""
        url = f"{self.base_url}/repos/{owner}/{repo}/vulnerability-alerts"

        headers = self.headers.copy()
        headers["Accept"] = "application/vnd.github.dorimeh-preview+json"

        response = requests.put(url, headers=headers)
        if response.status_code == 204:
            self.results.append(f"SUCCESS: Vulnerability alerts enabled")
            return True
        else:
            self.results.append(f"INFO: Vulnerability alerts - {response.status_code} (may not be available)")
            return False

    def run_test(self, owner: str, repo: str):
        """Run test on specified repo"""
        print("\n" + "="*70)
        print(f"AUTOMATED TEST: Applying automation to {owner}/{repo}")
        print("="*70)

        print(f"\nApplying changes to: {owner}/{repo}")
        self.enable_branch_protection(owner, repo)
        self.add_topics(owner, repo)
        self.enable_vulnerability_alerts(owner, repo)

        print("\n" + "="*70)
        print("TEST RESULTS:")
        print("="*70)

        for result in self.results:
            print(f"  {result}")

        success = sum(1 for r in self.results if r.startswith("SUCCESS"))
        print(f"\nCompleted: {success}/{len(self.results)} operations successful")

        print("\n" + "="*70)
        print("VERIFICATION:")
        print("="*70)
        print(f"\n1. Visit: https://github.com/{owner}/{repo}/settings/branches")
        print(f"2. Check for:")
        print(f"  - Branch protection rule on 'main'")
        print(f"  - Require PR reviews: 1 approval")
        print(f"  - Linear history requirement")
        print(f"\n3. Visit: https://github.com/{owner}/{repo}")
        print(f"4. Look for topics: 'reviewed', 'production-ready', 'tested'")
        print(f"\n5. To see if audit detects changes, run:")
        print(f"  c:/python314/python.exe scripts/github_audit.py")
        print(f"\nRepository link: https://github.com/{owner}/{repo}")
        print("="*70 + "\n")

def main():
    print("\n" + "="*70)
    print("  Automated GitHub Automation Test")
    print("="*70)
    print("\nThis will apply automation to ONE repository automatically")
    print("(No interactive input needed)\n")

    # Get token
    print("Enter your GitHub Personal Access Token:")
    credential = getpass.getpass("Token (hidden): ")

    if not credential:
        print("No token provided.")
        return

    # Get repos and pick most recent one
    print("\nFetching repositories...")
    tester = GitHubAutomationOneShot(token)
    repos = tester.get_user_repos()

    if not repos:
        print("No repositories found!")
        return

    # Use most recently updated repo that isn't archived
    repo = None
    for r in repos:
        if not r.get("archived"):
            repo = r
            break

    if not repo:
        print("No suitable repositories found")
        return

    owner = repo["owner"]["login"]
    repo_name = repo["name"]

    print(f"\nSelected repo: {owner}/{repo_name}")
    print(f"Language: {repo.get('language', 'N/A')}")
    print(f"Updated: {repo.get('updated_at')}")

    # Run test
    tester.run_test(owner, repo_name)

    # Save results
    with open('test_automation_results.json', 'w') as f:
        json.dump({
            'repo': f'{owner}/{repo_name}',
            'results': tester.results
        }, f, indent=2)

    print("Results saved to test_automation_results.json")

if __name__ == "__main__":
    main()
