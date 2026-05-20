#!/usr/bin/env python3
"""
Check GitHub API Rate Limits
Diagnose if rate limiting is blocking your changes
"""

import getpass
import requests
import json
from datetime import datetime

def check_rate_limits(token: str):
    """Check API rate limits"""
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }

    print("\n" + "="*70)
    print("GITHUB API RATE LIMIT CHECK")
    print("="*70)

    # Core rate limit
    url = "https://api.github.com/rate_limit"
    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        print(f"\nError: Could not fetch rate limit ({response.status_code})")
        return False

    data = response.json()

    if 'rate_limit' not in data:
        print("\nWarning: Could not retrieve rate limit data")
        print(f"API Response keys: {list(data.keys())}")
        return False

    rate_limit = data['rate_limit']
    resources = data.get('resources', {})

    print(f"\nCore API Rate Limit:")
    print(f"  Limit:     {rate_limit['limit']}")
    print(f"  Remaining: {rate_limit['remaining']}")
    print(f"  Reset at:  {datetime.fromtimestamp(rate_limit['reset'])}")

    used = rate_limit['limit'] - rate_limit['remaining']
    print(f"  Used:      {used}/{rate_limit['limit']}")

    if rate_limit['remaining'] == 0:
        print("\n🚨 RATE LIMITED!")
        print(f"\nYour rate limit has been exceeded.")
        print(f"You can make requests again at: {datetime.fromtimestamp(rate_limit['reset'])}")
        return False

    percent_used = (used / rate_limit['limit']) * 100
    print(f"  Usage:     {percent_used:.1f}%")

    if rate_limit['remaining'] < 10:
        print(f"\n⚠️  WARNING: Only {rate_limit['remaining']} requests remaining!")
    else:
        print(f"\n✓ Good: {rate_limit['remaining']} requests available")

    # Check other resources
    print(f"\nOther API Endpoints:")
    for resource_name in ['search', 'graphql', 'source_import']:
        if resource_name in resources:
            res = resources[resource_name]
            print(f"\n  {resource_name.upper()}:")
            print(f"    Limit:     {res['limit']}")
            print(f"    Remaining: {res['remaining']}")
            if res['remaining'] == 0:
                print(f"    🚨 RATE LIMITED!")

    return rate_limit['remaining'] > 0

def check_repo_api(token: str):
    """Check what recent API calls we made"""
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }

    print(f"\n" + "="*70)
    print("CHECKING RECENT API ACTIVITY")
    print("="*70)

    # Try a simple API call
    print(f"\nTesting with a simple API call...")
    response = requests.get("https://api.github.com/user", headers=headers)

    print(f"Status: {response.status_code}")

    if response.status_code == 200:
        user_data = response.json()
        print(f"User: {user_data.get('login')}")
        print(f"✓ API is responding correctly")
    else:
        print(f"⚠️ API returned: {response.status_code}")
        print(f"Response: {response.text[:200]}")

    # Check response headers for rate limit info
    print(f"\nAPI Response Headers (Rate Limit Info):")
    if 'X-RateLimit-Remaining' in response.headers:
        print(f"  Remaining: {response.headers.get('X-RateLimit-Remaining')}")
    if 'X-RateLimit-Limit' in response.headers:
        print(f"  Limit: {response.headers.get('X-RateLimit-Limit')}")
    if 'X-RateLimit-Reset' in response.headers:
        reset_time = datetime.fromtimestamp(int(response.headers.get('X-RateLimit-Reset')))
        print(f"  Reset: {reset_time}")

def check_automation_log():
    """Check automation results"""
    print(f"\n" + "="*70)
    print("CHECKING AUTOMATION RESULTS")
    print("="*70)

    try:
        with open('automation_results_live.json', 'r') as f:
            results = json.load(f)

        print(f"\nAutomation Results:")
        print(f"  Timestamp: {results.get('timestamp')}")
        print(f"  Repository: {results.get('repository')}")
        print(f"  Actions: {results.get('summary', {}).get('total')}")
        print(f"  Successful: {results.get('summary', {}).get('successful')}")

        print(f"\nDetails:")
        for action in results.get('actions', []):
            status = action.get('status', 'UNKNOWN')
            name = action.get('action', 'Unknown')
            print(f"  - {name}: {status}")
            if 'error' in action:
                print(f"    Error: {action['error']}")

    except FileNotFoundError:
        print("No automation results file found")

def main():
    print("GitHub API Rate Limit & Status Checker")
    print("="*70)

    print("\nEnter your GitHub token:")
    credential = getpass.getpass("Token (hidden): ")

    if not credential:
        print("No token provided")
        return

    # Check rate limits
    ok = check_rate_limits(token)

    # Check recent activity
    check_repo_api(token)

    # Check automation results
    check_automation_log()

    print(f"\n" + "="*70)
    print("DIAGNOSIS")
    print("="*70)

    if not ok:
        print("\n❌ You ARE rate limited!")
        print("\nWhat to do:")
        print("1. Wait until reset time before making more API calls")
        print("2. Your automation changes MAY still have been applied")
        print("3. Check GitHub directly via web to see if changes persisted")
        print("4. After reset, try audit/automation again")
    else:
        print("\n✓ You are NOT rate limited")
        print("\nYour toolkit should work fine.")
        print("If changes still aren't visible:")
        print("1. Check browser cache (hard refresh)")
        print("2. Try incognito/private mode")
        print("3. Wait 5-10 minutes for GitHub UI to update")

if __name__ == "__main__":
    main()
