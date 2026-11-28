#!/usr/bin/env python3
"""Hold the map checker and the viewer to the same rules on many maps (WO-70).

    python3 scripts/differential.py            # the small run (scripts/validate.sh)
    python3 scripts/differential.py --full     # every variant (/end-session, on demand)

The checker is strict and the viewer forgiving: no map the checker passes may come out
broken in the viewer. The corpus is the repo's own maps (examples/maps/ and
format/samples/good-*) and variants made from them by small edits (ids swapped,
heading case and spaces, a line dropped or doubled, a section doubled), from a fixed
seed (one stream per map, so editing one map leaves the rest alone) so a run is
repeatable. Each file goes through format/check_map.py's check() here
and through the viewer in headless Chrome (map-viewer/test/differential.html: the real
parseMap, and every walkthrough stop opened through the public state API).

A hit, which fails the run: the checker passes the file (no error) while the viewer
throws, has a stop that does not open, or reports a problem code the checker did not
(codes whose side is "viewer" in format/problems.json are excused). Each hit names the
file, the edit and both sides' messages.

The other direction is allowed (the viewer may be more lenient): every file the checker
fails while the viewer reports fewer of its codes is listed, never failed.

Python standard library only; needs Chrome, Chromium or Edge, as browser_tests.py does.
"""
import argparse
import functools
import hashlib
import json
import random
import re
import shutil
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "format"))
import check_map  # noqa: E402
from browser_connection import browser_profile  # noqa: E402
from browser_tests import BrowserServer, Quiet, chrome_pipe, find_browser  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SEED = 70
SMALL = 1000       # variants in the small run, drawn with the seed from all of them
BATCH = 400        # files per page load
HANG = 60          # seconds on one map before the viewer counts as hung
PAGE = "map-viewer/test/differential.html"
PROBLEMS = json.loads((ROOT / "format" / "problems.json").read_text(encoding="utf-8"))["problems"]
EXCUSED = {code for code, p in PROBLEMS.items() if p.get("side") == "viewer"}
OPTIONS = ("Notes", "Spotlight", "Point to", "Diagram", "Layout", "Label", "Title")


def bases():
    """The repo's own maps, by path relative to the repo."""
    files = sorted((ROOT / "examples" / "maps").rglob("*.md")) + sorted((ROOT / "format" / "samples").glob("good-*.md"))
    return [p.relative_to(ROOT).as_posix() for p in files]


def ids_of(text):
    """Names an edit may swap in: node ids, anchors, arrow ids, bare id lines."""
    found = set(re.findall(r"(?m)^\s*(?:subgraph\s+)?([A-Za-z_]\w*)\s*[\[\(\{>]", text))
    found |= set(re.findall(r'<a id="([^"]+)"', text))
    found |= set(re.findall(r"\b(e\d+)@", text))
    found |= set(re.findall(r"(?m)^\s*([A-Za-z_]\w*)\s*$", text))
    return sorted(found)


