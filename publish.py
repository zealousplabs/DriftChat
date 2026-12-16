"""Create a new private GitHub repository from a clean source extraction."""
from pathlib import Path
import os
import subprocess

os.chdir(Path(__file__).resolve().parent)
if Path('.git').exists():
    raise SystemExit('This folder already has a Git repository. Publish it with git or gh directly.')


def run(*args):
    subprocess.run(args, check=True)


run('gh', 'auth', 'status')
run('git', 'init', '-b', 'main')
run('git', 'add', 'app.py', 'gateway.py', 'test_app.py', 'requirements.txt', 'README.md',
    'Start-Windows.cmd', 'start-linux.sh', 'publish.py', '.gitignore', '.github/workflows/build.yml')
run('git', 'commit', '-m', 'Initial DriftChat desktop overlay')
run('gh', 'repo', 'create', 'DriftChat', '--private', '--source=.', '--remote=origin', '--push')
