#!/usr/bin/env python3
"""
Verify what's actually on GitHub for idea-vault
Check if changes were applied or if they failed silently
"""

import getpass
import requests
import json

def verify_repo_state(token: str, owner: str, repo: str):
    """Check actual state on GitHub"""
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }

    print("\n" + "="*70)
    print("VERIFYING ACTUAL STATE ON GITHUB")
    print("="*70)

    # Get repo info
    url = f"https://api.github.com/repos/{owner}/{repo}"
    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        print(f"\nError: Could not fetch repo info ({response.status_code})")
        print(response.text)
        return

    repo_data = response.json()

    print(f"\nRepository: {owner}/{repo}")
    print(f"Current Description: {repo_data.get('description')}")
    print(f"Current Topics: {repo_data.get('topics', [])}")

    # Check vulnerability alerts
    headers_alerts = headers.copy()
    headers_alerts["Accept"] = "application/vnd.github.dorimeh-preview+json"

    url_alerts = f"https://api.github.com/repos/{owner}/{repo}/vulnerability-alerts"
    response_alerts = requests.get(url_alerts, headers=headers_alerts)

    print(f"\nVulnerability Alerts Status: {response_alerts.status_code}")
    if response_alerts.status_code == 200:
        print("  ✓ Enabled")
    elif response_alerts.status_code == 404:
        print("  ✗ Not enabled or repo not accessible")

    print("\n" + "="*70)
    print("EXPECTED vs ACTUAL")
    print("="*70)

    expected_topics = ["security", "ai", "python", "reviewed", "production-ready"]
    current_topics = repo_data.get('topics', [])

    print(f"\nTopics:")
    print(f"  Expected: {expected_topics}")
    print(f"  Actual:   {current_topics}")

    if set(current_topics) == set(expected_topics):
        print("  ✓ MATCH")
    else:
        print("  ✗ MISMATCH - Topics were NOT applied")

    expected_desc = "AI-powered idea vault with security-first architecture"
    current_desc = repo_data.get('description', '')

    print(f"\nDescription:")
    print(f"  Expected: {expected_desc}")
    print(f"  Actual:   {current_desc}")

    if current_desc == expected_desc:
        print("  ✓ MATCH")
    else:
        print("  ✗ MISMATCH - Description was NOT updated")

    print("\n" + "="*70)
    print("DIAGNOSIS")
    print("="*70)

    if not current_topics or current_desc != expected_desc:
        print("\n❌ Changes were NOT actually applied to GitHub")
        print("\nPossible reasons:")
        print("  1. Token doesn't have write permissions")
        print("  2. API endpoint returned 200 but didn't actually save")
        print("  3. Org-level restrictions preventing changes")
        print("  4. API scope issue - token needs 'repo' and 'admin:repo_hook'")
        print("\nSolution:")
        print("  - Check token has 'repo' scope")
        print("  - Check token has 'admin:repo_hook' scope")
        print("  - Try with a new token with full permissions")
    else:
        print("\n✓ Changes WERE applied successfully!")

def main():
    print("GitHub Repository State Verification")
    print("="*70)

    print("\nEnter your GitHub token:")
    credential = getpass.getpass("Token (hidden): ")

    if not credential:
        print("No token provided")
        return

    verify_repo_state(token, "zebadee2kk", "idea-vault")

    # Check token scopes
    print("\n" + "="*70)
    print("TOKEN INFORMATION")
    print("="*70)

    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }

    response = requests.get("https://api.github.com/user", headers=headers)
    if response.status_code == 200:
        user = response.json()
        print(f"\nAuthenticated as: {user.get('login')}")
        print(f"User Type: {user.get('type')}")
        print(f"Permissions: {user.get('permissions', 'Not specified')}")

    # Check rate limit
    response = requests.get("https://api.github.com/rate_limit", headers=headers)
    if response.status_code == 200:
        rate_data = response.json()
        remaining = rate_data['rate_limit']['remaining']
        limit = rate_data['rate_limit']['limit']
        print(f"\nAPI Rate Limit: {remaining}/{limit} remaining")

if __name__ == "__main__":
    main()
