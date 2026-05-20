#!/usr/bin/env python3
"""
Secure test runner - Prompts for GitHub token in terminal without logging
"""

import os
import sys
import getpass
import subprocess

def main():
    print("\n" + "="*60)
    print("  GitHub Audit Tool - Secure Test Runner")
    print("="*60)
    print("\n✓ This will only run locally on your machine")
    print("✓ Your token will NOT be logged or saved")
    print("✓ Your token will NOT be sent to any external service\n")

    # Prompt for token securely
    print("Enter your GitHub Personal Access Token:")
    print("(Your input will be hidden)\n")

    credential = getpass.getpass("GitHub credential: ")

    if not credential:
        print("❌ No token provided. Exiting.")
        sys.exit(1)

    # Set environment variable
    os.environ["GITHUB_TOKEN"] = token

    print("\n" + "="*60)
    print("  Running Audit...")
    print("="*60 + "\n")

    # Run the audit script
    try:
        import scripts.github_audit
        audit = scripts.github_audit.GitHubAudit(token)
        audit.audit_all_repos()
        audit.generate_report()

        print("\n✓ Audit complete!")
        print("✓ Report saved to: github_audit_report.json\n")

    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        sys.exit(1)

    # Clear token from memory
    del os.environ["GITHUB_TOKEN"]
    print("✓ Token cleared from memory\n")

if __name__ == "__main__":
    main()