def variants(text, rng):
    """(edit, text) pairs: one small edit each, as WO-67's audit made them."""
    lines = text.split("\n")
    ids = ids_of(text)
    out = []

    def put(i, new, kind):   # line i replaced by new (a list of lines)
        out.append((kind, "\n".join(lines[:i] + new + lines[i + 1:])))
    block, section = False, ""
    for i, line in enumerate(lines):
        if line.startswith("```"):
            block = not block
            continue
        if line.startswith("## "):
            section = line[3:].split(":")[0].strip().lower()
        if block:
            tokens = [t for t in re.finditer(r"\b[A-Za-z_]\w*\b", line) if t.group() in ids]
            if tokens and rng.random() < 0.25:
                t = rng.choice(tokens)
                put(i, [line[:t.start()] + rng.choice(ids) + line[t.end():]], f"line {i + 1}: an id in the {section or 'first'} diagram swapped")
            if re.match(r"^\s+\w+\s*-", line) and rng.random() < 0.3:
                for nid in rng.sample(ids, min(3, len(ids))):
                    put(i, [re.sub(r"(\w+)\s*$", nid, line)], f"line {i + 1}: an arrow's target made {nid}")
            continue
        m = re.match(r"^- (%s): ?(.*)$" % "|".join(OPTIONS), line)
        if m:
            for nid in rng.sample(ids, min(12, len(ids))):
                put(i, [f"- {m[1]}: {nid}"], f"line {i + 1}: {m[1]} made {nid}")
            put(i, [f"- {m[1]}:"], f"line {i + 1}: {m[1]} emptied")
            put(i, [f"- {m[1].lower()}: {m[2].upper()}"], f"line {i + 1}: {m[1]} in other capitals")
        m = re.match(r"^(#{2,3}) ([A-Za-z ]+):\s*(.*)$", line)
        if m:
            for kind, new in (("its kind in lower case", f"{m[1]} {m[2].lower()}: {m[3]}"),
                              ("its name in lower case", f"{m[1]} {m[2]}: {m[3].lower()}"),
                              ("spaces round the colon", f"{m[1]} {m[2]} :  {m[3]} "),
                              ("no space after the colon", f"{m[1]} {m[2]}:{m[3]}")):
                put(i, [new], f"line {i + 1}: heading with {kind}")
            if line.startswith("### "):   # a stop (or any item) naming something the map lacks
                put(i, [f"{m[1]} {m[2]}: Nowhere in this map"], f"line {i + 1}: heading names something the map does not have")
        if line.startswith("## ") or line.startswith("### "):
            out.append((f"line {i + 1}: heading repeated at the end", "\n".join(lines + ["", line, ""])))
        if re.match(r"^\s*[-*] ", line) or re.match(r"^\s*\w[\w-]* *(-->|--|->>|:)", line):
            tokens = [t for t in re.finditer(r"\b[A-Za-z_][\w-]*\b", line) if t.group() in ids]
            for t in rng.sample(tokens, min(2, len(tokens))):
                for nid in rng.sample(ids, min(4, len(ids))):
                    put(i, [line[:t.start()] + nid + line[t.end():]], f"line {i + 1}: {t.group()} made {nid}")
            if rng.random() < 0.3:
                put(i, [line, line], f"line {i + 1}: doubled")
        if line.strip() and rng.random() < 0.15:
            put(i, [], f"line {i + 1}: dropped")
    return out


def corpus(full):
    """[{id, base, edit, rel, text}]: each base map, then its variants (all of them, or
    SMALL drawn with the seed), deduplicated by text."""
    files, every, seen = [], [], set()
    for rel in bases():
        # each map its own stream, so editing one map leaves the others' variants as they were
        rng = random.Random(f"{SEED}:{rel}")
        text = (ROOT / rel).read_text(encoding="utf-8")
        seen.add(text)
        files.append({"base": rel, "edit": "the map as it is", "rel": rel, "text": text})
        for edit, new in variants(text, rng):
            if new not in seen:
                seen.add(new)
                every.append({"base": rel, "edit": edit, "text": new})
    chosen = every if full else random.Random(SEED).sample(every, min(SMALL, len(every)))
    for k, f in enumerate(chosen):
        stem = Path(f["base"])
        f["rel"] = (stem.parent / f"{stem.stem}--v{k + 1}.md").as_posix()
        files.append(f)
    for k, f in enumerate(files):
        f["id"] = str(k)
    return files, len(every)


def checker(files, tmp):
    """check_map.check() on each file, written beside copies of the repo's maps so links
    to other maps resolve as they do in the repo."""
    for rel in bases():
        (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, tmp / rel)
    for f in files:
        path = tmp / f["rel"]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f["text"], encoding="utf-8")
        try:
            got = check_map.check(path)
        except Exception as e:  # a checker crash is a finding too
            got = [(0, "checker-crash", "error", repr(e)[:300])]
        f["errors"] = sorted({c for _, c, level, _ in got if level == "error"})
        f["codes"] = sorted({c for _, c, _, _ in got})
        f["said"] = [f"{c} (line {ln}): {msg}"[:240] for ln, c, _, msg in got][:12]


