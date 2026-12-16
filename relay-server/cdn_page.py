#!/usr/bin/env python3
"""cdn_page.py — one map as a small web page that loads the viewer from npm (jsDelivr):
for a host that runs a page but not the plugin, a Claude artifact above all.

  python3 relay-server/cdn_page.py "<folder>/<file>.md" --out page.html
                                   [--part ANCHOR] [--view NAME] [--env NAME] [--focus ID] [--node ID]
                                   [--page ID] [--layout LAYOUT] [--colour-by category|level|class|changes]
                                   [--seq ANCHOR [--step N]] [--appearance light|dark] [--trust-marks show|hide]
                                   [--since FILE [--since-label TEXT]] [--before FILE] [--maps-dir DIR]
                                   [--pin | --npm-version VERSION] [--cdn URL]

The page holds the map's text (as data, never as HTML) and a few fixed lines that load
the viewer from the `avagahana` npm package, which hands it its stylesheet, icons and
fonts (scripts/build_npm.py). So the page is about the size of the map, and whoever
publishes it reads only that. Unlike a snapshot (pack.py) it needs the network: jsDelivr
must be reachable from the reader. The built-in theme only.

The page follows the newest patch release of this plugin's minor version (0.3.9 writes
avagahana@0.3): a shared map gets viewer fixes without being published again, and never a
non-additive change, which is a new minor version. --pin keeps it on exactly this plugin's
version, for a copy that must not change.

Needs no relay server. Asks jsDelivr which version the page would load (one request naming
only the package and version). Prints one line:
  STATUS=written FILE=... SIZE=... NPM=ok|old|missing|unchecked [NPM_VERSION=...]
  STATUS=failed ERROR=...
NPM=old: the newest release there is older than this plugin. missing: the page would not open.
"""
from runtime import require_python
require_python()

import argparse
import html
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from serve_maps import COLOUR_BY, VERSION, MAP_DIR_ENV, resolve_maps_dir, safe_join, status_line  # noqa: E402
from pack import map_title, read_file  # noqa: E402

