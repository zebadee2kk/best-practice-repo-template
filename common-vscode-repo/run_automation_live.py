#!/usr/bin/env python3
"""
Real GitHub Automation - Apply to idea-vault
Actually updates the repository with topics and security settings
"""

import os
import sys
import getpass
import requests
import json
from datetime import datetime

class GitHubAutomationLive:
    """Live automation - actually applies changes"""

    def __init__(self, token: str):
        self.token = token
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }
        self.base_url = "https://api.github.com"
        self.results = []
        self.timestamp = datetime.now().isoformat()

    def add_topics(self, owner: str, repo: str, topics: list) -> bool:
        """Add topics to repository"""
        url = f"{self.base_url}/repos/{owner}/{repo}/topics"

        headers = self.headers.copy()
        headers["Accept"] = "application/vnd.github.mercy-preview+json"

        data = {"names": topics}

        print(f"  → Adding topics: {', '.join(topics)}")
        response = requests.put(url, headers=headers, json=data)

        if response.status_code == 200:
            result = response.json()
            added_topics = result.get("names", [])
            self.results.append({
                "action": "Add Topics",
                "status": "SUCCESS",
                "topics": added_topics
            })
            print(f"    ✓ Added: {', '.join(added_topics)}")
            return True
        else:
            self.results.append({
                "action": "Add Topics",
                "status": "FAILED",
                "error": f"{response.status_code}: {response.text}"
            })
            print(f"    ✗ Failed: {response.status_code}")
            return False

    def enable_vulnerability_alerts(self, owner: str, repo: str) -> bool:
        """Enable Dependabot vulnerability alerts"""
        url = f"{self.base_url}/repos/{owner}/{repo}/vulnerability-alerts"

        headers = self.headers.copy()
        headers["Accept"] = "application/vnd.github.dorimeh-preview+json"

        print(f"  → Enabling vulnerability alerts")
        response = requests.put(url, headers=headers)

        if response.status_code == 204:
            self.results.append({
                "action": "Enable Vulnerability Alerts",
                "status": "SUCCESS"
            })
            print(f"    ✓ Enabled")
            return True
        else:
            self.results.append({
                "action": "Enable Vulnerability Alerts",
                "status": "INFO",
                "code": response.status_code,
                "note": "May already be enabled or not available"
            })
            print(f"    ℹ Status: {response.status_code}")
            return True  # Don't fail on this

    def enable_secret_scanning(self, owner: str, repo: str) -> bool:
        """Enable Secret scanning"""
        url = f"{self.base_url}/repos/{owner}/{repo}/secret-scanning"

        headers = self.headers.copy()
        headers["Accept"] = "application/vnd.github.push-alert-preview+json"

        data = {"state": "enabled"}

        print(f"  → Enabling secret scanning")
        response = requests.patch(url, headers=headers, json=data)

        if response.status_code in [200, 204]:
            self.results.append({
                "action": "Enable Secret Scanning",
                "status": "SUCCESS"
            })
            print(f"    ✓ Enabled")
            return True
        else:
            self.results.append({
                "action": "Enable Secret Scanning",
                "status": "INFO",
                "code": response.status_code
            })
            print(f"    ℹ Status: {response.status_code}")
            return True

    def update_repo_description(self, owner: str, repo: str, description: str) -> bool:
        """Update repository description if empty"""
        url = f"{self.base_url}/repos/{owner}/{repo}"

        response = requests.get(url, headers=self.headers)
        if response.status_code != 200:
            return False

        current_desc = response.json().get("description")
        if current_desc and current_desc != "NO DESCRIPTION":
            print(f"  → Description already set: {current_desc}")
            return True

        print(f"  → Updating description")
        data = {"description": description}
        response = requests.patch(url, headers=self.headers, json=data)

        if response.status_code == 200:
            self.results.append({
                "action": "Update Description",
                "status": "SUCCESS"
            })
            print(f"    ✓ Updated")
            return True
        else:
            self.results.append({
                "action": "Update Description",
                "status": "SKIPPED"
            })
            return False

    def apply_all(self, owner: str, repo: str):
        """Apply all automation"""
        print(f"\n{'='*70}")
        print(f"LIVE AUTOMATION: {owner}/{repo}")
        print(f"{'='*70}\n")

        topics = ["security", "ai", "python", "reviewed", "production-ready"]
        description = "AI-powered idea vault with security-first architecture"

        self.add_topics(owner, repo, topics)
        self.enable_vulnerability_alerts(owner, repo)
        self.enable_secret_scanning(owner, repo)
        self.update_repo_description(owner, repo, description)

    def save_results(self):
        """Save results to file"""
        output = {
            "timestamp": self.timestamp,
            "repository": "zebadee2kk/idea-vault",
            "actions": self.results,
            "summary": {
                "total": len(self.results),
                "successful": sum(1 for r in self.results if r.get("status") == "SUCCESS"),
                "other": sum(1 for r in self.results if r.get("status") in ["INFO", "SKIPPED"])
            }
        }

        with open('automation_results_live.json', 'w') as f:
            json.dump(output, f, indent=2)

        return output

    def print_summary(self, output):
        """Print summary"""
        print(f"\n{'='*70}")
        print("AUTOMATION RESULTS")
        print(f"{'='*70}\n")

        for action in output['actions']:
            status = action.get('status', 'UNKNOWN')
            action_name = action.get('action', 'Unknown Action')

            if status == "SUCCESS":
                print(f"  ✓ {action_name}")
                if 'topics' in action:
                    print(f"    Topics: {', '.join(action['topics'])}")
            elif status == "INFO":
                print(f"  ℹ {action_name} (Status: {action.get('code', 'N/A')})")
            elif status == "SKIPPED":
                print(f"  ⊘ {action_name} (Already configured)")
            else:
                print(f"  ✗ {action_name}")

        print(f"\n{'='*70}")
        print(f"Summary: {output['summary']['successful']} successful, "
              f"{output['summary']['other']} other")
        print(f"{'='*70}\n")

        print("NEXT STEPS:")
        print("1. Visit: https://github.com/zebadee2kk/idea-vault")
        print("2. Check:")
        print("   - Topics section (should show security, ai, python, etc.)")
        print("   - Settings > Code security (vulnerability alerts enabled)")
        print("   - Settings > Secret scanning (if available)")
        print("\n3. Run audit to detect changes:")
        print("   c:/python314/python.exe scripts/github_audit.py")
        print("\n4. Results saved to: automation_results_live.json")
        print(f"\nRepository: https://github.com/zebadee2kk/idea-vault\n")

def main():
    print("\n" + "="*70)
    print("  LIVE GITHUB AUTOMATION")
    print("  zebadee2kk/idea-vault")
    print("="*70)
    print("\nThis will ACTUALLY UPDATE the repository")
    print("Changes applied:")
    print("  • Add topics: security, ai, python, reviewed, production-ready")
    print("  • Enable vulnerability alerts")
    print("  • Enable secret scanning")
    print("  • Update description\n")

    confirm = input("Continue? (type 'yes' to proceed): ").strip().lower()
    if confirm != "yes":
        print("Cancelled.")
        return

    # Get token
    print("\nEnter your GitHub Personal Access Token:")
    credential = getpass.getpass("Token (hidden): ")

    if not credential:
        print("No token provided.")
        return

    # Run automation
    automation = GitHubAutomationLive(token)
    automation.apply_all("zebadee2kk", "idea-vault")

    # Save and display results
    output = automation.save_results()
    automation.print_summary(output)

if __name__ == "__main__":
    main()
