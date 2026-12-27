#!/usr/bin/env python3
"""check_cdn.py — does jsDelivr serve this release to shared map pages yet? (WO-76)

  python3 scripts/check_cdn.py <package folder from build_npm.py> [--purge] [--wait-minutes N]
  python3 scripts/check_cdn.py --self-test

A shared page loads latest.js from a version range (avagahana@0.3) and the rest from the
exact version. After a publish the CDN can serve some files before others, so this:
  1. waits until every viewer module of the exact version answers 200 (icons are left out:
     hundreds of files, loaded one by one only when a map uses them);
  2. with --purge, then asks jsDelivr to refresh the range's latest.js;
  3. waits until the range's latest.js names this version.
Prints one line:
  STATUS=ok VERSION=... MODULES=...
  STATUS=failed ERROR=...
"""
import argparse
import http.server
import json
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CDN = "https://cdn.jsdelivr.net/npm/"
PURGE = "https://purge.jsdelivr.net/npm/"


def modules(folder):
    names = [p.relative_to(folder).as_posix() for p in folder.rglob("*.js")]
    return sorted(n for n in names if n.split("/")[0] not in ("text", "vendor")) + ["text/base.css.js"]


def get(url):
    """The body, or None when it is not served (yet)."""
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            return r.read()
    except (urllib.error.URLError, OSError):
        return None


def check(folder, purge=False, wait=0.0, cdn=CDN, purge_base=PURGE, pause=20.0):
    pkg = json.loads((folder / "package.json").read_text(encoding="utf-8"))
    version = pkg["version"]
    exact = f"avagahana@{version}/"
    range_file = f"avagahana@{'.'.join(version.split('.')[:2])}/latest.js"
    deadline = time.monotonic() + wait * 60
    missing = modules(folder)
    total = len(missing)
    with ThreadPoolExecutor(8) as pool:
        while True:
            served = list(pool.map(lambda n: get(cdn + exact + n) is not None, missing))
            missing = [n for n, ok in zip(missing, served) if not ok]
            if not missing:
                break
            if time.monotonic() >= deadline:
                raise ValueError(f"{len(missing)} of {total} modules of {version} not served, e.g. {missing[0]}")
            time.sleep(pause)
    want = (folder / "latest.js").read_bytes()
    while True:
        if purge:
            get(purge_base + range_file)
        if get(cdn + range_file) == want:
            return version, total
        if time.monotonic() >= deadline:
            raise ValueError(f"{range_file} is not {version}'s")
        time.sleep(pause)


def self_test():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        pkg = root / "avagahana@9.8.7"
        for name, text in {"package.json": '{"version": "9.8.7"}', "index.js": "1", "latest.js": "'9.8.7'",
                           "text/base.css.js": "2", "text/icon.svg.js": "3", "vendor/x.js": "4"}.items():
            (pkg / name).parent.mkdir(parents=True, exist_ok=True)
            (pkg / name).write_text(text, encoding="utf-8")
        assert modules(pkg) == ["index.js", "latest.js", "text/base.css.js"]
        old = root / "avagahana@9.8/latest.js"
        old.parent.mkdir()
        old.write_text("'9.8.6'", encoding="utf-8")

        class Handler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *a):
                super().__init__(*a, directory=tmp)

            def do_GET(self):
                if self.path.startswith("/purge/"):  # the pretend CDN's refresh
                    old.write_text("'9.8.7'", encoding="utf-8")
                    self.path = "/avagahana@9.8/latest.js"
                super().do_GET()

            def log_message(self, *a):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_port}/"
        args = {"cdn": base, "purge_base": base + "purge/", "pause": 0.01}

        def fails(text, **more):
            try:
                check(pkg, **args, **more)
            except ValueError as exc:
                return text in str(exc)
            return False

        try:
            assert fails("is not 9.8.7's"), "an old range must fail"
            assert check(pkg, purge=True, **args) == ("9.8.7", 3)
            build = root / "build"
            build.mkdir()
            for p in pkg.rglob("*"):
                if p.is_file():
                    (build / p.relative_to(pkg)).parent.mkdir(parents=True, exist_ok=True)
                    (build / p.relative_to(pkg)).write_bytes(p.read_bytes())
            (pkg / "index.js").unlink()
            pkg = build
            assert fails("1 of 3 modules"), "a missing module must fail"
        finally:
            server.shutdown()
            server.server_close()
    print("check_cdn: OK")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", nargs="?")
    ap.add_argument("--purge", action="store_true")
    ap.add_argument("--wait-minutes", type=float, default=0)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        self_test()
        return 0
    if not args.folder:
        print("STATUS=failed ERROR=the package folder is required")
        return 1
    try:
        version, total = check(Path(args.folder), args.purge, args.wait_minutes)
    except (OSError, ValueError, KeyError) as exc:
        print(f"STATUS=failed ERROR={exc}")
        return 1
    print(f"STATUS=ok VERSION={version} MODULES={total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
