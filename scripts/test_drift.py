#!/usr/bin/env python3
"""Hold format/check_drift.py to WO-72's cases on the eval shop repository. Exits 1 on any miss.

    python3 scripts/test_drift.py

Builds evals/_fixtures/shop-repo.sh in a temporary folder (its commit ids change every run,
so the maps here are written after it is built), adds a branch with a moved, a renamed, a
deleted and a reformatted file, and checks each kind of drift, the skipped Before revision,
an unchecked repository, a folder with no Git, a shallow clone, and that a checkout's own
diff and fsmonitor programs never run. Needs bash and git. Python standard library only.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "format"))
import check_drift  # noqa: E402

failures = []


def expect(name, ok, detail=""):
    if not ok:
        failures.append(f"{name}: {detail}")


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE).stdout.decode().strip()


def find_bash():
    """Git's bash. On Windows a bare "bash" starts System32's WSL launcher (searched before
    PATH); PATH order (shutil.which) finds Git for Windows' bash, else it sits beside git."""
    found = shutil.which("bash")
    if os.name != "nt":
        return found or "bash"
    if found and "system32" not in found.lower():
        return found
    git_exe = shutil.which("git")
    if git_exe:
        top = Path(git_exe).resolve().parent.parent     # <Git>/cmd/git.exe or <Git>/bin/git.exe
        for b in (top / "bin" / "bash.exe", top / "usr" / "bin" / "bash.exe"):
            if b.is_file():
                return str(b)
    raise RuntimeError("no Git bash found for the shop fixture")


def write_map(path, revisions, notes, extra_sources=""):
    """revisions: {alias: commit}; notes: [(id, revision alias, file, lines or None, sha or None)]."""
    out = ["<!-- Avagahana map -->", "# Shop drift", "", "## Details", ""]
    for nid, rev, file, lines, sha in notes:
        out += [f'### <a id="{nid}"></a>{nid}', "", "Text.", "", "#### Evidence", "",
                f"- Source: [Shop](#{rev if rev.startswith('repository-') else 'revision-' + rev})",
                f"  - File: {file}"]
        if lines:
            out.append(f"  - Lines: {lines}")
        if sha:
            out.append(f"  - SHA-256: {sha}")
        out += ["  - Supports: A claim.", ""]
    out += ["## Sources", "", "### Repository: shop", "", "- Name: Shop", ""]
    for alias, commit in revisions.items():
        out += [f"#### Revision: {alias}", "", f"- Commit: {commit}", ""]
    out.append(extra_sources)
    path.write_text("\n".join(out), encoding="utf-8")
    return path


def codes(report):
    return sorted((f["id"], f["code"]) for f in report["findings"])


