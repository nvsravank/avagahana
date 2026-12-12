#!/usr/bin/env python3
"""check_drift.py: which of a map's Evidence citations no longer point at the same code.

    python3 format/check_drift.py <map.md> [--repo alias=path ...] [--against <ref>]
                                  [--all-revisions] [--json]

Run by an agent when a person asks to refresh or re-check a map; never part of opening a
map (check_map.py and the viewer do not run it). Each Evidence reference with a File is
compared, in a local checkout, from its revision's pinned Commit to HEAD (or --against):

    evidence-lines-changed   the cited lines' code changed
    evidence-lines-moved     the same code is now at other lines (the new range is given)
    evidence-file-changed    a citation with no Lines: the file changed
    evidence-file-moved      the file was renamed (the line check then follows it)
    evidence-file-gone       the file was deleted
    evidence-commit-missing  the pinned commit is not in the checkout (a shallow clone?)

Whitespace is ignored. A clean run does not prove a claim: it can rest on code it does not
cite. Only the newest revision of each repository is checked unless --all-revisions (a
revision that is an ancestor of another in the map, a deliberate Before, is skipped).
A repository with no checkout is listed as not checked. A `Version control: none`
repository given with --repo is checked by each citation's SHA-256.

Reads the map and the checkout; writes nothing, never fetches, never reads uncommitted
files. Git runs with external diff, textconv and fsmonitor off, so a checkout's own
config cannot run a program. Exits 0 whatever it finds; 2 when it cannot run.
Python 3.9+ standard library only.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_options import mask_fences  # noqa: E402

CODES = ("evidence-lines-changed", "evidence-lines-moved", "evidence-file-changed",
         "evidence-file-moved", "evidence-file-gone", "evidence-commit-missing")
HEX = re.compile(r"(?:[a-f0-9]{40}|[a-f0-9]{64})", re.I)


class CannotRun(Exception):
    pass


# ---- the map: Sources and Evidence (the same reading as check_provenance.py) ----

def read_map(text):
    """(repositories, citations). A repository: {id, name, vcs, line, revisions: [{id, commit, line}]}.
    A citation: {line, owner, source, file, lines, sha}."""
    src = mask_fences(text.replace("\r\n", "\n").replace("\r", "\n"))

    def line_at(offset):
        return src.count("\n", 0, offset) + 1

    repos, refs, repo, revision = [], {}, None, None
    for block in re.finditer(r'^##\s+Sources\s*\n([\s\S]*?)(?=^##\s|\Z)', src, re.M | re.I):
        for i, line in enumerate(block.group(1).split('\n')):
            ln = line_at(block.start(1)) + i
            h = re.fullmatch(r'(###|####)\s+(Repository|Revision):\s*(.*?)\s*', line, re.I)
            if h:
                kind, key = h.group(2).lower(), h.group(3)
                if kind == 'repository':
                    repo, revision = {'id': key, 'name': key, 'vcs': 'git', 'line': ln, 'revisions': []}, None
                    repos.append(repo)
                    refs['repository-' + key] = (repo, None)
                elif repo is not None:
                    revision = {'id': key, 'commit': '', 'line': ln}
                    repo['revisions'].append(revision)
                    refs['revision-' + key] = (repo, revision)
                continue
            f = re.fullmatch(r'\s*[-*]\s+(Name|Version control|Commit):\s*(.*?)\s*', line, re.I)
            if f and repo is not None:
                key, value = f.group(1).lower(), f.group(2).strip('`')
                if key == 'name':
                    repo['name'] = value
                elif key == 'version control':
                    repo['vcs'] = value.lower()
                elif revision is not None:
                    revision['commit'] = value.lower()
    citations = []
    for details in re.finditer(r'^##\s+(?:Details|Notes)\s*\n([\s\S]*?)(?=^##\s|\Z)', src, re.M | re.I):
        for note in re.finditer(r'^###\s+(.*)\n([\s\S]*?)(?=^###\s|\Z)', details.group(1), re.M):
            head = note.group(1)
            a = re.search(r'<a\s+id="([^"]+)"\s*>\s*</a>', head)
            owner = a.group(1) if a else head.strip()
            for sec in re.finditer(r'^####\s+Evidence\s*\n([\s\S]*?)(?=^#{1,4}\s|\Z)', note.group(2), re.M | re.I):
                base = details.start(1) + note.start(2) + sec.start(1)
                ref = None
                for i, line in enumerate(sec.group(1).split('\n')):
                    s = re.fullmatch(r'[-*]\s+Source:\s*\[[^\]]+\]\(#((?:repository|revision)-[a-z][a-z0-9-]*)\)\s*', line, re.I)
                    if s:
                        ref = {'line': line_at(base) + i, 'owner': owner, 'source': s.group(1).lower()}
                        citations.append(ref)
                        continue
                    f = re.fullmatch(r'\s+[-*]\s+(File|Lines|SHA-256):\s*(.*?)\s*', line, re.I)
                    if f and ref is not None:
                        key = {'file': 'file', 'lines': 'lines', 'sha-256': 'sha'}[f.group(1).lower()]
                        ref[key] = f.group(2).strip('`')
    return repos, refs, citations


def safe_relative(file):
    """A relative slash path with no traversal, as the checker requires."""
    return bool(file) and not re.match(r'^[\\/]|^[a-z]:', file, re.I) \
        and not any(p in ('..', '', '.') for p in re.split(r'[\\/]', file)) \
        and not re.search(r'[\x00-\x1f]', file)


def parse_lines(value):
    m = re.fullmatch(r'(\d+)(?:-(\d+))?', value or '')
    if not m:
        return None
    a, b = int(m.group(1)), int(m.group(2) or m.group(1))
    return (a, b) if 1 <= a <= b else None


def show_lines(r):
    return str(r[0]) if r[0] == r[1] else f"{r[0]}-{r[1]}"


# ---- git, locked down ----

class Git:
    """One checkout. Every call is an argument list; nothing a checkout's config names runs."""

    def __init__(self, path):
        self.path = str(Path(path).resolve())
        self.env = {k: v for k, v in os.environ.items()
                    if not k.startswith('GIT_') or k in ('GIT_EXEC_PATH',)}
        self.env.update(GIT_TERMINAL_PROMPT='0', GIT_OPTIONAL_LOCKS='0', GIT_NO_LAZY_FETCH='1',
                        GIT_CONFIG_NOSYSTEM='1', LC_ALL='C')
        self._names, self._diffs = {}, {}

    def call(self, *args):
        """(exit code, stdout) of one git command in this checkout."""
        cmd = ['git', '--no-pager', '-c', 'core.fsmonitor=false', '-C', self.path] + list(args)
        try:
            p = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, env=self.env, timeout=120)
        except FileNotFoundError:
            raise CannotRun("git is not on PATH")
        except subprocess.TimeoutExpired:
            raise CannotRun("git took over 120 s in " + self.path)
        return p.returncode, p.stdout

    def run(self, *args, ok=(0,)):
        code, out = self.call(*args)
        return out if code in ok else None

    def is_checkout(self):
        out = self.run('rev-parse', '--is-inside-work-tree')
        return out is not None and out.strip() == b'true'

    def commit(self, ref):
        """A full commit id for a ref, or None."""
        if ref.startswith('-'):
            return None
        out = self.run('rev-parse', '--verify', '--quiet', '--end-of-options', ref + '^{commit}')
        return out.decode().strip() if out else None

    def has(self, commit):
        return HEX.fullmatch(commit or '') is not None \
            and self.run('cat-file', '-e', commit + '^{commit}') is not None

    def ancestor(self, a, b):
        """Whether commit a is an earlier commit in b's history."""
        return a != b and self.call('merge-base', '--is-ancestor', a, b)[0] == 0

    def names(self, old, new):
        """{old path: (status letter, new path)} between two commits, renames found (-M)."""
        key = (old, new)
        if key not in self._names:
            out = self.run('diff', '--no-ext-diff', '--no-textconv', '-M', '--name-status', '-z',
                           old, new) or b''
            parts, result, i = out.split(b'\0'), {}, 0
            while i < len(parts) and parts[i]:
                status = parts[i].decode()[0]
                if status in 'RC':
                    result[parts[i + 1].decode('utf-8', 'surrogateescape')] = (
                        status, parts[i + 2].decode('utf-8', 'surrogateescape'))
                    i += 3
                else:
                    result[parts[i + 1].decode('utf-8', 'surrogateescape')] = (status, None)
                    i += 2
            self._names[key] = result
        return self._names[key]

    def hunks(self, old, path, new, new_path):
        """[(old start, old count, new start, new count)] for one file, whitespace ignored."""
        key = (old, path, new, new_path)
        if key not in self._diffs:
            out = self.run('diff', '--no-ext-diff', '--no-textconv', '--no-color', '-w',
                           '--unified=0', f'{old}:{path}', f'{new}:{new_path}', ok=(0, 1)) or b''
            found = []
            for m in re.finditer(rb'^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@', out, re.M):
                found.append((int(m[1]), int(m[2] if m[2] is not None else 1),
                              int(m[3]), int(m[4] if m[4] is not None else 1)))
            self._diffs[key] = found
        return self._diffs[key]


