#!/usr/bin/env python3
"""Fresh checks from any chat; only the designated Cloud instance can resume the game."""
import concurrent.futures
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
OWNER = "ccarenv_b64_Y2NhcmVudl9kZTA4YmEyODg3OWM4MTkxOGNjMjdmNTRjNjY2NDI4Mw"
ORIGIN = "https://codex-play.arkhorali.xyz"
PATHS = ("/", "/health", "/api/v1/site-settings")


def probe(path):
    try:
        request = Request(ORIGIN + path, headers={"Cache-Control": "no-cache"})
        with urlopen(request, timeout=10) as response:
            data = response.read(256 * 1024)
            if response.status != 200 or response.url != ORIGIN + path:
                return "unexpected response"
            if path == "/" and not re.search(rb"<title>\s*Arkham Horror\s*</title>", data, re.I):
                return "wrong page"
            if path == "/health" and data.strip():
                return "unexpected health response"
            if path.endswith("settings"):
                settings = json.loads(data)
                if not isinstance(settings, dict) or not isinstance(settings.get("assetHost"), str) or not settings["assetHost"]:
                    return "invalid game settings"
    except HTTPError as error:
        return str(error.code)
    except (URLError, OSError, ValueError, HTTPException) as error:
        return type(error).__name__
    return "200"


def check():
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        status = dict(zip(PATHS, executor.map(probe, PATHS)))
    print(datetime.now().astimezone().isoformat(timespec="seconds"), json.dumps(status), flush=True)
    return all(code == "200" for code in status.values())


def start_owner_publisher():
    if os.environ.get("CODEX_ENVIRONMENT_ID") == OWNER:
        # The worker holds a non-blocking lifetime lock. Repeated entry checks are safe.
        state = Path("/workspace/work/arkham-relay")
        state.mkdir(parents=True, exist_ok=True)
        with (state / "t05-publisher.log").open("a") as log:
            subprocess.Popen([sys.executable, str(HERE / "release-t05.py"), "watch"],
                             stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True)


def main():
    start_owner_publisher()
    if check():
        print("READY", ORIGIN + "/")
        return 0
    if os.environ.get("CODEX_ENVIRONMENT_ID") != OWNER:
        print("OWNER_OFFLINE_OR_UNREACHABLE: reopen the original Cloud task and run this entry there.")
        return 75
    # Only this instance has the authoritative, live playtest database.
    print("Checking the designated owner's existing services.", flush=True)
    result = subprocess.run(["bash", str(HERE / "resume-owner.sh")], check=False)
    if result.returncode:
        return result.returncode
    deadline = time.monotonic() + 180
    while time.monotonic() < deadline:
        if check():
            print("READY", ORIGIN + "/")
            return 0
        time.sleep(10)
    print("PUBLIC_PENDING: see /workspace/work/arkham-relay/relay-current.log; rerun to recheck.")
    return 75


if __name__ == "__main__":
    sys.exit(main())
