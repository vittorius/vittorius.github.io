"""Shared Chromium container and output helpers for the site's capture scripts."""

import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time


VERSION = "1.58.0"
DOCKERFILE = f"""FROM mcr.microsoft.com/playwright:v{VERSION}-noble
RUN npm install --prefix /opt/og --no-audit --no-fund playwright@{VERSION}
CMD ["/opt/og/node_modules/.bin/playwright", "run-server", "--host", "0.0.0.0", "--port", "3000"]
"""
IMAGE = "zola-og-playwright:" + hashlib.sha256(DOCKERFILE.encode()).hexdigest()[:12]


class Error(Exception):
    pass


def run(command, **kwargs):
    return subprocess.run(command, check=True, timeout=kwargs.pop("timeout", 600), **kwargs)


def ensure_image():
    if not shutil.which("docker"):
        raise Error("Docker is required. Install Docker Desktop and start its daemon.")
    result = subprocess.run(["docker", "info"], capture_output=True, text=True, timeout=20)
    if result.returncode:
        raise Error("Docker is unavailable. Start its daemon.\n" + result.stderr.strip())
    exists = subprocess.run(["docker", "image", "inspect", IMAGE], capture_output=True, timeout=20)
    if exists.returncode:
        print("Building the cached Playwright image (first run may take several minutes)...", flush=True)
        run(["docker", "build", "-t", IMAGE, "-"], input=DOCKERFILE, text=True, timeout=1800)


def browser_server(stack):
    name = f"zola-og-{os.getpid()}-{os.urandom(4).hex()}"

    def stop():
        subprocess.run(["docker", "rm", "-f", name], capture_output=True, timeout=30)

    stack.callback(stop)
    run(["docker", "run", "-d", "--rm", "--init", "--shm-size=1g", "--name", name,
         "-p", "127.0.0.1::3000", IMAGE], stdout=subprocess.DEVNULL)
    port = run(["docker", "port", name, "3000/tcp"], capture_output=True, text=True).stdout.strip().rsplit(":", 1)[1]
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        logs = subprocess.run(["docker", "logs", name], capture_output=True, text=True, timeout=10)
        if "Listening on" in logs.stdout + logs.stderr:
            return f"ws://127.0.0.1:{port}/"
        time.sleep(0.25)
    raise Error("Timed out starting Playwright:\n" + logs.stdout + logs.stderr)


def atomic_write(path, data):
    descriptor, temporary = tempfile.mkstemp(prefix=".og-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as file:
            file.write(data)
        os.chmod(temporary, path.stat().st_mode & 0o777 if path.exists() else 0o644)
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)
