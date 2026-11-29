"""Static test server for site/ (owned by test-engineer).

Serves ``site/`` like ``python -m http.server -d site`` does. Optionally mounts
a self-hosted Pyodide distribution at ``/_pyodide/`` so the analyzer can be
tested in a real browser without the jsDelivr CDN:

    python tests/serve.py --port 8000 --pyodide /path/to/pyodide-314.0.8/pyodide

then open http://localhost:8000/?pyodide=/_pyodide/
"""

from __future__ import annotations

import argparse
import functools
import http.server
import os
import threading
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / "site"


class Handler(http.server.SimpleHTTPRequestHandler):
    pyodide_dir: Path | None = None
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      ".mjs": "text/javascript", ".wasm": "application/wasm",
                      ".whl": "application/zip", ".jsonl": "application/x-ndjson"}

    def translate_path(self, path: str) -> str:
        if self.pyodide_dir is not None and path.startswith("/_pyodide/"):
            rel = path.split("?", 1)[0][len("/_pyodide/"):]
            return str((self.pyodide_dir / rel).resolve())
        return super().translate_path(path)

    def log_message(self, *args) -> None:  # keep test output quiet
        pass


def make_server(port: int = 0, pyodide_dir: Path | None = None, site: Path = SITE):
    handler = functools.partial(type("H", (Handler,), {"pyodide_dir": pyodide_dir}), directory=str(site))
    return http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)


def serve_in_thread(port: int = 0, pyodide_dir: Path | None = None):
    srv = make_server(port, pyodide_dir)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--pyodide", type=Path, default=os.environ.get("PYODIDE_DIR"))
    args = ap.parse_args()
    srv = make_server(args.port, args.pyodide)
    print(f"serving {SITE} on http://127.0.0.1:{srv.server_address[1]}/"
          + (f" (Pyodide from {args.pyodide} at /_pyodide/)" if args.pyodide else ""))
    srv.serve_forever()
