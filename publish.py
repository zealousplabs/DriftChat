"""Publish an extracted release to a NEW private repo using authenticated GitHub CLI."""

import os
from pathlib import Path
from subprocess import run

os.chdir(Path(__file__).resolve().parent)
if Path(".git").exists():
    raise SystemExit("Already a repository. Use git to push your current branch.")


def call(*args):
    run(args, check=True)


call("gh", "auth", "status")
call("git", "init", "-b", "main")
call(
    "git",
    "add",
    "app.py",
    "design.py",
    "words.py",
    "keys.py",
    "gateway.py",
    "test_app.py",
    "requirements.txt",
    "README.md",
    "Start-Windows.cmd",
    "start-linux.sh",
    "publish.py",
    ".gitignore",
    ".github/workflows/build.yml",
    "notices",
    "packaging",
)
call("git", "commit", "-m", "DriftChat private beta 0.3.0")
call(
    "gh",
    "repo",
    "create",
    "DriftChat",
    "--private",
    "--source=.",
    "--remote=origin",
    "--push",
)
