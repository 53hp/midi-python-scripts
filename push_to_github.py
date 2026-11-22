"""
push_to_github.py
=================
Run this script once to create a new GitHub repo and upload all your
Python MIDI scripts to it.

How to run:
    python push_to_github.py

You will be asked for:
    1. Your GitHub username  (e.g.  cvvcmusic  or  DanOConnor)
    2. A GitHub Personal Access Token
       - Go to github.com → profile pic → Settings → Developer settings
         → Personal access tokens → Tokens (classic) → Generate new token
       - Tick the "repo" checkbox, then generate and copy the token
"""

import subprocess
import sys
import os
import getpass

# ── Your GitHub email is pre-filled ──────────────────────────────────────────
GITHUB_EMAIL = "cvvcmusic@gmail.com"

# ─────────────────────────────────────────────────────────────────────────────

def run(cmd, cwd=None, check=True):
    """Run a shell command and print it."""
    print(f"  → {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if result.stdout.strip():
        print(result.stdout.strip())
    if result.returncode != 0 and check:
        print(f"\n❌ Error: {result.stderr.strip()}")
        sys.exit(1)
    return result

def main():
    print("\n" + "="*60)
    print("  GitHub Setup — Python MIDI Scripts")
    print("="*60 + "\n")

    # ── Get user input ────────────────────────────────────────────────────────
    username = input("Enter your GitHub username: ").strip()
    token    = getpass.getpass("Paste your GitHub Personal Access Token (hidden): ").strip()
    repo     = input("Name for the new GitHub repo (e.g. python-midi-scripts): ").strip()

    if not username or not token or not repo:
        print("\n❌ Username, token, and repo name are all required.")
        sys.exit(1)

    # ── Check git is installed ────────────────────────────────────────────────
    print("\n[1/6] Checking git is installed...")
    result = run(["git", "--version"], check=False)
    if result.returncode != 0:
        print("\n❌ Git is not installed on your Mac.")
        print("   Install it by running:  brew install git")
        print("   Or download from:       https://git-scm.com/download/mac")
        sys.exit(1)
    print("  ✓ Git is installed")

    # ── Check requests is available ───────────────────────────────────────────
    try:
        import requests
    except ImportError:
        print("\nInstalling 'requests' library...")
        subprocess.run([sys.executable, "-m", "pip", "install", "requests"], check=True)
        import requests

    # ── Create the GitHub repo via API ────────────────────────────────────────
    print(f"\n[2/6] Creating GitHub repo '{repo}'...")
    resp = requests.post(
        "https://api.github.com/user/repos",
        json={
            "name": repo,
            "description": "Python MIDI generators and tools for Eurorack and DAW production",
            "private": False,
            "auto_init": False,
        },
        headers={
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json",
        },
    )

    if resp.status_code == 201:
        print(f"  ✓ Repo created: https://github.com/{username}/{repo}")
    elif resp.status_code == 422:
        print(f"  ⚠️  Repo '{repo}' already exists — continuing with existing repo.")
    else:
        print(f"\n❌ Could not create repo. GitHub said: {resp.json().get('message', resp.text)}")
        print("   Check your token has 'repo' permissions and try again.")
        sys.exit(1)

    # ── Work in the folder where this script lives ────────────────────────────
    folder = os.path.dirname(os.path.abspath(__file__))
    print(f"\n[3/6] Initialising git in:\n      {folder}")

    # If already a git repo, skip init
    git_dir = os.path.join(folder, ".git")
    if not os.path.exists(git_dir):
        run(["git", "init"], cwd=folder)
    else:
        print("  ✓ Git already initialised in this folder")

    # ── Configure git identity ────────────────────────────────────────────────
    print("\n[4/6] Configuring git identity...")
    run(["git", "config", "user.email", GITHUB_EMAIL], cwd=folder)
    run(["git", "config", "user.name",  username],     cwd=folder)
    print(f"  ✓ Email: {GITHUB_EMAIL}")
    print(f"  ✓ Name:  {username}")

    # ── Stage and commit all files ────────────────────────────────────────────
    print("\n[5/6] Staging all files...")
    run(["git", "add", "."], cwd=folder)
    run(["git", "commit", "-m", "Initial commit - Python MIDI scripts and tools"], cwd=folder)
    print("  ✓ All files committed")

    # ── Push to GitHub ────────────────────────────────────────────────────────
    print(f"\n[6/6] Pushing to GitHub...")
    remote_url = f"https://{username}:{token}@github.com/{username}/{repo}.git"

    # Remove existing remote if any
    run(["git", "remote", "remove", "origin"], cwd=folder, check=False)
    run(["git", "remote", "add", "origin", remote_url], cwd=folder)
    run(["git", "branch", "-M", "main"], cwd=folder)
    run(["git", "push", "-u", "origin", "main"], cwd=folder)

    print("\n" + "="*60)
    print("  ✅ Done! Your scripts are now on GitHub.")
    print(f"  🔗 https://github.com/{username}/{repo}")
    print("="*60 + "\n")
    print("To update GitHub in future, just run:")
    print('  git add .')
    print('  git commit -m "your message here"')
    print('  git push\n')

if __name__ == "__main__":
    main()
