# Changelog

What changed in each Avagahana version. The version is the plugin's (`version` in
`.claude-plugin/plugin.json` and `.codex-plugin/plugin.json`); each one is a git tag
`vX.Y.Z`. Changes to a contract (viewer API, map source, server HTTP API, map format) are
marked **Contract**.

## Unreleased

## 0.3.10 (2026-12-27)

- The `avagahana` npm package is published from GitHub when a release is tagged (WO-76), so
  npm shows which commit and run built each version.

## 0.3.9 (2026-12-16)

- Maps on a phone (WO-75): when the user follows the conversation on another device and asks
  to see the map, the agent sends PNGs, one per view or walk stop.
- Maps as web pages (WO-75): ask to share or publish a map, and the agent writes it as a
  page of a few KB that anyone can open without the plugin, a Claude artifact for one
  (`relay-server/cdn_page.py`). The page loads the viewer from the new `avagahana` npm
  package on jsDelivr (`scripts/build_npm.py`).
- **Contract (viewer, addition):** the package's `artifact.js` and `latest.js`, each with
  `mountMap`. A shared page follows the newest patch release of its minor version (0.3.x) by
  itself; `--pin` keeps one exact version. From this version on, a map format change that is
  not an addition is a new minor version (`docs/map-viewer-api.md`, "The npm package and
  shared map pages").

## 0.3.8 (2026-12-12)

- **Contract:** the user points, the agent sees (WO-73). In the live atlas, Shift-click picks
  boxes, nodes and lines in any diagram; with two or more, each gets a ring and its order
  number, and a button at the right of the bar lists them. Say what you want in the
  conversation; the agent reads the picks with `relay-server/selection.py` and edits the map.
  While the atlas is live with nothing picked, a green dot shows at the right of the bar.
- **Contract (viewer):** `pickMarks` (mount option and `setPrefs`, off by default) and
  `viewer.describe(ids)`.
- **Contract (relay):** a `selection` capability, its endpoints and event. Each run makes a
  random key, kept in a file only the user can read; the selection endpoints need it.

## 0.3.7 (2026-12-12)

- An evidence drift check, `format/check_drift.py` (WO-72): given a local checkout, it lists
  the citations whose code changed, moved to other lines (with the new range), was renamed or
  deleted since the pinned commit. The agent runs it when asked to re-check a kept map.

## 0.3.6 (2026-12-04)

- The skills read less before writing a map: one complete example map replaces the pointers
  to the format document and the examples folder, and the map is written in one go.
- A folder the user names ("save it in `output/`") is taken from where they asked, not from
  the code being read.

## 0.3.5 (2026-11-28)

- **Contract:** a walk opens on its introduction (WO-69). The panel shows what the subject
  is and what it is for, the walk's name, its number of stops and Start, over stop 1's
  picture; Previous on stop 1 returns to it. `## Opening walk:`, the walk's entry in the
  picker, "Other walks" and the contents item open it; state `stop: 0` names it (atlas
  `stop=0`). A walk with no introduction opens on stop 1, and a call with no `stop` still
  does.
- The checker warns on a map with walkthroughs and no `## Opening walk:` line
  (`opening-walk-missing`). Samples and the examples with walks name one.

## 0.3.4 (2026-11-28)

- A checker-versus-viewer check (`scripts/differential.py`, WO-70): the repo's maps and
  seeded variants of them go through the checker and the real viewer in a browser; a map
  the checker passes that the viewer reports differently, throws on or cannot open a
  walkthrough stop of fails the run. A small run is part of `scripts/validate.sh`;
  `--full` runs every variant.
- The checker reports an ER column connection to a group or other non-table as an unknown
  table; it crashed (`KeyError`). It now fails two query scopes on one box, as the viewer
  does (`query-syntax`), and fails a deployment's new box whose id is an arrow's
  (`deployment-box-arrow-id`): the box would take that arrow's note. Samples
  `er-connection-not-table`, `query-scope-twice`, `deployment-box-arrow-id`.

## 0.3.3 (2026-11-26)

- **Contract** (map format, viewer API): `## Opening walk: <name>` makes a plain open of the
  map start on that walk's first stop, every time; a link to a place wins. `load()`'s
  `openingWalk: false` and the mount option of that name turn it off. The atlas URL carries
  the walk and stop (`walk=`, `stop=`), so a reload or a copied link keeps them (WO-68).
- **Contract** (map format): a new box in a deployment with no `direction` runs the way its
  block says, as in Mermaid; it ran the way the first listed node's old box ran.
- Opening a walk at the place already shown fits the picture clear of the walk panel.
- Zoomed out, box diagrams keep their boxes' names at about 12 px on screen, as far as they
  fit their box.
- The checker warns about a flowchart box no relation view draws (`box-in-no-view`) and a
  walkthrough stop with too many boxes to read whole (`walkthrough-stop-large`).

## 0.3.2 (2026-11-23)

- **Contract** (map format): a walk stop's `Notes:` may name the boxes a Deployment stop's
  own deployment adds; the viewer showed such a stop as not in this map. The checker now
  fails a stop whose Notes name another deployment's box (`walkthrough-reference`), which
  it passed before (WO-67).
- **Contract** (map format): a walk stop names its item as the item's heading spells it.
  The viewer now forgives capitals and extra spaces; the checker fails a stop spelled
  otherwise and names the heading (`walkthrough-stop-unknown`), which it passed before.
- A walk stop with a wrong option keeps its place, Title and Label and drops only that
  option (a missing note or Spotlight id, a Diagram qualifier with no such item, a bad
  Point to or Layout); before, the whole stop showed as not in this map. A malformed Stop
  options section keeps its good bullets.
- **Contract** (viewer API): `viewer.reading()` and Export walkthrough leave out a stop
  they cannot make instead of failing; the host problem `reading-stops-left-out` names it,
  and the walkthrough panel says so beside its Export button, in snapshots too. They fail
  only when no stop can be made, and say why beside the button.
- The checker fails two more maps the viewer could not show whole: a query whose `Sources:`
  or `Binds:` box is also one of its steps (`query-syntax`), and a `## Deployment:` heading
  with no block of its own when another heading of that name has one
  (`deployment-no-block`).

## 0.3.1 (2026-11-20)

- **Contract** (viewer API, addition): on a walk's last stop, Next becomes **Explore
  more** when the map has more to show. It opens **More in this map**: the map's other
  walks, then the diagrams the walk did not show, each with its kind. A walk that shows
  everything, with no other walk, ends with **Close**. Snapshots carry it.
- Walkthroughs are story-first: one story per walk, its main point first, decisions in
  the notes of the parts they decide. trace-architecture writes a walk when the reader
  has a purpose (onboarding, a question, a security review, a release).
- Evals: `repo-map` checks that an overview has no walk; new case `onboard-walk`.
- A snapshot of the examples may be up to 1.6 MB.

## 0.3.0 (2026-11-17)

- **Contract** (viewer API, map source, server HTTP API, **breaking**): a diagram's
  *mode* is now its *layout*. The viewer state's `mode` is `layout`, the atlas URL's
  `?mode=` is `?layout=`, `POST /api/show` and the `show` event take `layout`, a map
  source's `onShow` gets `layout`, `show.py`, `render.py` and `pack.py` take `--layout`,
  and `draft_report()` takes `layout=`. `mode` is no longer read: a link or call naming
  it opens the diagram in its default layout. The viewer gains `layouts` (the drawn
  layouts of the diagram shown).
- **Contract** (map format, addition): `## Layout: <layout>` says which layout a diagram
  opens in, for every diagram type (`org`, `layers`, `flow`, ...), and a walkthrough stop
  can name its own (`Layout:`); problems `layout-twice` and `layout-unknown`. The reader's
  own switch holds for that diagram until another file opens.
- ER diagrams have three layouts: **Hubs** (the hub and spoke drawn until now, renamed
  from Tables, the default), **Flow** (columns along the foreign keys, for chains and
  transactional schemas) and **Balanced** (a stress layout, for several facts and large
  schemas). In Flow and Balanced a group's tables stay near each other and its frame is
  drawn round them.
- **Contract** (viewer API, addition): the layout report gains `linesBehind`,
  `groupOverlaps` and `aspect`, and a render's report (`render.py --report`,
  `draft_report()`) names the `layout` drawn and scores every layout the diagram draws
  (`layouts`), so an agent can pick one before writing a walkthrough.

