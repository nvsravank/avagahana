#!/usr/bin/env python3
"""build_npm.py — the npm package `avagahana`: the viewer, for pages that load it from a CDN.

  python3 scripts/build_npm.py --out <empty or new folder> [--version X.Y.Z[-pre]]
  python3 scripts/build_npm.py --self-test

The package is map-viewer/ (without test/ and its README), the repository's LICENSE, a
README and package.json made here, artifact.js and latest.js (scripts/npm/), and text/: every file the
viewer would fetch (base.css, icons.json, vendor-icons.json, mark.svg, every icon SVG,
the built-in theme's fonts) again as a module that exports its contents, fonts as base64.
A page that may import modules from the CDN but not fetch from it (a Claude artifact)
then carries only the map (relay-server/cdn_page.py writes one).

The version is the plugin's (.claude-plugin/plugin.json) unless --version gives a
prerelease of a later one for a test. Releases are published by
.github/workflows/publish.yml when the version's tag is pushed. Prints one line:
  STATUS=built DIR=... VERSION=... FILES=...
  STATUS=failed ERROR=...
"""
import argparse
import base64
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VIEWER = ROOT / "map-viewer"
TEMPLATES = Path(__file__).resolve().parent / "npm"
VERSION_RE = re.compile(r"\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?")
REPO = "https://github.com/nvsravank/avagahana"
# files the viewer reads through its assets option (icons.js, viewer.js)
TEXT_FILES = ("base.css", "icons.json", "vendor-icons.json", "mark.svg")


def plugin_version():
    return json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]


def font_names():
    """The built-in theme's face files, in the order theme.js lists them."""
    return re.findall(r"face\('(\w+)'", (VIEWER / "themes/default/theme.js").read_text(encoding="utf-8"))


def module(value):
    # JSON is a JavaScript expression; "<" escaped so no copy holds a tag
    return "export default " + json.dumps(value, ensure_ascii=False).replace("<", "\\u003c") + ";\n"


def package_json(version):
    return {
        "name": "avagahana",
        "version": version,
        "description": "Read-only viewer for Avagahana maps: diagrams an AI agent writes as Markdown text.",
        "type": "module",
        "main": "index.js",
        "exports": {".": "./index.js", "./*": "./*"},
        "license": "MIT",
        "author": "nvsravank",
        "repository": {"type": "git", "url": f"git+{REPO}.git"},
        "homepage": f"{REPO}#readme",
        "bugs": {"url": f"{REPO}/issues"},
        "keywords": ["diagram", "map", "viewer", "mermaid", "architecture", "ai-agent"],
    }


def build(out, version):
    if out.exists() and any(out.iterdir()):
        raise ValueError(f"{out} is not empty")
    out.mkdir(parents=True, exist_ok=True)
    for src in sorted(VIEWER.rglob("*")):
        rel = src.relative_to(VIEWER)
        if not src.is_file() or rel.parts[0] == "test" or rel.as_posix() == "README.md" or src.name == ".DS_Store":
            continue
        dst = out / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    shutil.copyfile(ROOT / "LICENSE", out / "LICENSE")
    shutil.copyfile(TEMPLATES / "artifact.js", out / "artifact.js")
    for name in ("README.md", "latest.js"):
        text = (TEMPLATES / name).read_text(encoding="utf-8").replace("{{version}}", version)
        (out / name).write_text(text, encoding="utf-8")
    (out / "package.json").write_text(json.dumps(package_json(version), indent=2) + "\n", encoding="utf-8")

    def text_module(rel, value):
        dst = out / "text" / f"{rel}.js"
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(module(value), encoding="utf-8")

    for name in TEXT_FILES:
        text_module(name, (VIEWER / name).read_text(encoding="utf-8"))
    for svg in sorted((VIEWER / "vendor").rglob("*.svg")):
        text_module(svg.relative_to(VIEWER).as_posix(), svg.read_text(encoding="utf-8"))
    names = font_names()
    if not names:
        raise ValueError("no font faces found in themes/default/theme.js")
    for n in names:
        rel = f"themes/default/fonts/AtkinsonHyperlegibleNext-{n}.woff2"
        text_module(rel, base64.b64encode((VIEWER / rel).read_bytes()).decode())
    text_module("default-fonts", names)
    return sum(1 for p in out.rglob("*") if p.is_file())


def self_test():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "pkg"
        build(out, "9.9.9-test.0")
        pkg = json.loads((out / "package.json").read_text(encoding="utf-8"))
        assert pkg["version"] == "9.9.9-test.0" and pkg["repository"]["url"].endswith("avagahana.git")
        assert not (out / "test").exists() and (out / "artifact.js").is_file() and (out / "LICENSE").is_file()
        for name in TEXT_FILES:
            assert (out / "text" / f"{name}.js").is_file(), name
        svgs = list((VIEWER / "vendor").rglob("*.svg"))
        assert all((out / "text" / f"{s.relative_to(VIEWER).as_posix()}.js").is_file() for s in svgs)
        assert "<" not in (out / "text/mark.svg.js").read_text(encoding="utf-8")
        for name in ("README.md", "latest.js"):
            text = (out / name).read_text(encoding="utf-8")
            assert "{{version}}" not in text and "9.9.9-test.0" in text, name
        try:
            build(out, "9.9.9")
            raise AssertionError("a non-empty folder must be refused")
        except ValueError:
            pass
    print("build_npm: OK")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--version", help="default: the plugin's version")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        self_test()
        return 0
    if not args.out:
        print("STATUS=failed ERROR=--out is required")
        return 1
    version = args.version or plugin_version()
    if not VERSION_RE.fullmatch(version):
        print(f"STATUS=failed ERROR=version {version} is not X.Y.Z or X.Y.Z-pre")
        return 1
    out = Path(args.out).expanduser().resolve()
    try:
        files = build(out, version)
    except (OSError, ValueError) as exc:
        print(f"STATUS=failed ERROR={exc}")
        return 1
    print(f"STATUS=built DIR={out} VERSION={version} FILES={files}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
