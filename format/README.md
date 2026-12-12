# format

The map format and its checker. Spec: [`docs/map-format.md`](../docs/map-format.md).
Runs without a server or browser (Python 3.9+, standard library). Keep the bundled
`map-viewer/` icon catalogs and assets alongside it: distributing `format/` alone
is not sufficient.

```
python3 format/check_map.py <map.md> [<map.md> ...]
```

`check_map.py` is the command; the readers it uses sit beside it: `check_common.py`
(problems and labels), `check_state.py` (state diagrams, their paths), `check_er.py`
(ER diagrams) and `check_scenarios.py` (`## Scenarios:` sections).

Prints `OK`, or one line per problem (`file:line: problem`), and exits 1 on any. Strict:
every Mermaid block must be valid Mermaid for its type, every extension section valid,
and every reference must resolve (node and arrow ids, icon codes, diagram anchors, maps
that relations link to). Valid Mermaid that the viewer ignores is a warning
(`file:line: warning: ...`): `style`, `linkStyle`, `click` callbacks and other links,
an arrow's `id@{ ... }` settings, a mind map node with no id. The map still passes.
Run it on a map before showing it.

ER-attached `## Query:` sections fail with `query-legacy-format`, whose message gives
the flowchart/shared-schema migration recipe. SQL the reader does not explain yet is the
warning `query-unsupported`: the map passes, and the SQL stays readable in the viewer.
`check_query.py` mirrors `map-viewer/query/sql.js`; `scripts/test_query.py` and
`map-viewer/test/query.js` hold both to the same fixtures in `map-viewer/test/fixtures/`.

Every problem has a code in `problems.json`, with its level (an error fails, a warning
passes) and who reports it: `both`, `checker` (Mermaid validity the viewer draws anyway,
or another file) or `viewer`. The viewer reports the same codes as `map-<code>`.

`samples/` holds one small map per code (and a few clean ones, `good-*.md`). Its first
line names the codes it expects: `<!-- expect: note-unknown-id -->`.
`scripts/check_samples.py` (run by `scripts/check.sh`) holds the checker to them and the
browser tests hold the viewer: each reports exactly the expected codes on its side,
nothing outside the list, and every code has a sample. A new rule on either side needs a
code here and a sample, or the checks fail.

## Themes

`theme-slots.json`: every slot of a theme appearance, what it means and where the
viewer uses it, and which theme checks the viewer and `relay-server/themes.py check`
share (`checks.both`) or only the tool makes (`checks.checker`). `theme-samples/` holds
one sample theme per shared problem (and clean ones); each names the codes it expects.
`scripts/check_samples.py` holds `themes.py` to them and the browser tests hold the
viewer.

`style-samples.json` tests the targeted CSS, colour and shadow grammars in Python
and JavaScript. The shared policy is `map-viewer/themes/style-policy.js`, a
JSON-compatible module Python reads as data. Full rules: [Theme styling](../docs/theme-styling.md).

## Evidence drift (on request)

```
python3 format/check_drift.py <map.md> [--repo alias=path ...] [--against <ref>] [--all-revisions] [--json]
```

Lists the Evidence citations whose code changed since their pinned commit, in a local Git
checkout given per repository alias (the current folder for a map with one Git
repository): `evidence-lines-changed`, `evidence-lines-moved` (with the new range),
`evidence-file-changed`, `evidence-file-moved`, `evidence-file-gone`,
`evidence-commit-missing` (a shallow clone). Whitespace is ignored. Only the newest revision
of each repository is checked unless `--all-revisions`; a repository with no checkout is
listed as not checked. A `Version control: none` repository given with `--repo` is checked
by each citation's SHA-256.

It is not part of checking a map: `check_map.py` and the viewer never run it, and its codes
are not in `problems.json`. An agent runs it when asked to re-check a kept map
(`skills/illuminate-concept/references/evidence.md`). It writes nothing, never fetches,
reads only committed code, and runs git with external diff, textconv and fsmonitor off.
Exits 0 whatever it finds, 2 when it cannot run. Tests: `scripts/test_drift.py`.