def follow(hunks, cited):
    """('changed', None), ('moved', new range) or ('same', None) for a cited range."""
    s, e = cited
    shift = 0
    for a, b, _c, d in hunks:
        if b == 0:              # lines inserted after old line a
            if s <= a < e:
                return 'changed', None
            if a < s:
                shift += d
        else:                   # old lines a .. a+b-1 replaced by d lines
            if a <= e and a + b - 1 >= s:
                return 'changed', None
            if a + b - 1 < s:
                shift += d - b
    return ('moved', (s + shift, e + shift)) if shift else ('same', None)


# ---- the check ----

def check(map_path, repo_paths, against='HEAD', all_revisions=False, cwd=None):
    text = Path(map_path).read_text(encoding='utf-8')
    repos, refs, citations = read_map(text)
    findings, notes, checked = [], [], 0
    by_repo = {}
    for c in citations:
        if c.get('file'):
            entry = refs.get(c['source'])
            by_repo.setdefault(entry[0]['id'] if entry else None, []).append(c)

    git_repos = [r for r in repos if r['vcs'] == 'git']
    for alias in repo_paths:
        if not any(r['id'] == alias for r in repos):
            raise CannotRun(f"--repo {alias}: the map has no repository with that alias "
                            f"(it has: {', '.join(r['id'] for r in repos) or 'none'})")
    paths = dict(repo_paths)
    if not paths and len(git_repos) == 1 and cwd is not None and Git(cwd).is_checkout():
        paths[git_repos[0]['id']] = cwd

    def add(c, code, msg, **extra):
        findings.append(dict(line=c['line'], code=code, id=c['owner'], file=c['file'],
                             lines=c.get('lines') or None, message=msg, **extra))

    for r in repos:
        cites = by_repo.get(r['id'], [])
        if not cites:
            continue
        if r['id'] not in paths:
            notes.append(f"repository {r['id']} has no checkout (--repo {r['id']}=<path>); "
                         f"{len(cites)} citation{'s' * (len(cites) != 1)} not checked")
            continue
        root = Path(paths[r['id']])
        if r['vcs'] == 'none':
            checked += check_folder(r, root, cites, add, notes)
            continue
        if r['vcs'] != 'git':
            notes.append(f"repository {r['id']}: version control {r['vcs']} is not checked; "
                         f"{len(cites)} citations not checked")
            continue
        git = Git(root)
        if not git.is_checkout():
            raise CannotRun(f"--repo {r['id']}: {root} is not a git checkout")
        target = git.commit(against)
        if target is None:
            raise CannotRun(f"--against {against}: not a commit in {root}")
        present, missing = [], []
        for rev in r['revisions']:
            (present if git.has(rev['commit']) else missing).append(rev)
        for rev in missing:
            n = sum(1 for c in cites if c['source'] == 'revision-' + rev['id'])
            findings.append(dict(line=rev['line'], code='evidence-commit-missing', id=rev['id'],
                                 file=None, lines=None,
                                 message=f"revision {rev['id']}: commit {rev['commit'][:7] or '(none)'} is not in "
                                         f"{root}; {n} citation{'s' * (n != 1)} not checked (a shallow clone "
                                         f"needs its history: git fetch --unshallow)"))
        skip = set()
        if not all_revisions:
            for rev in present:
                if any(git.ancestor(rev['commit'], o['commit']) for o in present if o is not rev):
                    skip.add(rev['id'])
        if skip:
            notes.append(f"repository {r['id']}: earlier revision{'s' * (len(skip) != 1)} "
                         f"{', '.join(sorted(skip))} skipped (--all-revisions checks them)")
        live = {rev['id']: rev for rev in present if rev['id'] not in skip}
        for c in cites:
            rev_id = c['source'][len('revision-'):] if c['source'].startswith('revision-') else None
            if rev_id not in live:
                continue
            if not safe_relative(c['file']):
                notes.append(f"line {c['line']}: File {c['file']!r} is not a relative path; not checked")
                continue
            checked += 1
            check_citation(git, live[rev_id]['commit'], target, c, add)
    for c in by_repo.get(None, []):
        notes.append(f"line {c['line']}: Source #{c['source']} names no repository or revision; not checked")
    return dict(map=str(map_path), against=against, checked=checked, findings=findings, notes=notes)


