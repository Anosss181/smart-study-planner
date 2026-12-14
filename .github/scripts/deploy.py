
import os
import subprocess
from pathlib import Path

import requests

USERNAME = os.environ["PA_USERNAME"]
API_TOKEN = os.environ["PA_API_TOKEN"]

PROJECT = Path(__file__).resolve().parents[2]
REMOTE_DIR = f"/home/{USERNAME}/smart-study-planner"
BASE_URL = f"https://www.pythonanywhere.com/api/v0/user/{USERNAME}"

HEADERS = {"Authorization": f"Token {API_TOKEN}"}

EXCLUDED_SUFFIXES = (
    ".db",
    ".sqlite",
    ".sqlite3",
    ".pyc",
    ".db-wal",
    ".db-shm",
    ".sqlite-wal",
    ".sqlite-shm",
    ".sqlite3-wal",
    ".sqlite3-shm",
)


def tracked_files():
    result = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=PROJECT,
        check=True,
        capture_output=True,
    )

    files = []

    for item in result.stdout.split(b"\0"):
        if not item:
            continue

        relative = Path(item.decode())
        filename = relative.name.lower()

        if relative.parts[0] == ".github":
            continue

        if any(part in {"instance", ".venv", "venv"} for part in relative.parts):
            continue

        if filename.startswith(".env"):
            continue

        if filename.endswith(EXCLUDED_SUFFIXES):
            continue

        files.append(PROJECT / relative)

    return files


def upload_files():
    for path in tracked_files():
        relative = path.relative_to(PROJECT)
        destination = f"{REMOTE_DIR}/{relative.as_posix()}"

        with path.open("rb") as file:
            response = requests.post(
                f"{BASE_URL}/files/path{destination}",
                headers=HEADERS,
                files={"content": file},
                timeout=60,
            )

        response.raise_for_status()
        print(f"Uploaded: {relative}")


def reload_website():
    response = requests.post(
        f"{BASE_URL}/webapps/{USERNAME}.pythonanywhere.com/reload/",
        headers=HEADERS,
        timeout=60,
    )
    response.raise_for_status()
    print("Website reloaded successfully.")


if __name__ == "__main__":
    upload_files()
    reload_website()