JSDELIVR = "https://cdn.jsdelivr.net/npm/avagahana@{}/"
NPM_VERSION = re.compile(r"[0-9A-Za-z][0-9A-Za-z.-]*")   # a version, a range such as 0.3, or a tag

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="generator" content="Avagahana {version} cdn_page.py">
<title>{title}</title>
<style>html,body{{margin:0;height:100%}}#avagahana-map{{position:fixed;inset:0}}</style>
</head>
<body>
<main id="avagahana-map"></main>
<script type="module">
const map = {data};
const element = document.getElementById('avagahana-map');
try {{
  const {{ mountMap }} = await import('{base}{entry}');
  await mountMap(element, map);
}} catch (x) {{
  element.textContent = `This map could not load its viewer. Reload the page to try again. (${{x?.message || x}})`;
}}
</script>
</body>
</html>
"""


def page(map_text, map_path, options, base, entry="latest.js"):
    data = dict(options, text=map_text, path=map_path)
    # as JSON in a script: no "<" at all, so nothing in it can end or open a tag
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    if "'" in base or "\\" in base or "<" in base:
        raise ValueError("the CDN address may not hold quotes, backslashes or <")
    return PAGE.format(version=html.escape(VERSION), title=html.escape(map_title(map_text, Path(map_path).stem)),
                       base=base, entry=entry, data=payload)


def numbers(version):
    return tuple(int(n) for n in re.findall(r"\d+", version.split("-")[0]))


def on_cdn(url):
    """(NPM, the version jsDelivr answers with or None) for the file the page imports."""
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "avagahana-cdn-page"})
        with urllib.request.urlopen(req, timeout=8) as r:
            found = r.headers.get("x-jsd-version")
    except urllib.error.HTTPError as exc:
        return ("missing" if exc.code == 404 else "unchecked"), None
    except OSError:
        return "unchecked", None
    if found and VERSION != "unknown" and numbers(found) < numbers(VERSION):
        return "old", found
    return "ok", found


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("map", help="map path relative to the maps folder, with forward slashes")
    ap.add_argument("--out", required=True, help="the HTML file to write")
    ap.add_argument("--part", help="which of the file's diagrams: its heading's anchor")
    ap.add_argument("--view")
    ap.add_argument("--env")
    ap.add_argument("--focus", help="drill into this node first")
    ap.add_argument("--node", help="the node pointed at")
    ap.add_argument("--page", help="open this node's page")
    ap.add_argument("--layout", help="diagram layout identifier (for example hubs, flow or layers)")
    ap.add_argument("--colour-by", choices=list(COLOUR_BY))
    ap.add_argument("--seq", help="open this sequence over its view: its heading's anchor")
    ap.add_argument("--step", type=int, help="the sequence's step, from 1")
    ap.add_argument("--trust-marks", choices=("show", "hide"))
    ap.add_argument("--appearance", choices=("light", "dark"), help="default: the reader's system setting")
    ap.add_argument("--since", help="an older version of the map: every reader sees what changed since it")
    ap.add_argument("--since-label", help='with --since: "Since <label>" in the info panel')
    ap.add_argument("--before", help="an earlier version of the map: Before and After, and the changes list")
    ap.add_argument("--maps-dir", default=None, help=f"the maps folder (default: ${MAP_DIR_ENV})")
    which = ap.add_mutually_exclusive_group()
    which.add_argument("--pin", action="store_true", help=f"load exactly this plugin's version ({VERSION}), for a copy that must not change")
    which.add_argument("--npm-version", help="the package version, range or tag to load (a test)")
    ap.add_argument("--cdn", help="load the package from this address instead of jsDelivr (a test); ends with /")
    args = ap.parse_args(argv)

    maps_dir, problem = resolve_maps_dir(args.maps_dir)
    if problem:
        print(status_line("failed", error=problem))
        return 1
    full = safe_join(maps_dir, args.map)
    if full is None or not full.is_file() or full.suffix != ".md":
        print(status_line("failed", error=f"no map {args.map} in {maps_dir}"))
        return 1
    if args.step is not None and not args.seq:
        print(status_line("failed", error="--step needs --seq"))
        return 1
    options = {"marks": bool(args.since)}
    for flag in ("since", "before"):
        name = getattr(args, flag)
        if name:
            text, problem = read_file(f"--{flag}", name)
            if problem:
                print(status_line("failed", error=problem))
                return 1
            options[flag] = text
    if args.since_label:
        options["sinceLabel"] = args.since_label
    state = {k: v for k, v in {"part": args.part, "view": args.view, "env": args.env, "focus": args.focus, "node": args.node,
                               "page": args.page, "layout": args.layout, "seq": args.seq, "step": args.step}.items() if v is not None}
    if state:
        options["state"] = state
    prefs = {k: v for k, v in {"appearance": args.appearance, "colourBy": args.colour_by}.items() if v}
    prefs["trustMarks"] = args.trust_marks != "hide"
    options["prefs"] = prefs

    if args.npm_version and not NPM_VERSION.fullmatch(args.npm_version):
        print(status_line("failed", error=f"--npm-version {args.npm_version} is not a version, range or tag"))
        return 1
    if VERSION == "unknown" and not (args.npm_version or args.cdn):
        print(status_line("failed", error="this plugin's version is unknown; pass --npm-version"))
        return 1
    base = args.cdn or JSDELIVR.format(args.npm_version or (VERSION if args.pin else ".".join(VERSION.split(".")[:2])))
    entry = "artifact.js" if args.pin else "latest.js"
    try:
        text = page(full.read_text(encoding="utf-8"), Path(args.map).as_posix(), options, base, entry)
        out = Path(args.out).expanduser()
        out.write_bytes(text.encode("utf-8"))
    except (OSError, ValueError) as exc:
        print(status_line("failed", error=getattr(exc, "strerror", None) or exc))
        return 1
    npm, found = ("unchecked", None) if args.cdn else on_cdn(base + entry)
    print(status_line("written", file=out.resolve(), size=out.stat().st_size, npm=npm, npm_version=found))
    return 0


if __name__ == "__main__":
    sys.exit(main())