## 0.2.2 (2026-11-15)

- **Contract** (map format, clarification): a `## Node icons` line may name a sequence
  message id (`%% id:`); the viewer now draws its icons after the message's label, as for
  arrows. The checker already accepted it, so maps that showed a problem per such line
  (the toolbar count) now open with none.
- Interactive HTML snapshots (`pack.py`, Export > Interactive HTML) show readers the map
  alone, without the problems badge; the atlas and the checker report problems to authors.
- Every example map is held to no problems from both the checker and the viewer.
- Skills: a sequence message takes its confidence mark and evidence by its message id, as
  a box or arrow does.

## 0.2.1 (2026-11-15)

- **Contract** (viewer API, addition): the selection spotlight. A toolbar switch (a cursor
  icon) on flowchart, architecture, lane, ER, state and query-flow diagrams, off by default
  and kept per reader: a selected box stays lit with every line touching it, a line clicked
  anywhere along it stays lit with its two boxes, and everything else fades. Shift-click
  lights several. The viewer state gains `arrow` (the selected line) and `spot` (everything
  lit); `setPrefs` and the link prefs gain `spotlight`; a render takes `spot`
  (`render.py --spot`).
- **Contract** (map format, addition): a walkthrough stop's `- Spotlight: <ids>` lights the
  boxes and lines the stop is about, on screen and in the reading document.

