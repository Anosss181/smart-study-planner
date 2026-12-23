
import os
import subprocess
import time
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

        if any(
            part.lower() in {"instance", ".venv", "venv"}
            for part in relative.parts
        ):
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
        destination = f"{REMOTE_DIR}/{relative}"

        for attempt in range(5):
            time.sleep(1.6)

            try:
                with path.open("rb") as file:
                    response = requests.post(
                        f"{BASE_URL}/files/path{destination}",
                        headers=HEADERS,
                        files={"content": file},
                        timeout=60,
                    )

                if response.status_code == 429:
                    if attempt == 4:
                        response.raise_for_status()

                    retry_after = response.headers.get("Retry-After")

                    try:
                        wait = (
                            float(retry_after)
                            if retry_after
                            else 5 * (2 ** attempt)
                        )
                    except ValueError:
                        wait = 5 * (2 ** attempt)

                    wait = min(wait, 120)
                    print(f"Rate limited. Retrying in {wait} seconds...")
                    time.sleep(wait)
                    continue

                response.raise_for_status()
                print(f"Uploaded: {relative}")
                break

            except (requests.exceptions.ConnectionError,
                    requests.exceptions.Timeout) as error:

                if attempt == 4:
                    raise

                wait = min(5 * (2 ** attempt), 120)
                print(
                    f"Connection error: {error}. "
                    f"Retrying in {wait} seconds..."
                )
                time.sleep(wait)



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
