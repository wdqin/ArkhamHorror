"""Publish the fixed T05 web component from playtest/t05 and verify the public release."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
from urllib.request import Request, urlopen
from urllib.error import URLError
from http.client import HTTPException

import entry

GIT = "/workspace/ArkhamHorror"
REMOTE = "https://github.com/wdqin/ArkhamHorror.git"
REF = "refs/heads/playtest/t05"
BASE = "15b843449c74f36a621c49538cc17e7d30c8a029"
DIST = Path(GIT) / "frontend/dist"
STATE = Path("/workspace/work/arkham-relay")
MOUNT = "/epic/t05/"
BUILDS = "/epic/t05-builds/"
CATALOG = "frontend/public/cards_en.json"
POOL = "docs/epic-mode/data/t04/pool.json"
DRAFT = "tools/epic-draft/"
ASSETS = ("index.html", "draft.js", "draft.css", "pool.json", "weaknesses.json")
HOME_LINK = """<nav id="epic-draft-entry" hidden style="padding:.4rem 1rem;background:#132e28"><a style="color:#fff" href="/epic/t05/">T05 · 双人轮抽</a></nav>
<script>function showEpicDraftEntry(){document.getElementById("epic-draft-entry").hidden=!["","#","#/","#/sign-in"].includes(location.hash.split("?")[0])}showEpicDraftEntry();addEventListener("hashchange",showEpicDraftEntry)</script>"""


def git(repo, *args, timeout=90):
    return subprocess.check_output(["git", "-C", str(repo), *args], timeout=timeout,
                                   env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})


def revision(value):
    if not re.fullmatch(r"[0-9a-f]{40}", value):
        raise ValueError("Expected a full 40-character Git commit")
    return value


def desired(repo):
    fields = git(repo, "ls-remote", "--exit-code", REMOTE, REF).split()
    if len(fields) != 2 or fields[1].decode() != REF:
        raise ValueError("Missing release branch")
    return revision(fields[0].decode())


def source(repo, sha, name):
    return git(repo, "show", f"{sha}:{name}")


def digest(content):
    return hashlib.sha256(content).hexdigest()


def validate_scope(repo, sha):
    git(repo, "merge-base", "--is-ancestor", BASE, sha)
    paths = git(repo, "diff", "--name-only", "-z", BASE, sha).decode().split("\0")
    supported = {POOL, CATALOG, *(DRAFT + name for name in ASSETS[:3])}
    for path in filter(None, paths):
        if path not in supported and not path.startswith("docs/"):
            raise ValueError(f"This T05 publisher cannot deploy changes to {path}")


def make_assets(repo, sha):
    # The owner only reads tracked blobs. It never executes scripts from the release candidate.
    validate_scope(repo, sha)
    assets = {name: source(repo, sha, DRAFT + name) for name in ASSETS[:3]}
    assets["pool.json"] = source(repo, sha, POOL)
    # Retain the exact fixed T04 input used by the standalone server and smoke test.
    if digest(assets["pool.json"]) != "4e98499779970c4d592ce5caead2a3867f2afca14c393d25da3dff8e12957d56":
        raise ValueError("T04 fixed menu differs from the accepted input")
    catalog = json.loads(source(repo, sha, CATALOG))
    bag = {c["code"]: {"name": c["real_name"], "quantity": c["quantity"]} for c in catalog
           if c["pack_code"] == "core" and c.get("subtype_code") == "basicweakness"
           and not c.get("restrictions") and c["code"] != "01000"}
    if sum(c["quantity"] for c in bag.values()) != 10:
        raise ValueError("Unexpected weakness pool")
    assets["weaknesses.json"] = json.dumps(bag).encode()
    # Keep a tab on one immutable build even if a new release arrives during its draft.
    prefix = (BUILDS + sha + "/").encode()
    for file, dependencies in (("index.html", ("draft.css", "draft.js")), ("draft.js", ("pool.json", "weaknesses.json"))):
        for name in dependencies:
            old = f'"/{name}"'.encode()
            if assets[file].count(old) != 1:
                raise ValueError(f"Expected the T05 reference to {name} in {file}")
            assets[file] = assets[file].replace(old, b'"' + prefix + name.encode() + b'"')
    return assets


def manifest(sha, assets):
    return {"component": "t05-draft", "revision": sha,
            "sha256": {name: digest(assets[name]) for name in ASSETS}}


def atomic_write(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        tmp = Path(handle.name)
        handle.write(data)
    try:
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def install(repo, sha, dist):
    epic = dist / "epic"
    builds = epic / "t05-builds"
    builds.mkdir(parents=True, exist_ok=True)
    assets = make_assets(repo, sha)
    assets["version.json"] = (json.dumps(manifest(sha, assets)) + "\n").encode()
    build = builds / sha
    if not build.exists():
        tmp = Path(tempfile.mkdtemp(dir=builds))
        try:
            for name, data in assets.items():
                (tmp / name).write_bytes(data)
            tmp.rename(build)
        finally:
            if tmp.exists():
                shutil.rmtree(tmp)
    if not all((build / name).read_bytes() == data for name, data in assets.items()):
        raise ValueError("Existing release files differ from Git")
    live = epic / "t05"
    if live.exists() and not live.is_symlink():
        raise ValueError("Mount already occupied")
    home = dist / "index.html"
    html = home.read_text()
    # Replace only the navigation previously installed by this publisher.
    updated = re.sub(r'<nav id="epic-draft-entry"[^\n]*</nav>\n<script>function showEpicDraftEntry\(\).*?</script>',
                     lambda _: HOME_LINK, html, count=1)
    if HOME_LINK not in html and html.count("<body>") != 1:
        raise ValueError("Unknown game homepage layout")
    link = epic / ".next-t05"
    link.unlink(missing_ok=True)
    link.symlink_to(Path("t05-builds") / sha)
    link.replace(live)
    if HOME_LINK not in updated:
        updated = updated.replace("<body>", "<body>\n" + HOME_LINK, 1)
    if updated != html:
        atomic_write(home, updated.encode())
    print("ACTIVE", sha, flush=True)


def sync_once():
    sha = desired(GIT)
    live = DIST / "epic/t05"
    if live.is_symlink() and os.readlink(live) == f"t05-builds/{sha}" and (live / "version.json").is_file():
        if HOME_LINK in (DIST / "index.html").read_text():
            return
    git(GIT, "fetch", "--quiet", "--no-tags", REMOTE, REF)
    # Fetch by branch; never activate a stale observation after a concurrent branch update.
    if desired(GIT) == sha:
        install(GIT, sha, DIST)


def watch():
    if os.environ.get("CODEX_ENVIRONMENT_ID") != entry.OWNER:
        raise ValueError("Only the registered owner may activate releases")
    STATE.mkdir(parents=True, exist_ok=True)
    with (STATE / "t05-publisher.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        while True:
            try:
                sync_once()
            except (ValueError, OSError, subprocess.SubprocessError, KeyError) as error:
                print("T05 release pending:", error, file=sys.stderr, flush=True)
            time.sleep(30)


def get(path):
    url = entry.ORIGIN + path
    req = Request(url, headers={"Cache-Control": "no-cache"})
    with urlopen(req, timeout=25) as response:
        if response.status != 200 or response.url != url:
            raise ValueError(f"Unexpected response for {path}")
        return response.read()


def verify_public(repo, sha):
    expected = make_assets(repo, sha)
    expected_manifest = manifest(sha, expected)
    if json.loads(get(MOUNT + "version.json")) != expected_manifest:
        raise ValueError("The public revision or asset hashes differ")
    if get(MOUNT) != expected["index.html"]:
        raise ValueError("The stable URL did not serve the requested build")
    for name in ASSETS[1:]:
        if get(BUILDS + sha + "/" + name) != expected[name]:
            raise ValueError(f"The public {name} differs from this commit")
    if HOME_LINK.encode() not in get("/") or not entry.check():
        raise ValueError("The original game or draft link is unavailable")
    # A second request detects a switch while the immutable files were being checked.
    if json.loads(get(MOUNT + "version.json")) != expected_manifest:
        raise ValueError("The release changed during verification")


def request_release(repo, sha, publish):
    sha = revision(sha)
    if git(repo, "rev-parse", sha + "^{commit}").decode().strip() != sha:
        raise ValueError("Unknown commit")
    make_assets(repo, sha)
    if publish:
        git(repo, "-c", "push.followTags=false", "push", REMOTE, sha + ":" + REF)
        print("REQUESTED", sha, flush=True)
    timeout = time.monotonic() + 180
    while True:
        if desired(repo) != sha:
            raise ValueError("Requested revision differs from the release branch")
        try:
            verify_public(repo, sha)
            if desired(repo) != sha:
                raise SystemExit("Superseded by a newer request during verification")
            print("READY", sha, entry.ORIGIN + MOUNT, flush=True)
            return
        except (URLError, OSError, HTTPException, ValueError) as error:
            if time.monotonic() >= timeout:
                raise SystemExit(f"PENDING {sha}: {error}. Resume the owner task to process the request.")
            print("Waiting for public acceptance:", error, flush=True)
            time.sleep(7)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("watch")
    for mode in ("request", "verify"):
        cmd = commands.add_parser(mode)
        cmd.add_argument("revision")
        cmd.add_argument("--repo", default=".")
    args = parser.parse_args()
    if args.command == "watch":
        watch()
    else:
        request_release(args.repo, args.revision, args.command == "request")
