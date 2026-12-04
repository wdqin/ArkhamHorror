"""Serve the T05 draft and its pinned inputs, using Python's standard library."""
import argparse
import hashlib
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
pool = (ROOT / "docs/epic-mode/data/t04/pool.json").read_bytes()
if hashlib.sha256(pool).hexdigest() != "4e98499779970c4d592ce5caead2a3867f2afca14c393d25da3dff8e12957d56":
    raise ValueError("Expected the accepted T04 pool at 2991686e7")
cards = json.loads((ROOT / "frontend/public/cards_en.json").read_bytes())
weaknesses = {c["code"]: {"name": c["real_name"], "quantity": c["quantity"]} for c in cards
              if c["pack_code"] == "core" and c.get("subtype_code") == "basicweakness"
              and not c.get("restrictions") and c["code"] != "01000"}
assert sum(c["quantity"] for c in weaknesses.values()) == 10
files = {"/": ("text/html", (HERE / "index.html").read_bytes()),
         "/draft.js": ("text/javascript", (HERE / "draft.js").read_bytes()),
         "/draft.css": ("text/css", (HERE / "draft.css").read_bytes()),
         "/pool.json": ("application/json", pool),
         "/weaknesses.json": ("application/json", json.dumps(weaknesses).encode())}

# Only the four reviewed artifacts are served alongside the draft; no directory browsing.
run = ROOT / "docs/epic-mode/evidence/t05/run"
for filename in ("draft.json", "01001.json", "01002.json", "engine.jsonl"):
    path = run / filename
    if path.is_file():
        mime = "text/plain" if path.suffix == ".jsonl" else "application/json"
        files["/evidence/" + filename] = (mime, path.read_bytes())


class DraftPage(BaseHTTPRequestHandler):
    def do_GET(self):
        resource = files.get(urlsplit(self.path).path)
        if resource is None:
            self.send_error(404)
            return
        mime, data = resource
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=3000)
    args = parser.parse_args()
    ThreadingHTTPServer((args.host, args.port), DraftPage).serve_forever()
