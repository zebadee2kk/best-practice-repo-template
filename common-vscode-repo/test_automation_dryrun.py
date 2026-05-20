#!/usr/bin/env python3
"""
Safe Dry-Run Test for GitHub Automation
Shows what WOULD be changed WITHOUT making changes
"""

import os
import sys
import getpass
import json
from typing import Dict, Any

class GitHubAutomationDryRun:
    """Dry-run version - previews changes without applying them"""

    def __init__(self, token: str):
        self.token = token
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }
        self.base_url = "https://api.github.com"
        self.preview = []

    def get_user_repos(self):
        """Fetch repositories"""
        import requests
        repos = []
        page = 1

        while True:
            url = f"{self.base_url}/user/repos?per_page=100&page={page}&sort=updated"
            response = requests.get(url, headers=self.headers)

            if response.status_code != 200:
                print(f"Error: Could not fetch repos - {response.status_code}")
                break

            data = response.json()
            if not data:
                break

            repos.extend(data)
            page += 1

        return repos

    def preview_branch_protection(self, owner: str, repo: str):
        """Preview branch protection changes"""
        self.preview.append(f"[PREVIEW] Would enable branch protection on {owner}/{repo}")
        self.preview.append(f"  - Require 1 PR review")
        self.preview.append(f"  - Enforce status checks")
        self.preview.append(f"  - Linear history required")
        self.preview.append(f"  - Dismiss stale reviews")
        self.preview.append("")

    def preview_topics(self, owner: str, repo: str):
        """Preview topic additions"""
        self.preview.append(f"[PREVIEW] Would add topics to {owner}/{repo}")
        self.preview.append(f"  - Add tags: 'reviewed', 'production-ready'")
        self.preview.append("")

    def preview_automation(self, repos: list):
        """Generate preview for all repos"""
        print("\n" + "="*70)
        print("DRY-RUN PREVIEW: What WOULD be applied (no changes made)")
        print("="*70)
        print(f"\nFound {len(repos)} repositories\n")

        count = 0
        for repo in repos[:3]:  # Preview first 3 only
            if repo.get("archived"):
                continue

            count += 1
            owner = repo["owner"]["login"]
            name = repo["name"]

            print(f"\n[REPO {count}] {owner}/{name}")
            print(f"  URL: {repo['html_url']}")
            print(f"  Language: {repo.get('language', 'Not specified')}")
            print(f"  Visibility: {repo['visibility']}")
            print("  CHANGES THAT WOULD BE APPLIED:")

            self.preview_branch_protection(owner, name)
            self.preview_topics(owner, name)

        print(f"\n{'='*70}")
        print(f"SUMMARY:")
        print(f"{'='*70}")
        print(f"\nIf you confirmed, changes would apply to ALL {len(repos)} repos:")
        print("  1. Enable branch protection (1 review required)")
        print("  2. Enforce status checks")
        print("  3. Add 'reviewed' and 'production-ready' topics")
        print("  4. Require linear history (no merge commits allowed)")
        print("\nNO CHANGES WERE MADE - This is a preview only")
        print(f"\nWould you like to:")
        print("  [Y]es - Apply these changes to ALL repos")
        print("  [S]ingle - Apply to ONE repo only")
        print("  [N]o - Cancel and exit")

    def run_preview(self):
        """Run the dry-run preview"""
        try:
            print("\nFetching repositories...")
            repos = self.get_user_repos()

            if not repos:
                print("No repositories found!")
                return False

            self.preview_automation(repos)
            return True

        except Exception as e:
            print(f"Error: {e}")
            return False

def main():
    print("\n" + "="*70)
    print("  GitHub Automation - SAFE DRY-RUN TEST")
    print("="*70)
    print("\nThis will PREVIEW changes WITHOUT making any modifications")
    print("Your repositories will NOT be changed\n")

    # Get token
    print("Enter your GitHub Personal Access Token:")
    print("(Your input will be hidden)\n")

    credential = getpass.getpass("GitHub credential: ")

    if not credential:
        print("No token provided. Exiting.")
        sys.exit(1)

    # Run preview
    print("\n" + "="*70)
    dryer = GitHubAutomationDryRun(token)
    success = dryer.run_preview()

    # Clear token
    del token

    if success:
        print("\n" + "="*70)
        response = input("\nProceed? [Y/S/N]: ").strip().upper()

        if response == "Y":
            print("\nTo apply changes to ALL repos, run:")
            print("  c:/python314/python.exe automation/github_automation.py --all")

        elif response == "S":
            owner_repo = input("\nEnter repo as 'owner/repo': ").strip()
            print(f"\nTo apply changes to {owner_repo}, run:")
            print(f"  c:/python314/python.exe automation/github_automation.py --repo {owner_repo}")

        else:
            print("\nCancelled. No changes made.")

    print("\n")

if __name__ == "__main__":
    main()
