#!/usr/bin/env python3
"""
GitHub Toolkit Initialization Helper
Sets up the toolkit and guides you through first use
"""

import os
import sys
import subprocess
from pathlib import Path

def print_header(text):
    """Print formatted header"""
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")

def print_step(step_num, text):
    """Print step"""
    print(f"  [{step_num}] {text}")

def check_dependencies():
    """Check if required dependencies are installed"""
    print_header("Checking Dependencies")

    try:
        import requests
        print("  ✓ requests installed")
    except ImportError:
        print("  ✗ requests not installed")
        return False

    try:
        import dotenv
        print("  ✓ python-dotenv installed")
    except ImportError:
        print("  ✗ python-dotenv not installed")
        return False

    return True

def setup_token():
    """Guide user to set up GitHub token"""
    print_header("GitHub Token Setup")

    print_step(1, "Go to: https://github.com/settings/tokens")
    print_step(2, "Click 'Generate new token (classic)'")
    print_step(3, "Select scopes:")
    print("        - repo (full control)")
    print("        - admin:repo_hook (write access)")
    print_step(4, "Generate and copy the token")
    print_step(5, "Set environment variable:")
    print("")
    print("     On macOS/Linux:")
    print("        export GITHUB_TOKEN='your_token_here'")
    print("")
    print("     On Windows (PowerShell):")
    print("        $env:GITHUB_TOKEN = 'your_token_here'")
    print("")

    token = os.getenv("GITHUB_TOKEN")
    if token:
        print("  ✓ GITHUB_TOKEN is set")
        return True
    else:
        print("  ⚠️  GITHUB_TOKEN not yet set")
        return False

def verify_token():
    """Verify GitHub token is valid"""
    print_header("Verifying Token")

    token = os.getenv("GITHUB_TOKEN")
    if not token:
        print("  ✗ GITHUB_TOKEN not set")
        return False

    import requests
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }

    try:
        response = requests.get("https://api.github.com/user", headers=headers)
        if response.status_code == 200:
            user = response.json()
            print(f"  ✓ Token verified for user: {user['login']}")
            return True
        else:
            print(f"  ✗ Token invalid: {response.status_code}")
            return False
    except Exception as e:
        print(f"  ✗ Error verifying token: {e}")
        return False

def show_next_steps():
    """Show next steps"""
    print_header("Next Steps")

    print_step(1, "Audit your repositories:")
    print("        python scripts/github_audit.py")
    print("")
    print_step(2, "Review the audit report:")
    print("        cat github_audit_report.json | python -m json.tool")
    print("")
    print_step(3, "Create new project from template:")
    print("        cp -r templates/best-practice-repo ~/my-new-project")
    print("")
    print_step(4, "Automate settings (optional):")
    print("        python automation/github_automation.py --help")
    print("")
    print_step(5, "Read full documentation:")
    print("        - QUICKSTART.md - Quick reference")
    print("        - COMPREHENSIVE_GUIDE.md - Detailed guide")
    print("        - README.md - Full documentation")
    print("")

def main():
    """Main initialization flow"""
    print_header("Welcome to GitHub Toolkit")
    print("  Complete solution for GitHub repository management")
    print("")

    # Check dependencies
    if not check_dependencies():
        print("\n⚠️  Missing dependencies. Install with:")
        print("    pip install -r requirements.txt")
        sys.exit(1)

    # Setup token
    setup_token()

    # Allow user to set token
    input("\n  Press ENTER after setting GITHUB_TOKEN...")

    # Verify token
    if not verify_token():
        print("\n⚠️  Could not verify token. Please check:")
        print("    - Token is correctly set")
        print("    - Token has correct scopes")
        print("    - Token hasn't expired")
        sys.exit(1)

    # Show next steps
    show_next_steps()

    print_header("You're ready to go! 🚀")
    print("  Run your first audit now:")
    print("    python scripts/github_audit.py")
    print("")

if __name__ == "__main__":
    main()