## 0.2.0 (2026-11-13)

- **Contract** (map format, addition): lane diagrams (swim lanes). A flowchart followed by
  `## Lanes` (`### Rows`, `### Columns`, `### Parent rows`, `### Parent columns`,
  `### Placement`) is drawn as horizontal lanes, vertical lanes or a grid, with nested
  parent bands; no subgraphs. Fifteen `lanes-*` problem codes, checker and viewer.
- Lane diagrams read with Flat or Zebra lanes, lane names that stay at the edge while
  panning, a lane name that lights up its steps when clicked, and a List grouped by lane.
- Arrows in a lane diagram take the fewest turns that keep them clear of every step and
  of each other, leave by any side or a decision's corners, and keep the order the lines
  are written where nothing else decides.
- The skill suggests a lane diagram for a process with hand-offs between people, teams or
  systems.

## 0.1.5 (2026-11-12)

- **Contract** (map format, addition): the checker warns when a walkthrough has no
  introduction before its first stop (`walkthrough-introduction`). The introduction says
  what the subject is and what it is for, then who the walk is for.
- **Contract** (viewer API, change): the walkthrough reading page from `viewer.reading()`
  follows the reader's light or dark when the theme has both, pictures included. It
  opens in the exported appearance and is about twice as large.
- The skills: the agent writes the map and lets the viewer draw it, checks layout when
  an atlas page is open, and makes pictures, snapshots and reading pages when asked. One
  Commands table lists every command and what it needs.
- A map opens fitted, at the zoom where every label is drawn or closer; a larger map
  opens on its middle and the reader pans. Walkthrough stops do the same. Readers zoom
  out to 50%.
- Bold and links in notes and stop text run across a line break.
- Escape closes an open note or panel first, then a playing sequence.
- A sequence's step panel ends above the zoom controls.
- The diagram picker closes on a pick and on Escape.
- The reading page starts a large picture at a readable zoom, ready to pan, and Fit
  shows it whole. Long links wrap to the window.

## 0.1.4 (2026-11-10)

- The walkthrough panel scrolls a stop's words and its Notes together, so the notes
  follow the text and Previous and Next stay in view.
- The README starts with a quick install for Claude Code.

## 0.1.3 (2026-11-09)

- **Contract** (map format, addition): flowcharts support all of Mermaid's shapes,
  written as Mermaid 11.3+ node data, `id@{ shape: …, label: … }`, with every name and
  alias Mermaid accepts. An unknown shape name warns (`node-shape-unknown`); `icon:` and
  `img:` nodes are a checker error (`node-icon-image`).
- Each shape is drawn with its own outline, so arrows meet that outline in Outline and
  Poster. A diamond's arrows meet its corners, and a diamond takes its label's shape,
  from 1.5 times as tall as wide to 1.5 times as wide as tall.