def check_citation(git, commit, target, c, add):
    short = commit[:7]
    path = c['file'].replace('\\', '/')
    status, new_path = git.names(commit, target).get(path, (None, None))
    if status == 'D':
        add(c, 'evidence-file-gone', f"{path} was deleted since {short}; the claim may need re-checking")
        return
    if status == 'R':
        add(c, 'evidence-file-moved', f"{path} is now {new_path}", new_file=new_path)
    else:
        new_path = path
    if status is None:
        return                  # unchanged (or never existed at that commit: the checker's concern)
    cited = parse_lines(c.get('lines'))
    hunks = git.hunks(commit, path, target, new_path)
    if cited is None:
        if hunks:
            add(c, 'evidence-file-changed',
                f"{path}: the file changed since {short}; the claim may need re-checking")
        return
    kind, moved = follow(hunks, cited)
    if kind == 'changed':
        add(c, 'evidence-lines-changed',
            f"{new_path} {show_lines(cited)}: the cited code changed since {short}; the claim may need re-checking")
    elif kind == 'moved':
        add(c, 'evidence-lines-moved',
            f"{new_path} {show_lines(cited)} is now {show_lines(moved)} (same code)", new_lines=show_lines(moved))


def check_folder(r, root, cites, add, notes):
    """A Version control: none repository: compare each citation's SHA-256 with the file now."""
    checked = unhashed = 0
    base = root.resolve()
    for c in cites:
        if not c.get('sha') or not safe_relative(c['file']):
            unhashed += 1
            continue
        f = (base / c['file'].replace('\\', '/')).resolve()
        try:
            f.relative_to(base)
        except ValueError:
            unhashed += 1
            continue
        checked += 1
        if not f.is_file():
            add(c, 'evidence-file-gone', f"{c['file']} is no longer in {root}; the claim may need re-checking")
        elif hashlib.sha256(f.read_bytes()).hexdigest() != c['sha'].lower():
            add(c, 'evidence-file-changed',
                f"{c['file']}: the file's SHA-256 no longer matches; the claim may need re-checking")
    if unhashed:
        notes.append(f"repository {r['id']} has no Git history; {unhashed} citation{'s' * (unhashed != 1)} "
                     f"without a SHA-256 not checked")
    return checked


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('map')
    ap.add_argument('--repo', action='append', default=[], metavar='ALIAS=PATH',
                    help="a local checkout for the map's repository ALIAS (repeat per repository)")
    ap.add_argument('--against', default='HEAD', metavar='REF',
                    help='compare with this branch, tag or commit (default HEAD)')
    ap.add_argument('--all-revisions', action='store_true',
                    help='also check revisions that are ancestors of another in the map')
    ap.add_argument('--json', action='store_true', help='print the report as JSON')
    a = ap.parse_args(argv)
    paths = {}
    for spec in a.repo:
        alias, sep, path = spec.partition('=')
        if not sep or not alias or not path:
            ap.error(f'--repo {spec}: expected ALIAS=PATH')
        paths[alias.strip()] = path
    if a.against.startswith('-'):
        ap.error('--against must name a ref')
    try:
        report = check(a.map, paths, a.against, a.all_revisions, cwd=os.getcwd())
    except (CannotRun, OSError, UnicodeDecodeError) as e:
        print(f"ERROR={e}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(report, indent=2))
        return 0
    name = Path(a.map).name
    for f in report['findings']:
        print(f"{name}:{f['line']}: drift [{f['code']}] {f['id']}: {f['message']}")
    for n in report['notes']:
        print(f"{name}: note: {n}")
    print(f"{name}: {report['checked']} citation{'s' * (report['checked'] != 1)} checked against "
          f"{report['against']}, {len(report['findings'])} drift")
    return 0


if __name__ == '__main__':
    sys.exit(main())
