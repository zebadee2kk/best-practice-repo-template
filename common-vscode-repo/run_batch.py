#!/usr/bin/env python3
"""
Batch operations runner for GitHub toolkit
Makes it easy to run multiple operations at once
"""

import argparse
import sys
import subprocess
from pathlib import Path

def run_command(cmd, description):
    """Run a shell command and report results"""
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"{'='*60}")

    result = subprocess.run(cmd, shell=True)

    if result.returncode != 0:
        print(f"⚠️  {description} completed with warnings/errors")
    else:
        print(f"✓ {description} completed successfully")

    return result.returncode

def main():
    parser = argparse.ArgumentParser(description="GitHub Toolkit Batch Operations")
    parser.add_argument("--audit", action="store_true", help="Run audit script")
    parser.add_argument("--automate", action="store_true", help="Run automation script")
    parser.add_argument("--all", action="store_true", help="Run all operations")
    parser.add_argument("--audit-only", action="store_true", help="Only audit, don't automate")

    args = parser.parse_args()

    results = []

    if args.all or args.audit or args.audit_only:
        ret = run_command(
            "python scripts/github_audit.py",
            "GitHub Repository Audit"
        )
        results.append(("Audit", ret))

    if args.all or (args.automate and not args.audit_only):
        ret = run_command(
            "python automation/github_automation.py --help",
            "Automation Script Help"
        )
        results.append(("Automation", ret))

    # Summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")

    for op, ret in results:
        status = "✓ Success" if ret == 0 else "⚠️  Warning/Error"
        print(f"{op}: {status}")

if __name__ == "__main__":
    main()