def main():
    tmp = Path(tempfile.mkdtemp(prefix="drift-"))
    try:
        run(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if failures:
        print("test_drift: FAILED")
        for f in failures:
            print("  " + f)
        return 1
    print("test_drift: OK")
    return 0


def run(tmp):
    built = subprocess.run([find_bash(), str(ROOT / "evals" / "_fixtures" / "shop-repo.sh"), "repo"], cwd=tmp,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if built.returncode:
        raise RuntimeError("the shop fixture failed:\n" + built.stdout.decode("utf-8", "replace"))
    shop = tmp / "shop"
    v10, main_c = git(shop, "rev-parse", "v1.0^{commit}"), git(shop, "rev-parse", "main")

    # 1. orders/ lines at v1.0 against main: exactly one lines-changed; untouched file: nothing
    m = write_map(tmp / "v10.md", {"release": v10}, [
        ("charging", "release", "orders/api.py", "10-15", None),
        ("store", "release", "db/store.py", "1-3", None)])
    r = check_drift.check(m, {"shop": str(shop)}, against="main")
    expect("v1.0 against main", codes(r) == [("charging", "evidence-lines-changed")], codes(r))
    expect("v1.0 counts", r["checked"] == 2, r["checked"])

    # a branch off main: lines moved, rename, delete, whitespace, a changed line
    git(shop, "checkout", "-q", "-b", "drift", "main")
    store = shop / "db" / "store.py"
    store.write_bytes(b'"""Postgres."""\nimport os\n\n' + store.read_bytes())
    (shop / "requirements.txt").write_bytes(b"stripe   \n")
    git(shop, "mv", "payments/service.py", "payments/charges.py")
    git(shop, "rm", "-q", "README.md")
    api = shop / "orders" / "api.py"
    api.write_bytes(api.read_bytes().replace(b"charge(order.id, card, order.total)",
                                          b"charge(order.id, card, order.total, retries=2)"))
    git(shop, "add", "-A")
    git(shop, "commit", "-qm", "drift")
    api_sha = hashlib.sha256(subprocess.run(["git", "show", f"{main_c}:orders/api.py"], cwd=shop,
                                            check=True, stdout=subprocess.PIPE).stdout).hexdigest()

    notes = [
        ("moved", "now", "db/store.py", "2-3", None),              # 3 lines inserted above
        ("ws", "now", "requirements.txt", None, None),             # whitespace only
        ("renamed", "now", "payments/service.py", "4-8", None),    # renamed, same code
        ("gone", "now", "README.md", "1", None),                   # deleted
        ("create", "now", "orders/api.py", "5-8", None),           # line 7 changed
        ("header", "now", "orders/api.py", "1-2", None),           # above the change
        ("hashed", "now", "orders/api.py", None, api_sha),         # SHA-256 only, file changed
        ("before", "release", "orders/api.py", "10-15", None),     # on the Before revision
    ]
    m = write_map(tmp / "drift.md", {"release": v10, "now": main_c}, notes)
    r = check_drift.check(m, {"shop": str(shop)})
    want = [("create", "evidence-lines-changed"), ("gone", "evidence-file-gone"),
            ("hashed", "evidence-file-changed"), ("moved", "evidence-lines-moved"),
            ("renamed", "evidence-file-moved")]
    expect("drift kinds", codes(r) == want, codes(r))
    found = {f["id"]: f for f in r["findings"]}
    expect("moved range", found.get("moved", {}).get("new_lines") == "5-6", found.get("moved"))
    expect("renamed path", found.get("renamed", {}).get("new_file") == "payments/charges.py", found.get("renamed"))
    expect("Before skipped", any("release" in n and "skipped" in n for n in r["notes"]), r["notes"])
    expect("line numbers", found.get("create", {}).get("line", 0) > 0, found.get("create"))

    r = check_drift.check(m, {"shop": str(shop)}, all_revisions=True)
    expect("--all-revisions", ("before", "evidence-lines-changed") in codes(r), codes(r))

    # the current folder is the default checkout for a one-repository map
    r = check_drift.check(m, {}, cwd=str(shop))
    expect("current folder", codes(r) == want, codes(r))

    # a repository with no checkout is listed, never passed
    handbook = "\n".join(["### Repository: handbook", "", "- Name: Handbook", "",
                          "#### Revision: hb", "", f"- Commit: {'a' * 40}", ""])
    m2 = write_map(tmp / "two.md", {"now": main_c}, [("moved", "now", "db/store.py", "2-3", None),
                                                     ("doc", "hb", "guide.md", "1", None)], handbook)
    r = check_drift.check(m2, {"shop": str(shop)})
    expect("unchecked repository", any("handbook" in n and "not checked" in n for n in r["notes"]), r["notes"])
    r = check_drift.check(m2, {}, cwd=str(shop))   # two repositories: no default
    expect("no default with two repositories", r["checked"] == 0 and len(r["notes"]) == 2, r)

    # a folder with no Git: SHA-256 decides
    folder = tmp / "docs"
    folder.mkdir()
    (folder / "same.md").write_bytes(b"same\n")
    (folder / "edited.md").write_bytes(b"edited now\n")
    digest = lambda t: hashlib.sha256(t.encode()).hexdigest()  # noqa: E731
    plain = ["<!-- Avagahana map -->", "# Docs", "", "## Details", ""]
    for nid, file, sha in [("same", "same.md", digest("same\n")), ("edited", "edited.md", digest("edited\n")),
                           ("nohash", "same.md", None)]:
        plain += [f'### <a id="{nid}"></a>{nid}', "", "#### Evidence", "", "- Source: [Docs](#repository-docs)",
                  f"  - File: {file}"] + ([f"  - SHA-256: {sha}"] if sha else []) + ["  - Supports: A claim.", ""]
    plain += ["## Sources", "", "### Repository: docs", "", "- Name: Docs", "- Version control: none", ""]
    (tmp / "docs.md").write_text("\n".join(plain), encoding="utf-8")
    r = check_drift.check(tmp / "docs.md", {"docs": str(folder)})
    expect("no-Git folder", codes(r) == [("edited", "evidence-file-changed")], codes(r))
    expect("no-Git unhashed listed", any("without a SHA-256" in n for n in r["notes"]), r["notes"])

    # a shallow clone: one commit-missing per revision, with the hint
    shallow = tmp / "shallow"
    subprocess.run(["git", "clone", "-q", "--depth", "1", "--branch", "drift", (shop.as_uri()), str(shallow)],
                   check=True, stderr=subprocess.DEVNULL)
    r = check_drift.check(m, {"shop": str(shallow)})
    miss = [f for f in r["findings"] if f["code"] == "evidence-commit-missing"]
    expect("shallow clone", len(miss) == 2 and len(r["findings"]) == 2, codes(r))
    expect("shallow hint", all("fetch --unshallow" in f["message"] for f in miss), miss)

    # a checkout's own diff, textconv and fsmonitor programs never run
    marker = tmp / "MARKER"
    hook = tmp / "mark.py"
    hook.write_text(f"open({str(marker)!r}, 'a').write('ran')\n", encoding="utf-8")
    prog = f'"{Path(sys.executable).as_posix()}" "{hook.as_posix()}"'
    for key, value in [("diff.external", prog), ("diff.evil.textconv", prog),
                       ("diff.evil.command", prog), ("core.fsmonitor", prog)]:
        git(shop, "config", key, value)
    (shop / ".git" / "info" / "attributes").write_text("* diff=evil\n", encoding="utf-8")
    subprocess.run(["git", "diff", "HEAD~1", "HEAD"], cwd=shop, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL)
    expect("marker set-up runs", marker.exists(), "the planted program did not run under plain git diff")
    if marker.exists():
        marker.unlink()
    r = check_drift.check(m, {"shop": str(shop)})
    expect("planted programs", not marker.exists(), "a checkout's diff/textconv/fsmonitor program ran")
    expect("planted programs still report", codes(r) == want, codes(r))

    # the command: exit 0 with drift, its line form; 2 when it cannot run
    cli = subprocess.run([sys.executable, str(ROOT / "format" / "check_drift.py"), str(m), "--repo",
                          f"shop={shop}"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out = cli.stdout.decode()
    expect("exit 0 with drift", cli.returncode == 0, cli.returncode)
    expect("line form", "drift.md:" in out and "drift [evidence-lines-moved] moved:" in out, out)
    js = subprocess.run([sys.executable, str(ROOT / "format" / "check_drift.py"), str(m), "--json", "--repo",
                         f"shop={shop}"], stdout=subprocess.PIPE)
    expect("--json", len(json.loads(js.stdout)["findings"]) == 5, js.stdout[:200])
    for bad in (["--repo", "nope=" + str(shop)], ["--against", "-x"], ["--against", "no-such-ref", "--repo", f"shop={shop}"]):
        p = subprocess.run([sys.executable, str(ROOT / "format" / "check_drift.py"), str(m), *bad],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        expect("cannot run " + " ".join(bad[:2]), p.returncode == 2, p.returncode)

    # following a cited range through hunks (old start, old count, new start, new count)
    f = check_drift.follow
    for name, hunks, cited, want_f in [
        ("insert above", [(2, 0, 3, 3)], (10, 12), ("moved", (13, 15))),
        ("delete above", [(2, 2, 1, 0)], (10, 12), ("moved", (8, 10))),
        ("insert inside", [(10, 0, 11, 1)], (10, 12), ("changed", None)),
        ("insert after the last line", [(12, 0, 13, 1)], (10, 12), ("same", None)),
        ("change overlapping", [(9, 2, 9, 2)], (10, 12), ("changed", None)),
        ("change below", [(13, 1, 13, 4)], (10, 12), ("same", None)),
        ("above cancels out", [(1, 1, 1, 0), (3, 0, 3, 1)], (10, 12), ("same", None)),
    ]:
        expect("follow: " + name, f(hunks, cited) == want_f, f(hunks, cited))

    # the script stays offline and shell-free
    src = (ROOT / "format" / "check_drift.py").read_text(encoding="utf-8")
    for word in ("shell=True", "'fetch'", "'clone'", "'pull'", "ls-remote", "urllib", "socket"):
        expect("source has no " + word, word not in src)


if __name__ == "__main__":
    sys.exit(main())
