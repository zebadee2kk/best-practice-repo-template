#!/usr/bin/env python3
"""
Deep Diagnostic: Why aren't changes persisting?
"""

import getpass
import requests
import json

def full_diagnostic(token: str):
    """Full diagnostic check"""
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }

    print("\n" + "="*70)
    print("DEEP DIAGNOSTIC: Why Aren't Changes Persisting?")
    print("="*70)

    owner = "zebadee2kk"
    repo = "idea-vault"

    print(f"\n1. VERIFYING REPOSITORY")
    print("="*70)

    url = f"https://api.github.com/repos/{owner}/{repo}"
    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        print(f"ERROR: Could not access repo: {response.status_code}")
        print(response.text)
        return False

    repo_data = response.json()

    print(f"\nRepository: {repo_data.get('full_name')}")
    print(f"ID: {repo_data.get('id')}")
    print(f"Owner: {repo_data.get('owner', {}).get('login')}")
    print(f"Archived: {repo_data.get('archived')}")
    print(f"Permissions:")
    print(f"  Admin: {repo_data.get('permissions', {}).get('admin')}")
    print(f"  Push: {repo_data.get('permissions', {}).get('push')}")
    print(f"  Pull: {repo_data.get('permissions', {}).get('pull')}")

    if repo_data.get('archived'):
        print("\n⚠️  REPO IS ARCHIVED - Cannot make changes!")
        return False

    if not repo_data.get('permissions', {}).get('admin'):
        print("\n⚠️  No admin permissions - May not be able to change settings!")

    print(f"\n2. CURRENT STATE ON GITHUB API")
    print("="*70)

    print(f"\nDescription: '{repo_data.get('description')}'")
    print(f"Topics: {repo_data.get('topics', [])}")
    print(f"Last Updated: {repo_data.get('updated_at')}")
    print(f"Pushed At: {repo_data.get('pushed_at')}")

    print(f"\n3. CHECKING WHAT WE EXPECTED TO SET")
    print("="*70)

    expected = {
        "description": "AI-powered idea vault with security-first architecture",
        "topics": ["ai", "production-ready", "python", "reviewed", "security"]
    }

    actual = {
        "description": repo_data.get('description'),
        "topics": repo_data.get('topics', [])
    }

    print(f"\nExpected description: {expected['description']}")
    print(f"Actual description:   {actual['description']}")
    print(f"Match: {expected['description'] == actual['description']}")

    print(f"\nExpected topics: {sorted(expected['topics'])}")
    print(f"Actual topics:   {sorted(actual['topics'])}")
    print(f"Match: {set(expected['topics']) == set(actual['topics'])}")

    print(f"\n4. CHECKING PERMISSIONS & SETTINGS")
    print("="*70)

    # Check branch protection
    branch = repo_data.get('default_branch', 'main')
    url_branch = f"https://api.github.com/repos/{owner}/{repo}/branches/{branch}/protection"
    resp_branch = requests.get(url_branch, headers=headers)

    print(f"\nDefault branch: {branch}")
    print(f"Branch protection status: {resp_branch.status_code}")
    if resp_branch.status_code == 200:
        print("  ✓ Branch protection is enabled")
    else:
        print("  ✗ No branch protection")

    # Check if it's a fork
    print(f"\nIs fork: {repo_data.get('fork')}")
    print(f"Parent repo: {repo_data.get('parent', {}).get('full_name') if repo_data.get('parent') else 'None'}")

    print(f"\n5. TRYING A TEST UPDATE")
    print("="*70)

    # Try to add a test topic
    print(f"\nAttempting to add a test topic: 'toolkit-test'")

    headers_topics = headers.copy()
    headers_topics["Accept"] = "application/vnd.github.mercy-preview+json"

    test_topics = (repo_data.get('topics', []) or []) + ['toolkit-test']
    test_data = {"names": test_topics}

    url_topics = f"https://api.github.com/repos/{owner}/{repo}/topics"
    resp_test = requests.put(url_topics, headers=headers_topics, json=test_data)

    print(f"Response status: {resp_test.status_code}")

    if resp_test.status_code == 200:
        print("✓ Test update SUCCEEDED")
        print(f"Response: {resp_test.json()}")

        # Verify it was actually added
        print(f"\nVerifying test update...")
        resp_verify = requests.get(url, headers=headers)
        if resp_verify.status_code == 200:
            new_topics = resp_verify.json().get('topics', [])
            print(f"Topics now: {new_topics}")
            if 'toolkit-test' in new_topics:
                print("✓ TEST TOPIC WAS ADDED SUCCESSFULLY")
            else:
                print("✗ Test topic added in response but NOT persisted on GitHub")
    else:
        print(f"✗ Test update FAILED: {resp_test.status_code}")
        print(f"Response: {resp_test.text}")

    print(f"\n6. HYPOTHESIS")
    print("="*70)

    print(f"""
If test update shows as successful (200) but changes don't persist:
  → GitHub API is accepting requests but not applying them
  → Possible causes:
     • Org-level restrictions
     • Webhook/automation reverting changes
     • Permissions issue despite "success" response
     • API caching issue

If test update fails (non-200 response):
  → Changes are being blocked at the API level
  → Check permissions and token scopes

If test update succeeds AND is visible:
  → The API and permissions work fine
  → Previous changes may have failed for another reason
  → Repository may need to be checked for automation rules
""")

def main():
    print("GitHub Deep Diagnostic Tool")
    print("="*70)

    print("\nEnter your GitHub token:")
    credential = getpass.getpass("Token (hidden): ")

    if not credential:
        print("No token provided")
        return

    full_diagnostic(token)

    print("\n" + "="*70)
    print("NEXT STEPS")
    print("="*70)
    print(f"""
1. If this shows the changes ARE on the API now:
   - Browser cache is still the issue
   - Try: Firefox > Ctrl+Shift+Delete > Cache (clear)
   - Or wait 30 minutes for GitHub UI to update

2. If this shows topics/description are DIFFERENT from expected:
   - Check if there's organization automation reverting changes
   - Check branch protection rules
   - Check if webhooks are configured

3. Run this script and share the output to diagnose further.
""")

if __name__ == "__main__":
    main()