def viewer(files, browser):
    """The page's results for every file: {id: {codes, messages, dead, threw}}."""
    served = {}

    class Handler(Quiet):
        def do_GET(self):
            if self.path.startswith("/__diff/"):
                body = served.get(self.path)
                if body is None:
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            super().do_GET()

    server = BrowserServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}/"
    results = {}
    by_id = {f["id"]: f for f in files}
    try:
        with browser_profile() as profile, chrome_pipe(browser, profile) as (send, _events):
            target = send("Target.createTarget", {"url": "about:blank", "width": 1200, "height": 900, "newWindow": True})["targetId"]
            session = send("Target.attachToTarget", {"targetId": target, "flatten": True})["sessionId"]
            for start in range(0, len(files), BATCH):
                batch = files[start:start + BATCH]
                key = f"/__diff/batch-{start}.json"
                served[key] = json.dumps([{"id": f["id"], "name": Path(f["rel"]).name, "text": f["text"]} for f in batch]).encode("utf-8")
                send("Page.navigate", {"url": f"{base}{PAGE}?corpus={key}"}, session)
                end = time.time() + 600
                got = None
                at, since, got = None, time.time(), None
                while time.time() < end:
                    try:
                        got = send("Runtime.evaluate", {"expression": "window.testResults ? JSON.stringify(window.diffResults) : String(window.diffAt ?? '')", "returnByValue": True}, session, wait=60).get("result", {}).get("value")
                    except RuntimeError:
                        got = None   # the page is busy on one map: it is the one last named
                    if got and got.startswith("{"):
                        break
                    if got != at and got is not None:
                        at, since = got, time.time()
                    if time.time() - since > HANG:
                        raise RuntimeError(f"the viewer hangs on {by_id[at]['rel'] if at in by_id else 'a map'}: "
                                           f"{by_id[at]['edit'] if at in by_id else ''} (more than {HANG} s on one map)")
                    got = None
                    time.sleep(0.25)
                if not got:
                    raise RuntimeError(f"the differential page did not finish files {start + 1}-{start + len(batch)}")
                got = json.loads(got)
                if "error" in got:
                    raise RuntimeError(f"the differential page failed: {got['error']}")
                results.update(got)
                del served[key]
    finally:
        server.shutdown()
    return results


def compare(files, seen):
    """(hits, lenient): hits fail the run; lenient files are listed."""
    hits, lenient = [], []
    for f in files:
        v = seen.get(f["id"])
        if v is None:
            hits.append((f, ["the viewer page returned nothing for this file"]))
            continue
        if "checker-crash" in f["errors"]:   # the checker must report, never raise
            hits.append((f, ["the checker crashed"]))
            continue
        if f["errors"]:
            missed = [c for c in f["errors"] if c not in v["codes"]]
            if missed and not v["threw"]:
                lenient.append((f, missed))
            continue
        why = []
        if v["threw"]:
            why.append(f"viewer threw: {v['threw']}")
        why += [f"stop does not open: {d}" for d in v["dead"]]
        extra = [c for c in v["codes"] if c not in f["codes"] and c not in EXCUSED]
        if extra:
            why.append("viewer reports " + ", ".join(extra) + " (the checker does not)")
        if why:
            hits.append((f, why))
    return hits, lenient


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--full", action="store_true", help="every variant, not a seeded sample")
    ap.add_argument("--require-browser", action="store_true", help="fail if no supported browser is installed")
    args = ap.parse_args()
    browser = find_browser()
    if not browser:
        print("differential: SKIPPED (no Chrome, Chromium or Edge found; set AVAGAHANA_CHROME)")
        return 1 if args.require_browser else 0
    began = time.time()
    files, made = corpus(args.full)
    tmp = Path(tempfile.mkdtemp(prefix="avagahana-differential-"))
    try:
        checker(files, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    seen = viewer(files, browser)
    hits, lenient = compare(files, seen)
    size = "full" if args.full else "small"
    passing = sum(1 for f in files if not f["errors"])
    print(f"{'ok  ' if not hits else 'FAIL'} differential ({size}, seed {SEED}): {len(files)} maps "
          f"({len(bases())} repo maps, {len(files) - len(bases())} of {made} variants), "
          f"{passing} the checker passes, {len(hits)} hits, {time.time() - began:.0f} s")
    for f, why in hits:
        v = seen.get(f["id"], {})
        print(f"     ✗ {f['rel']}: {f['edit']} (from {f['base']})")
        for w in why:
            print(f"         {w}"[:400])
        print(f"         checker: {'; '.join(f['said']) or 'nothing'}"[:400])
        print(f"         viewer:  {'; '.join(v.get('messages', [])) or 'nothing'}"[:400])
    if lenient:
        print(f"note differential: {len(lenient)} maps the checker fails, the viewer reporting fewer of its codes (allowed):")
        for f, missed in lenient:
            print(f"     {f['rel']}: {f['edit']}: {', '.join(missed)}"[:300])
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