- A new example, Flowchart shapes, shows every shape with its name.

## 0.1.2 (2026-11-08)

- illuminate-concept: when another skill conducts a review or analysis, Avagahana runs
  after it to present the result.
- Skill evals for C4 requests with and without a competing skill (`evals-conflict/`,
  `scripts/eval_conflict.sh`).

## 0.1.1 (2026-11-08)

- Walkthrough reading file: evidence starts folded behind its trust mark, with one
  show/hide-all switch; a stop's notes are numbered and its picture marked to match; a
  note already shown points back to it; one Sources list; wide pictures use the page
  width; the footer saves the map file itself.
- The walkthrough panel has buttons that open the stop's chosen notes.

## 0.1.0 (2026-11-07)

The first versioned release. Your coding agent writes a map in plain Markdown; you read
it as a diagram you can explore, share or put in a document.

### What you can do with it

- **Map a codebase with your coding agent.** The agent reads a repository, picks the
  views it needs, writes one linked map, checks it and shows you how the system works.
- **Explain and revise during a conversation.** Ask about a concept; the agent draws it,
  points you at the part that matters and redraws as the conversation moves.
- **Explore a maintained architecture.** Context, container and component levels with
  drill-down, kept up to date by the agent.
- **Follow a request across components.** A sequence plays over the structure it runs on.
- **Explain a lifecycle and walk its transitions.** State diagrams with nested states,
  concurrent regions and guided walks.
- **Explain database grain, cardinality and joins.** ER diagrams with column-level and
  composite links, grain, named joins and fan-out warnings; a SQL query drawn as how it
  is built.
- **Review a release or migration.** Before and After of the same map, with what was added,
  changed, renamed or removed, down to ER columns and joins.
- **Review a pull request or a planned change as a picture.** The affected parts marked as
  added, changed or removed, with evidence pinned to the commit.
- **Maintain a personal visual reference.** Your agent keeps the maps current; each
  reader sees what changed since they last looked.
- **Deliver a polished narrative explainer.** Walkthroughs with ordered stops and notes
  for an audience, with a reading export.
- **Send an explorable file to someone else.** One HTML file holds the map, its
  walkthroughs, the viewer, icons and fonts, and opens offline.
- **Put a branded figure in a document.** SVG or PNG in your own theme, ready for a
  document, slide or PDF.
- **Keep diagrams and reading on your own machine.** Maps are local files; the optional
  relay uses the Python standard library only.

### Capabilities

- **Agent workflow:** Claude Code and Codex plugin with two skills, illuminate-concept (a
  concept from a plain request) and trace-architecture (a whole repository); evidence from
  the sources the agent read, with file, line and pinned commit; a strict checker, a layout
  report and a redraw loop so the agent fixes its own drawing.
- **Map format:** Markdown with Mermaid and map extensions; automatic layout; one shared
  model reused across views, perspectives and deployment environments.
- **Diagram kinds:** boxes with nesting, relation views and layers; mind maps with mind
  map, org and list modes; sequence diagrams with lifelines and playback; state diagrams;
  ER diagrams with table classes and groups; SQL query overviews.
- **Reading:** drill into nested boxes without losing context; links between diagrams;
  node pages with connections, neighbours, views, deployments and plays; whole-map
  search; state and ER walks; authored walkthroughs; list and outline reading modes.
- **Changes and confidence:** added, changed and removed marks; Before and After
  comparison; per-reader "since you looked" marks; trust marks linking each claim to its
  source.
- **Delivery:** live refresh that keeps the reader's place; single-file interactive HTML;
  SVG with full labels and embedded fonts; PNG; print or save as PDF from the browser; an
  embeddable ES-module viewer; custom themes with palettes, roles, fonts and light and dark
  looks; official AWS, Azure and Google Cloud architecture icons.
- **Versioning:** the plugin carries its version, so a pull or plugin update notices a new
  release. **Contract** (viewer API): `VERSION` from `map-viewer/index.js`. **Contract**
  (server HTTP API): `/api/info` and `/api/ping` `version` is the plugin's version. Packed
  files say "Built with Avagahana 0.1.0"; the atlas shows the version on its mark.
- **Licence:** MIT; cloud icons under their vendors' terms.
