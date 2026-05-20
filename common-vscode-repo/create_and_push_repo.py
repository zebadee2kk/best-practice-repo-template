#!/usr/bin/env python3
"""
Create a GitHub repo and push local contents safely.
Prompts for token in terminal; does not print or store it.
"""

import getpass
import json
import os
import subprocess
import sys
from typing import Optional
import requests

OWNER = "zebadee2kk"
REPO_NAME = "common-vscode-repo"
VISIBILITY = "private"  # "private" or "public"


def run(cmd: list[str], cwd: Optional[str] = None) -> None:
    result = subprocess.run(cmd, cwd=cwd)
    if result.returncode != 0:
        raise SystemExit(f"Command failed: {' '.join(cmd)}")


def create_repo(token: str) -> None:
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
    }

    data = {
        "name": REPO_NAME,
        "private": VISIBILITY == "private",
        "auto_init": False,
        "description": "GitHub toolkit for auditing, templates, and automation",
    }

    url = "https://api.github.com/user/repos"
    response = requests.post(url, headers=headers, data=json.dumps(data))

    if response.status_code == 201:
        print(f"Created repo: https://github.com/{OWNER}/{REPO_NAME}")
        return

    if response.status_code == 422:
        print("Repo already exists. Continuing...")
        return

    print(f"Failed to create repo: {response.status_code}")
    print(response.text)
    raise SystemExit(1)


def main() -> None:
    print("Create and Push GitHub Repo")
    print("============================")
    print(f"Owner: {OWNER}")
    print(f"Repo: {REPO_NAME}")
    print(f"Visibility: {VISIBILITY}")

    credential = getpass.getpass("GitHub credential (hidden): ")
    if not credential:
        print("No token provided.")
        return

    create_repo(credential)

    # Initialize git and push
    cwd = os.getcwd()
    print("Initializing git...")
    run(["git", "init", "-b", "main"], cwd=cwd)
    run(["git", "add", "."], cwd=cwd)
    run(["git", "commit", "-m", "Initial commit - GitHub toolkit"], cwd=cwd)

    remote_url = f"https://github.com/{OWNER}/{REPO_NAME}.git"
    run(["git", "remote", "add", "origin", remote_url], cwd=cwd)

    print("Pushing to GitHub (you may be prompted to authenticate)...")
    run(["git", "push", "-u", "origin", "main"], cwd=cwd)

    print("Done!")


if __name__ == "__main__":
    main()
