"""Build in a temporary directory to protect existing dependencies and output."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

source = Path(__file__).resolve().parent
port = 4862
output = "dist"
with tempfile.TemporaryDirectory(prefix="web-demo-") as work:
    root = source
    if output != "public":
        root = Path(work)
        shutil.copytree(source, root, dirs_exist_ok=True, ignore=shutil.ignore_patterns(
            ".git", "node_modules", "dist", "dist-prod", ".turbo", ".venv", ".env",
            "*.local", "*.log", "test-results", "coverage", ".vercel", "__pycache__"))
        env = {k: v for k, v in os.environ.items() if not k.startswith(("VITE_", "PRODUCTION_API_URL"))}
        subprocess.run(["npm", "ci", "--include=dev", "--prefer-offline", "--no-audit"], cwd=root, env=env, check=True)
        subprocess.run(["npm", "run", "build"], cwd=root, env=env, check=True)
    try:
        subprocess.run([sys.executable, str(source / "serve.py"), str(port), str(root / output)], check=True)
    except KeyboardInterrupt:
        pass
