"""Read-only Git repository status with an explicit working directory."""
from pathlib import Path
import subprocess

def git_status(root):
    path = Path(root).resolve(strict=True)
    result = subprocess.run(["git", "-C", str(path), "status", "--porcelain=v1", "--branch"],
                            capture_output=True, text=True, timeout=15, check=True,
                            shell=False)
    return result.stdout.splitlines()[:500]
