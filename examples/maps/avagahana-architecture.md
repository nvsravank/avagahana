<!-- Avagahana map: change it with the illuminate-concept skill -->

# Avagahana architecture

```mermaid
flowchart LR
  subgraph authors [Author]
    agent["AI agent"]
  end
  subgraph av [Authoring and validation]
    skill["Map skills"]
    checker["Format checker"]
  end
  subgraph storage [Map storage]
    files[("Map files")]
  end
  subgraph bridge [Local relay]
    relay["Relay server"]
  end
  subgraph presentation [Browser presentation]
    atlas["Atlas host"]
    viewer["Map viewer"]
  end
  subgraph audience [Reader]
    reader["Reader"]
  end
  agent --> skill
  skill --> checker
  skill --> files
  files --> relay
  relay --> atlas
  atlas embeds@-->|embeds| viewer
  viewer --> reader
  skill -.->|point, render| relay
  class agent,reader person
  class files database
  click av "#project-breakdown"
  click presentation "#viewer-components"
  click viewer "#viewer-components"
  click viewer "#render-pipeline"
  click viewer "#diagram-extension-hooks"
  click viewer "#viewer-load-lifecycle"
  click viewer "#object-ownership"
  click viewer "#logical-map-model"
  click relay "#relay-internals"
  click relay "#live-reload"
  click relay "#render-for-a-document"
  click atlas "#atlas-and-sources"
  click skill "#plugin-and-quality"
  click skill "#author-check-show"
  click checker "#validation-boundaries"
```


## Details


### <a id="av"></a>Authoring layer and reading guide

Code review of the local repository on 2026-10-27, updated 2026-12-27 for npm releases from CI (WO-76: pushing a version tag publishes the avagahana package from GitHub Actions once Validate has passed on master, then checks that jsDelivr serves it), 2026-12-15 for maps shared away from this machine (WO-75: the agent sends PNGs, one per view or stop, to a user on a phone; cdn_page.py writes a map as a small web page that loads the viewer from the avagahana npm package on jsDelivr, for a reader without the plugin; build_npm.py builds that package from map-viewer/ with every fetched file again as a module, artifact.js and latest.js; a shared page follows the newest patch of its minor version), 2026-12-12 for the reader's picks (WO-73: in a live atlas the reader Shift-clicks parts in any diagram, each of two or more gets a ring and its order number in ink, the bar lists them in order and shows a green dot while live with nothing picked; the agent runs selection.py, which asks the open page through the relay with the run's key and prints each pick with its lines in the file, then edits the file itself; the page stays read-only), for an evidence drift check (WO-72: format/check_drift.py, run by an agent only when asked to re-check a kept map, compares each citation's pinned commit with a local checkout and lists the citations whose code changed, moved to other lines, was renamed or deleted; the checker and the viewer never run it), 2026-12-04 for a compact skill (WO-71: the skills read their references in one call and write the map in one Write; one complete example map, references/example.md, shows every part in its place; docs/map-format.md is read only for a checker problem the references do not explain, and the examples folder never; a folder the user names is taken from where they asked; check_samples.py holds the example to no problems), 2026-11-28 for walks that open on their introduction (WO-69: a walk opens on screen 0, its introduction with the walk's name, its number of stops and Start, over stop 1's picture; Previous on stop 1 returns to it; state stop 0 and atlas stop=0 name it; the checker warns on walkthroughs with no Opening walk line; trace-architecture asks who the map is for and opens every map on a walk for that purpose), and for a checker held to the viewer (WO-70: differential.py runs the repo's maps and seeded variants through the checker and the real viewer in a browser, failing on any map the checker passes that the viewer reports differently, throws on or cannot open a walkthrough stop of; the checker now reports an ER connection to a group as an unknown table fails two query scopes on one box and a deployment's new box with an arrow's id), 2026-11-26 for opening walks and readable group names (WO-68: a map's Opening walk line opens a plain load on that walk every time, the atlas link carries walk= and stop=; zoomed-out box diagrams keep group names near 12 px as far as they fit; a walk's first picture sits clear of its panel; a new deployment box follows its block's direction; the checker warns about boxes no view draws and walk stops too large to read), 2026-11-23 for a strict checker and a forgiving viewer (WO-67: a walkthrough stop of a deployment may name that deployment's own boxes in its Notes; stop names match their headings ignoring capitals and spaces, the checker asking for the exact spelling; a wrong stop option is dropped alone with a warning; Export walkthrough leaves out a stop it cannot make and says so beside its button; the checker rejects a query that reuses a name of its Sources or Binds box and a deployment heading with no block of its own), 2026-11-20 for story-first walkthroughs (WO-65: the skills write a walk only for a reader with a purpose, one story per walk with its main point first and decisions in notes; on a walk's last stop Next becomes Explore more, which opens More in this map, the map's other walks and the diagrams the walk shows no stop of, or Close when the walk shows everything; a snapshot may be up to 1.6 MB), 2026-11-15 for icons on sequence messages (WO-64: a Node icons line that names a message id draws its icons, trust marks and note mark after the message's label, each opening that message's evidence or note; packed snapshots hide the problems badge from readers; every example is held to no problems from the checker and the viewer alike) and for the selection spotlight (WO-63: a toolbar switch, kept with the reader's preferences, on flowchart, lane, ER, state and query-flow diagrams; a selected box stays lit with every line touching it, a line clicked anywhere along it is selected and stays lit with its two boxes, Shift-click lights several, the rest fades by opacity; the viewer state reports the selected line and the lit set, and a walkthrough stop's Spotlight lights the parts it is about, in the reading document too), 2026-11-13 for lane diagrams (WO-62: a flowchart with a ## Lanes section is drawn as swim lanes, rows, columns or a grid with nested parent bands, its own diagram type in diagrams/lanes/ with a router of its own, route.js, that finds the fewest-turn paths between the fixed steps; the checker reads the same rules in check_lanes.py), 2026-11-12 for a readable first view and a reader-first walkthrough file (WO-61: a fit stops at the zoom where every label is drawn, readers zoom out to half size, bold runs across line breaks, the diagram picker closes on a pick, the reading file follows the reader's light or dark and starts large pictures readable, and the skills let the viewer draw while the checker warns on a walkthrough with no introduction), 2026-11-10 for a walkthrough panel whose stop words and Notes scroll together (WO-60: the panel's head and Previous and Next stay put), 2026-11-09 for all of Mermaid's flowchart shapes, written as node data, each drawn with its own outline that arrows meet, a diamond's at its corners (WO-59: flow-shapes.js draws the shapes, outline.js clips each arrow end, the checker knows the shape names), 2026-11-08 for skills that run after another skill that conducts a review (WO-57: illuminate-concept's description says so; C4 evals with and without a competing skill), and for a cleaner walkthrough reading file (WO-56: evidence folded behind its trust mark with one show-all switch, a stop's notes numbered and its picture marked to match, a note already shown pointed at, one Sources list, the map file itself to save from the footer; the walkthrough panel opens a stop's notes from its own controls), 2026-11-07 for the plugin version (WO-48: one version, 0.1.0, in both plugin.json files and map-viewer/version.js, held equal by check_version.py; the relay reports it, packed files say Built with Avagahana and the version, the atlas shows it on its mark) and the skills review (WO-55: a marker line first in every map so an agent knows the file, the Evidence button and words for sources, each diagram kind's must-haves in the skill's table, and skill evals run with claude plugin eval), 2026-11-06 for reading a long sequence (WO-52: activation bars, a waiting bar on a caller's box, names pinned along the top, pan and zoom limits, a play's zoom that grows as it needs, long notes wrapped, the step bar beside a walkthrough's panel), the wider note Markdown (WO-50: notes.js is a small block and inline reader), perspectives and walkthrough stops that land inside a query box, and a query map's stage boxes starting closed (WO-51), walkthrough stops that point at one part of a query, framed beside the panel (WO-54) and 2026-11-05 for SQL query pictures (WO-19: a Query section expands a flowchart overview from the SQL as written, read by query/sql.js in the viewer and mirrored by format/check_query.py, both held to shared fixtures), and 2026-11-01 for the contents bar (WO-30), change marks (WO-31), rendering for documents, the layout report and the maps folder's themes (WO-32, with its follow-up: underscores kept in labels, each box's outline in the report), narrow screens and the keyboard outline (WO-17), plan marks and Before and After from an earlier version (WO-34), portable snapshots: one map in one HTML file that opens from disk with no server (WO-33), the whole map from the viewer's Export menu, packed in the browser (WO-35), the sparkles button: sparkles hidden until the reader shows them, Clear this view or the whole map (WO-36), and crossings untangled by the order of lines: drafts drawn out of sight (render.py --draft, draft_report), a box's own direction kept (WO-37), the Poster look: a main icon per node, details on hover, a look per diagram type (WO-38), and a node page that follows a switch of light and dark, the earlier version asked for without an error, and render.py's warning for a --seq the map does not have, and expand 0 in a box diagram showing its top-level boxes (WO-39), and labels that break lines: a box's title at <br> and when long, and the labels of arrows, ER relationships and sequence messages with bold, italic and two lines, cut with … past two and shown whole on hover, the checker warning past two (WO-41), and ER Before and After at column level: columns compared by name with renames in a Renames section, connection pairs and cardinality in ER words, row signs and sparkles per column, nullable types, and emphasis in table titles and comments (WO-22 follow-up), and ER tables coloured by the classes the agent writes: six table classes built in (fact, dimension, bridge, master, transaction, lookup), the Role colouring and its guessing removed, a table with no class in one plain colour, and Mermaid's ER subgraph read as groups of tables that close like boxes, their tables' lines lifted to a closed group (WO-44), the rename to perspectives, scenarios and edition (no old names), walkthroughs over the map's own items with a panel on the left that follows the reader, and every diagram reachable from the atlas's plain items with their popups and from the viewer's whole-map picker (WO-40), and a map picked as Before from the atlas's map list, kept in the link (WO-43). This map describes the current implementation, rather than treating older work orders as current facts. The top-level bands are Author, Authoring and validation, Map storage, Local relay, Browser presentation, and Reader. These group workflow responsibilities; the map folder and people sit outside the installed product. Start with the components, then open linked diagrams. Five supported Mermaid families are included, with relation views, deployment placements, a sequence overlay and state/ER scenarios. Changes colouring is a planning feature, not a sixth diagram family; no unapproved future work is presented as implemented.

### <a id="agent"></a>AI agent

Writes Markdown on disk and invokes the skill commands. The product is a one-way explanation channel: the reader does not edit maps and the relay sends no reader feedback to the agent. A render is the agent's own request, answered by the open page with a picture file; it carries nothing the reader did. Evidence: skills/illuminate-concept/SKILL.md; docs/relay-server-api.md.

### <a id="files"></a>Map files

External maps folder. Relative slash-separated paths identify .md and .mmd files. Hidden files and directories are excluded. Content is Markdown plus Mermaid and extension sections; there is no application database. Evidence: relay-server/serve_maps.py scan and safe_join; atlas/sources.js.

### <a id="skill"></a>Shared map skills

Two skills. illuminate-concept writes one map: it reads AVAGAHANA_MAP_DIR or the plain-text ~/.config/avagahana/maps-dir setting, then reads the reference for each kind it draws and references/example.md (one whole map with every part in its place) in one call, writes the whole map in one Write (its first line the `<!-- Avagahana map` marker, so a later agent knows the file), verifies the text with the checker, shows it and verifies the picture with the layout report. Its table picks the diagram from example requests and lists each kind's must-haves; its Evidence section says when a map cites what was read. The descriptions are tested by evals/ (scripts/eval_skills.sh, claude plugin eval with Haiku) and, for a request another skill also claims, by evals-conflict/ (scripts/eval_conflict.sh adds a stand-in competing skill to a copy of the plugin); results stay outside the repository; its references cover each family and say everything needed to write a map, so docs/map-format.md is read only for a checker problem they do not explain; more are read only when needed: show.md (show.py), render.md (pictures for documents, render.py, the layout report), themes.md (a brand or house style, themes.py), compare.md (two versions of a map: show.py and render.py --before, the changes as data), crossings.md (untangling crossings by trying orders on drafts, draft_report) and cloud.md (cloud icons, main icons, the Poster look); render.md also says when to send a snapshot (pack.py) instead of a picture, and to make none when the server cannot start, how to send pictures to a user on a phone, and, only when asked to share or publish, how to write a map as a web page (cdn_page.py); state-and-er.md says the same for ER tables, tells the agent to class every table and to group tables with subgraph. trace-architecture reviews a whole project into one map file and builds on illuminate-concept; it asks who the map is for (an overview for an engineer new to the project when no one says), and every map it writes opens on a walk for that purpose, named by `## Opening walk:`, whose first stop is small. walkthroughs.md has the agent decide the story first: a walk only when the reader has a purpose (onboarding, a security review, a release), one story per walk, its main point first, decisions in the part's notes. Evidence: skills/illuminate-concept/SKILL.md and references/; skills/trace-architecture/SKILL.md; docs/deploy-targets.md.

### <a id="checker"></a>Standalone format checker

Python 3.9+ standard library checker. Validates syntax, extension sections, identifiers, cross-map targets, diagram reachability, sequence overlays and scenarios. Shares problem codes with the JavaScript viewer. Beside it, on request only, check_drift.py lists the Evidence citations whose code has changed or moved since their pinned commit, in a local Git checkout; it is no part of checking a map. Evidence: format/check_map.py and format/problems.json.

#### Evidence

- Source: [Avagahana](#revision-architecture-reviewed)
  - File: format/check_map.py
  - Lines: 1-29
  - Supports: The standalone checker validates Mermaid, extension sections and references.

- Source: [Avagahana](#revision-architecture-reviewed)
  - File: format/check_common.py
  - Lines: 1-27
  - Supports: Checker modules share the problem-code catalog and structured diagnostics.

### <a id="relay"></a>Optional relay

Local Python HTTP bridge. Serves atlas and viewer files, reads maps, streams changes and broadcasts agent pointers. Passes the agent's render requests to one open page and returns the picture (render.py), or the report for a draft's text drawn in the map's place (--draft, or draft_report() in-process for a trial script), and serves the maps folder's .themes/ (themes.py lists, checks and derives them). Keeps a map's earlier version in memory when show.py sends one (--before) and serves it to pages (an empty 204 when there is none and the page asks with empty=1). render.py warns when --seq names no sequence or scenario of the map, by the checker's names (check_map.seq_names), and still draws. Beside it, pack.py needs no running server: it fills map-viewer/snapshot.html (the page the viewer's own pack.js fills by the same rules) with one map, the viewer's modules (as blob: modules started by map-viewer/snapshot.js), only the icons used and the theme with its font into one HTML file under a policy that loads and sends nothing; its footer always says Built with Avagahana and the version. cdn_page.py, also without a server, writes one map as a web page of a few KB: the map's text as data and an import of the avagahana npm package from jsDelivr, so its reader needs the network; it asks jsDelivr only which version the page would load. /api/info carries version, the plugin's (read from .claude-plugin/plugin.json), and build, the code's commit, for an export's generator tag. Asks the open pages what the reader picked (selection.py; the selection capability): each run makes a random key, kept in a file only the user can read and carried to the atlas in its URL's fragment, and the selection verbs need it in X-Avagahana-Key. It never writes map contents. Bound to 127.0.0.1. Evidence: relay-server/serve_maps.py, relay-server/selection.py, relay-server/pack.py. In the static-folder deployment it is shown on disk as an available tool, not as a running process; that runtime uses browser folder access instead. Direct embedding also needs only viewer assets and a host page, with text supplied by that host.

#### Evidence

- Source: [Avagahana](#revision-architecture-reviewed)
  - File: relay-server/serve_maps.py
  - Lines: 585-607
  - Supports: Relay keeps the maps directory, file-serving configuration, event hub and the run's selection key.

- Source: [Avagahana](#revision-architecture-reviewed)
  - File: relay-server/serve_maps.py
  - Lines: 941-978
  - Supports: The standard-library HTTP server binds to loopback and runs the relay, writing the run's key file and removing it on stop.

### <a id="atlas"></a>Atlas owns the outside world

Imports mount/applyTheme through map-viewer/index.js. Owns location, document.title, file selection and source callbacks. Supplies text and optional host capabilities to the viewer. Its bar above the viewer is the navigation (Walks, then every diagram, from viewer.contents()); it mounts the viewer with no picker of its own. Mounts the viewer with the maps folder's themes and the relay's build, passes a map's earlier version and saved time (asOf, for an export's footer) from the relay, and answers the agent's renders through the public renderMap helper in the viewer. On a relay with the selection capability, holding the run's key, while its event stream is open, it turns on the viewer's pickMarks, lists the picks under the bar (selection.js) and answers the agent's selection requests with viewer.describe(). The same isolated renderer supplies complete walkthrough reading HTML (reading.js), with authored perspective defaults, embedded SVGs/fonts, a stop's selected notes numbered to match marks on its picture, their evidence folded behind its trust mark, and the map text to save. Evidence: atlas/app.js, atlas/bar.js, atlas/themes.js, atlas/render.js; docs/map-source.md.

#### Evidence

- Source: [Avagahana](#revision-architecture-reviewed)
  - File: atlas/app.js
  - Lines: 1-20
  - Supports: Atlas owns page navigation, source adapters and hosting the viewer.

- Source: [Avagahana](#revision-architecture-reviewed)
  - File: atlas/app.js
  - Lines: 73-92
  - Supports: The host mounts the viewer and supplies the map state and preferences.

### <a id="viewer"></a>Embeddable viewer

mount(element, options) returns load, setState, on, ready, contents, export, snapshot, theme and preference controls, slot and destroy. All viewer imports stay inside map-viewer/. No API URLs or location ownership. Assets resolve from import.meta.url when used, or come from the host's assets option (a snapshot); crossMapNote marks links to maps a page cannot open. CSS is scoped to .mmv. Its picker lists the whole map (walkthroughs, then every diagram with what is under it). A walkthrough (model/walkthroughs.js: ## Walkthrough sections, ### Kind: name stops) opens in a panel on the left with Previous and Next, and buttons that open the stop's chosen notes, which scroll with the stop's words; exploring inside a stop stays on it, another stop's place moves to it, anything else is off the path. On the last stop, Next becomes Explore more when the map has more to show: More in this map lists the other walks, then the diagrams the walk shows no stop of, each with its kind; otherwise Close ends the walk. A walk with an introduction opens on it first (stop 0): the walk's name, its number of stops and Start, over stop 1's picture; Previous on stop 1 returns to it. A map's `## Opening walk: <name>` line makes a plain load() start on that walk every time (a place in the state, or openingWalk: false, wins); the X on the panel minimises it. Zoomed out, box diagrams keep group names near 12 px on screen as far as they fit their box. Evidence: map-viewer/index.js, viewer.js, model/walkthroughs.js, base.css; docs/map-viewer-api.md.

#### Evidence

- Source: [Avagahana](#revision-architecture-reviewed)
  - File: map-viewer/index.js
  - Lines: 1-24
  - Supports: The public entry exports the embeddable viewer and theme support.

- Source: [Avagahana](#revision-architecture-reviewed)
  - File: map-viewer/viewer.js
  - Lines: 3135-3203
  - Supports: The mounted viewer exposes loading, state, describing picked parts, export, snapshots and preferences.

### <a id="reader"></a>Reader interaction

Drill, select (with the spotlight switch on, a selected box or line stays lit and the rest fades; in a live atlas, Shift-click picks parts in order for the agent), search, filter icons, open notes and node pages, change view/deployment, play sequences, inspect changes, export and print. Each diagram type keeps its own look; a flowchart's Poster look draws nodes as their main icon and shows the rest in a pop-up on hover. Multiple viewer instances can coexist; only read-only caches are shared. Evidence: viewer.js, page.js, player.js, export.js.

### <a id="embeds"></a>Atlas embeds the viewer

The atlas uses the public viewer entry instead of importing its internal modules.

#### Evidence

- Source: [Avagahana](#revision-architecture-reviewed)
  - File: atlas/app.js
  - Lines: 13
  - Supports: Imports mount and applyTheme from map-viewer/index.js.

## Node icons

- checker : verified
- relay : verified
- atlas : verified
- viewer : verified
- embeds : verified

## Sources

### Repository: avagahana

- Name: Avagahana
- URL: https://github.com/nvsravank/avagahana

The core component contracts were reviewed at the published master revision below,
so the evidence links are available independently of this local work-order branch.
Detailed diagrams remain reading aids without a separate layer of trust marks.

#### Revision: architecture-reviewed

- Branch: master
- Commit: 5ea89a71d2b85c926c9459320d5185e235774d76
- Reviewed: 2026-12-13

## Perspective: Runtime

- files --> relay : reads
- relay --> atlas : HTTP and SSE
- atlas --> viewer : mount and load
- viewer --> reader : read-only view

## Perspective: Authoring

- agent --> skill : invokes
- skill --> files : writes Markdown
- skill --> checker : validates
- skill --> relay : serve and show
- relay --> atlas : show event
- atlas --> viewer : setState

## Deployment: Local relay

```mermaid
flowchart LR
  subgraph disk [Local disk]
    files
    skill
    checker
  end
  subgraph python [Python process on loopback]
    relay
  end
  subgraph browser [Browser page]
    atlas
    viewer
  end
```

## Deployment: Static folder mode

```mermaid
flowchart LR
  subgraph diskStatic [Local disk]
    files
    skill
    checker
    relay
  end
  subgraph browserStatic [Chromium page from static hosting]
    atlas
    viewer
  end
```

## Project breakdown

```mermaid
mindmap
  n1(("Avagahana"))
    n2("**Runtime**")
      n3("map-viewer: embedded reader")
      n4("atlas: source and navigation host")
      n5("relay-server: optional local bridge")
    n6("**Authoring contract**")
      n7("Markdown plus Mermaid")
      n8("Details, icons and classes")
      n9("Views, deployments and diagram links")
      n10("Sequences and scenarios")
    n11("**Diagram families**")
      n12("mindmap: mindmap, org, list")
      n13("flowchart: boxes, layers, list")
      n14("sequence: lifelines, list")
      n15("state: composite states and transitions")
      n16("ER: tables, keys and cardinality")
      n23("lanes: a flowchart with swim lanes")
    n17("**Delivery and confidence**")
      n18("Shared Claude and Codex skills")
      n19("Root manifests and catalogs")
      n20("Python checker and samples")
      n21("Browser contracts and scene snapshots")
      n22("MIT code and icons, OFL fonts")
```


## Details


### <a id="n1"></a>Source overview

Evidence: README.md; docs/map-format.md; diagrams/index.js; scripts/check.sh. All five families are custom parsers and renderers (a lane diagram is a flowchart drawn by a sixth diagram type), using a supported Mermaid subset rather than a bundled Mermaid runtime. Their modes reuse shared viewer infrastructure.


## Viewer components

```mermaid
mindmap
  v(("Map viewer"))
    modelGroup("**Model and parsing**")
      m("Parse and enrich map text")
      d("Select diagram behavior")
    drawGroup("**Drawing and navigation**")
      layoutNode("Measure and lay out")
      p("Paint the scene")
      s("Pan, zoom and fit")
    uiGroup("**Reader interface**")
      c("Toolbar and controls")
      pg("Node pages and connections")
      nt("Notes and icons")
    playbackGroup("**Playback**")
      pl("Play sequences and scenarios")
    preferencesGroup("**Preferences and history**")
      th("Themes and typography")
      sn("Changes since last look")
      cmp("Before and After")
    outputGroup("**Output**")
      ex("Export and print")
      pk("Pack the whole map")
```


## Details


### <a id="v"></a>Map viewer

Responsibility breakdown, not an import graph: branches group related jobs rather than execution order. viewer.js coordinates them. See [Render pipeline](#render-pipeline) for the drawing flow.

Per-instance closure coordinates model, state, DOM, redraw and event subscriptions. mount only throws for a programming mistake such as a missing Element. Minimum mount size is 320 by 280 (a phone in landscape); smaller mounts show a size message. Options title: false and viewPicker: false leave out the title and view picker for a host that lists them itself. Evidence: viewer.js.


### <a id="m"></a>model/map.js

Shared parseMap orchestrates type parsing, notes, classes, relations, deployments, further diagrams, scenarios and sequence linkage. model/provenance.js reads file-wide Sources and structured Evidence from each claim’s note. Each node gets its main icon (model/main-icon.js: the first cloud icon, its class's, else one marked main), and a flowchart its ## Look: line. Evidence: model/map.js; model/main-icon.js.


### <a id="p"></a>paint.js

Scene to layered SVG: edges, frames/nodes, relation lines and marks. Selection and search update marks, then the spotlight fades what the selection does not keep (is-spot-out); relation updates have their own layer. Theme appearance and colour changes mostly restyle via CSS classes. Geometry changes lay out and repaint. Evidence: paint.js.


### <a id="s"></a>stage.js

Mount-relative camera, pan, pointer zoom, fit and semantic level of detail. Wheel/drag work is batched with requestAnimationFrame. Zoom is bounded 0.5 to 4; a fit never goes below the zoom where every label is drawn, so a map too wide for that opens on its middle and the reader pans (WO-61). Evidence: stage.js.


### <a id="pg"></a>page.js and aspects.js

Node pages show trust icons and foldable evidence first, then the remaining note, connections, linked diagrams, views, deployment placement, sequence participation and change removals. verification.js (the Evidence button and panel) shares evidence rendering with claim popups and full notes; runtime visibility hides diagram marks without rewriting the map. A page grows out of its node, then takes its colours from the theme, so it follows a switch of light and dark. A page is a modal dialog: it takes focus, keeps Tab inside and gives focus back on close. aspects.js supports these derived views. Evidence: page.js and aspects.js.


### <a id="pl"></a>player.js

Timeline, step/play/pause/stop, camera movement, view/lifeline switching and overlay steps. Reader pan/zoom pauses playback. Speed is 2 to 5 seconds in half-second increments. Evidence: player.js, viewer.js.


### <a id="cmp"></a>model/compare.js

Given the map's earlier version (option before, load's context before, setBefore), compares the two by id in each diagram, view and deployment: added, removed, moved (a new parent or place) and changed (label, icon, class, note; an arrow's ends, label, line, class). Marks the version shown with the planned-change signs; a switch of two icons beside the view picker (a stone for Before, a diamond for After, the one shown pressed) switches them as a live reload, so what stayed glides. A changes button lists the view's changes (Removed, Added, Moved, Changed); the layout report carries them as data. An ER diagram's columns are compared by name (type, keys, comment, grain; a Renames section says what was renamed) and its column connections by their pairs, with cardinality in ER words; changed rows take their own sign. A map with planned changes of its own shows those only. Evidence: model/compare.js; viewer.js; docs/map-viewer-api.md.


### <a id="sn"></a>seen.js

Summarizes model and compares with this reader baseline. localStorage keeps the most recent 50 map paths; over 2000 comparison items uses visit-only comparison. storageKey null disables persistence. One sparkle marks a new or changed thing, only the topmost new one: what is inside a new node and a whole new diagram carry no marks of their own. A closed box carries no mark; the expand button and the diagram icons (link icons, page thumbnails, list icons, atlas chips through contents() changed) take a small sparkle instead. Sparkles are hidden until the reader turns them on in the sparkles panel (the bottom-left sparkle button, there only while the map has changes; the choice kept with the prefs); hidden, nothing is marked and reading clears nothing, a load still glows. The panel counts this view and the whole map, lists this view's removals one per line, and clears this view or the whole map. An ER table's column is a thing of its own: a new or changed column in an existing table sparkles in its row (on + N columns while hidden), a changed column connection marks its line, and a baseline kept before columns were counted takes them as seen. Shown, marks clear on acknowledgement; a new thing clears with everything new inside it, a whole new diagram when it is opened. Option since compares with an older map text for every reader (nothing kept); marks false shows none. Off on a diagram that shows planned changes or Before and After. Evidence: seen.js; model/changes.js; docs/map-viewer-api.md.


### <a id="th"></a>themes/theme.js

Validates theme objects, fills defaults, manages shared CSS and FontFace data. Category/level/role colours are data; each diagram defines meaning. An optional frame group colours the host chrome (the atlas bar); without it, values derive from the surface colours. Default theme includes Atkinson Hyperlegible Next; it is used after all, with a warning, when the host turned it off and no other theme can be used. Different font geometry triggers remeasurement. Every slot and its use: format/theme-slots.json; format/theme-samples/ keeps this check and themes.py alike. Targeted CSS is parsed and regenerated by themes/safe-style.js under defined class hooks; themes/style-policy.js supplies shared policy data to Python. Named style controls set corners, strokes and per-surface alpha. Source retained for snapshots is normalized. Evidence: themes/theme.js, themes/safe-style.js; docs/theme-styling.md.


### <a id="ex"></a>export.js

viewer.export() returns SVG text or PNG bytes (the toolbar's buttons download them); print uses the same drawing and constructs its document through DOM nodes. Files name what they show (role img, a root title; data-id and a title on every node, box and line), hold no links, and leave out change marks, selection and controls. With report: true, report.js reads the drawing for cut labels, overlaps, crossings, lines under 2 px apart, the smallest text and each box's fill, outline and why. Picture state (expand, close, highlight, crop) shapes what is drawn. Evidence: export.js, report.js; docs/map-viewer-api.md.


### <a id="pk"></a>pack.js

The Export menu's Whole map group: Source file saves the map's Markdown text (for the reader's own agent); Interactive HTML (viewer.snapshot()) packs a snapshot in the browser, with no server or atlas. pack.js, loaded on first use, reads the viewer's modules, icons and font beside it and fills snapshot.html by pack.py's rules (a browser test compares the two). The file opens where the reader was (diagram, view, mode, colouring, theme, Before; a sequence at step 1) without a node page, selection (kept while the spotlight is on) or the reader's own marks. Not offered inside a snapshot (assets). Evidence: pack.js, snapshot.html, viewer.js; docs/map-viewer-api.md.


### <a id="nt"></a>notes.js and icons.js

Notes become DOM through a documented Markdown subset (headings 4 to 6, nested and task lists, quotes, rules, tables, fenced code), never raw map HTML. safeHref allows http, https, mailto and internal heading anchors. Phosphor symbols are bundled and loaded as needed. A cloud icon's one colour (AWS) is read from its file, for a Poster box (tintOf). Evidence: notes.js; icons.js.


### <a id="d"></a>Select diagram behavior

`diagrams/index.js` registers the five diagram families, and the lane diagram type a flowchart with ## Lanes becomes, and selects their parsers, layouts and scene builders. See [Diagram extension hooks](#diagram-extension-hooks).

### <a id="layoutNode"></a>Measure and lay out

`measure.js` caches text measurements; `geometry.js` determines node dimensions. Type-specific layout modules place nodes before scene construction and painting. These are shared and type-specific responsibilities, not additional modules imported under one name.

### <a id="c"></a>Toolbar and controls

`chrome.js` supplies the viewer's static interface markup, control collection, UI icons and shortcut definitions. `viewer.js` wires controls to viewer state and behavior. Below 480 px wide, or when the top row does not fit (viewer.js fitTop, class is-narrow), Export and Search are left out. Every control shows a focus ring. Map text is not inserted into this static markup as raw HTML.

## Render pipeline

```mermaid
flowchart LR
  text["Markdown text"]
  split["Split diagrams and sections"]
  parse["Type-specific parser"]
  model["Shared model enrichment"]
  links["Resolve diagram links and scenarios"]
  measure["Measure text and shapes"]
  layout["Type layout"]
  scene["Build scene"]
  paint["Paint layered SVG"]
  stage["Camera and interaction"]
  text --> split
  split --> parse
  parse --> model
  model --> links
  links --> measure
  measure --> layout
  layout --> scene
  scene --> paint
  paint --> stage
```


## Details


### <a id="split"></a>Split diagrams and sections

model/map.js discovers fenced Mermaid blocks. The first block is main; further blocks require headings. Deployment blocks belong to the preceding diagram. The main class legend is shared across parts.


### <a id="parse"></a>Type-specific parser

diagramForHeader selects one of five plugins. parseBody returns a common rooted node model, optional relations and diagram-specific extra data.


### <a id="model"></a>Shared model enrichment

Labels and depth; icons and notes; semantic class slots; planned-change class on each node (never inherited); named relation views; infrastructure deployment placements; warnings. IDs index nodes through byId.


### <a id="links"></a>Resolve diagram links and scenarios

click and supported note links become inners. State and ER scenarios compile to synthetic sequence parts. Plays over validates participant visibility and edges. Reachability checks flag orphan diagrams.


### <a id="measure"></a>Measure text and shapes

measure.js caches text widths; geometry.js and flow-shapes.js derive shapes, sizes and outlines; outline.js clips each arrow end to its shape's outline. Layout uses font and node geometry, not raw label character counts alone.


### <a id="layout"></a>Type layout

viewer.js calls diagram().place with the layout shown, root, visible children, size and relation/selection/collapse/sequence context. Flowcharts and state share graph concepts; ER has three layouts of its own (WO-47): Hubs (hub placement and a refining pass), Flow (columns along the foreign keys, diagrams/er/flow.js) and Balanced (stress, diagrams/er/balanced.js); for Flow and Balanced several candidates are routed as drawn and the one whose lines cross least is kept.


### <a id="scene"></a>Build scene

Each type buildScene produces declarative drawing data consumed by paint.js. Contract/scene tests verify output; this separation avoids diagram-specific logic in camera handling.


### <a id="stage"></a>Camera and interaction

Semantic zoom changes detail when labels cross thresholds. ResizeObserver works from the mount, supporting embedded and multiple viewers.


## Diagram extension hooks

```mermaid
flowchart LR
  registry["DIAGRAMS registry"]
  parseHook["matches and parseBody"]
  modesHook["layouts and colourBy"]
  layoutHook["layout and buildScene"]
  custom["Optional rendering hooks"]
  types["Five built-in plugins"]
  registry --> parseHook
  registry --> modesHook
  registry --> layoutHook
  registry --> custom
  types --> registry
```


## Details


### <a id="registry"></a>DIAGRAMS registry

map-viewer/diagrams/index.js imports mindmap, flowchart, sequence, state, er and lanes modules. diagramForHeader selects by header (lanes matches none: model/map.js switches a flowchart to it when ## Lanes follows); diagramOf chooses by model type.


### <a id="parseHook"></a>matches and parseBody

Every type supplies type, label, header recognition and parseBody. Separate parse.js modules parse the supported syntax.


### <a id="modesHook"></a>layouts and colourBy

Types declare layouts (the switch at the top left; a map's ## Layout: and a stop's Layout: choose one), colour encodings (or autoColourBy: the map decides, as for box and ER diagrams), classes of their own (builtInClasses: ER's table classes, with fixed colour slots that win over a table's other classes), branch ordering and initial collapse behavior. Shared list rendering (list.js) is a keyboard and screen-reader tree: rows read in full, notes open in place, arrows as rows. It is replaceable; sequences provide sequence/list.js.


### <a id="layoutHook"></a>layout and buildScene

mindmap/layout.js, flowchart/layout.js, sequence/layout.js and er/layout.js define placement. flowchart/layout.js orders by arrows where it can and keeps the file's order where it cannot (unlinked children, arrows leaving a box); a box's own direction holds for its unlinked children. er/layout.js lays an open group's tables out on their own and places the group as one table; a closed group is one box and the lines of its tables are lifted to it; in each view a table's foreign-key rows are drawn in the order their lines leave it, so they do not cross at the table. State uses graph layout with state scene/check support. lanes/layout.js places steps in a fixed grid of lanes (a step's stage from the flowchart's ranking when one axis is given) and lanes/route.js routes the arrows between them: candidate paths with the fewest turns over any side or diamond corner, scored for crossings, runs on top of each other and length, a box's ends nested by angle, written line order breaking ties; the flowchart's label placement and arrow drawing are shared.


### <a id="custom"></a>Optional rendering hooks

nodeGeometry, paintNode, builtInClasses, autoColourBy, icons, drawsSelection, fansOut, pageSections and noteLinks are optional. ER uses custom table geometry/paint (a group's closed box too), its table classes and fan-out detection, and guesses nothing about what a table is; state enables note links.


### <a id="types"></a>Five built-in plugins

Evidence: diagrams/index.js and every diagrams/*/diagram.js. New diagram families require parser/render integration and equivalent checker support; a registry entry alone does not establish format validity.


## Atlas and sources

```mermaid
flowchart LR
  app["app.js"]
  hash["hash.js"]
  tree["tree.js"]
  interface["Map source interface"]
  server["serverSource"]
  folder["folderSource"]
  api["Relay API"]
  fs["Browser directory handle"]
  idb["IndexedDB"]
  viewerHost["Viewer public API"]
  bar["bar.js"]
  themesJs["themes.js"]
  pageRender["render.js"]
  app --> hash
  app --> tree
  app --> interface
  interface --> server
  interface --> folder
  server --> api
  folder --> fs
  folder --> idb
  app --> viewerHost
  app --> bar
  bar --> viewerHost
  app --> themesJs
  themesJs --> api
  themesJs --> fs
  server --> pageRender
  pageRender --> viewerHost
```


## Details


### <a id="app"></a>app.js

detectServer probes api/info; valid tree capability selects server source, otherwise folder onboarding. load/state events update document title and URL. An incrementing open counter rejects stale asynchronous opens. Evidence: atlas/app.js.


### <a id="hash"></a>hash.js

parseHash/buildHash own #/path and layout, part, focus, node, page, view, env, seq, step, before (a map picked as Before, WO-43), walk and stop (an open walkthrough, WO-68) and optional preferences. Back/Forward restores viewer state. Evidence: atlas/hash.js.


### <a id="tree"></a>tree.js

Map picker mounts in viewer.slot; while the viewer's toolbar is narrow its button hides and the bar's map name opens it. Rebuilds folders from source path prefixes; selection opens maps through atlas rather than viewer filesystem knowledge. While nothing is compared, each row's stone picks that map as the open map's Before; the atlas reads it and calls setBefore. Evidence: atlas/tree.js; atlas/app.js.


### <a id="interface"></a>Map source interface

list -> state/maps, read(path) -> raw text, watch -> stop function. Optional onShow, onRender with claimRender and answerRender, onSelection with claimSelection and answerSelection, shutdown and openExternal. Capabilities determine available host features. Evidence: docs/map-source.md.


### <a id="server"></a>serverSource

Fetches tree and map, subscribes to EventSource tree/show/render/selection; selection calls carry the run's key, and the stream's open and error say whether the page is live. SSE errors start 2.5-second polling; open/tree events stop fallback polling. show subscribers receive agent pointers. Evidence: atlas/sources.js.


### <a id="folder"></a>folderSource

Read-only recursive File System Access traversal in Chromium. Polls at 2.5 seconds. Title cache keyed by lastModified and size; path validation rejects hidden or traversal segments. No shutdown capability. Evidence: atlas/sources.js.


### <a id="idb"></a>IndexedDB

Remembers picked directory handle. Permission is checked/requested on revisit; a browser user gesture may be needed. This stores a handle, not uploaded map content. Evidence: atlas/sources.js.


### <a id="bar"></a>bar.js

The contents bar, 44 px above the viewer. The logo (outside the scroller) is a picture only. When the viewer's toolbar is narrow (is-narrow), the map's name beside the logo opens the map list and the word mark goes; the scroller holds the word mark and plain items: Walks (the walkthroughs), then each diagram, the first called Overview, built from viewer.contents() and refreshed on its contents event. An item with more under it opens a popup of two columns (its Perspectives, Joins, Deployments and Scenarios, or the walkthroughs; then the picked group's entries or stops) on hover, a tap or Enter. The diagram shown is underlined, Walks too while a walkthrough is open; something changed takes the viewer's small sparkle (changeMarkSvg). Fades and arrows show more, no scroll bar. Colours from the theme's frame group. Evidence: atlas/bar.js; atlas/atlas.css.


### <a id="themesJs"></a>themes.js

The maps folder's own themes (.themes/): from the relay (api/themes, font files from api/theme-file) or an opened folder. Each <id>.json becomes a viewer theme whose font faces load their bytes on demand; settings.json gives builtIn, default and logo. A folder that brings themes mounts the viewer again before any map is shown. Evidence: atlas/themes.js; docs/map-source.md.


### <a id="pageRender"></a>render.js

Answers the agent's render: claims it (a focused page or the only page listening at once, others after 0.6 s), mounts a hidden second viewer with the state asked for (no reader marks, nothing selected; an earlier version when the render brings one; a draft's text in place of the map's file, said back as draft), exports, posts the file back and destroys it. The reader's viewer never moves. Evidence: atlas/render.js; map-viewer/render-map.js; docs/relay-server-api.md.


### <a id="viewerHost"></a>Viewer public API

Host callbacks readMap/openMap/openExternal/shutdown mediate effects. Missing optional callback hides its feature; viewer emits state instead of changing location. contents() lists what a host can open; events load, state, contents and theme keep it current. Options since, sinceLabel and marks set the change baseline; option before an earlier version to compare with. export() returns the picture as a file. Evidence: docs/map-viewer-api.md.


## Relay internals

```mermaid
flowchart LR
  cli["CLI launch and reuse"]
  relayObj["Relay shared state"]
  http["ThreadingHTTPServer"]
  handler["HTTP request handler"]
  scan["scan and safe_join"]
  hub["Hub subscriber queues"]
  watch["Watcher thread"]
  reap["Idle reaper"]
  renders["Renders waiting"]
  themesDir["Themes folder"]
  disk["External map folder"]
  static["Atlas and viewer assets"]
  cli --> relayObj
  cli --> http
  http --> handler
  handler --> scan
  scan --> disk
  handler --> static
  handler --> hub
  watch --> scan
  watch --> hub
  relayObj --> watch
  relayObj --> reap
  relayObj --> renders
  handler --> renders
  handler --> themesDir
```


## Details


### <a id="cli"></a>CLI launch and reuse

serve_maps.py resolves --maps-dir or AVAGAHANA_MAP_DIR. Probes existing matching root; otherwise tries ten ports starting at 18300. Detached child by default, foreground optional. One-line STATUS/URL or ERROR output is a skill contract.


### <a id="relayObj"></a>Relay shared state

Holds root paths, capabilities, last_request, tree_state, stopping Event and Hub. Runtime state stays in memory (with each map's earlier version from show --before); no server-side record of what a reader has seen.


### <a id="handler"></a>HTTP request handler

GET info/ping/tree/map/events/themes/theme-file/before and static files. POST show/render/open/shutdown, and a page's render claim and answer. show validates path and fields then broadcasts without storing the pointer. open uses webbrowser for allowed schemes. Capability flags can forbid open and shutdown.


### <a id="renders"></a>Renders waiting

POST /api/render checks the fields, sends a render event (with how many pages listen) and waits: a page claims it within 3 s (else status none) and answers within 30 s (else 504). The first claim wins; a claimer quiet for 5 s may be replaced. Nothing is kept once it is answered. Evidence: serve_maps.py Renders.


### <a id="themesDir"></a>Themes folder

<maps folder>/.themes/: <id>.json per theme, settings.json and font files. Hidden from the map list. read_themes serves them; theme_file reads only regular unlinked font files in that folder; pack.py uses the same reader. safe_files.py opens directory-relative, no-follow handles and performs atomic theme writes. theme_style.py reads the shared targeted CSS policy and normalizes themes. runtime.py enforces Python 3.9+; tests also run on 3.15. The relay keeps its 127.0.0.1 listener and local single-user scope. Evidence: serve_maps.py read_themes, theme_file; relay-server/themes.py.


### <a id="scan"></a>scan and safe_join

Lists only .md/.mmd non-hidden files and computes tree state from metadata. safe_join confines resolved paths beneath the selected root, including traversal/symlink containment checks. Evidence: serve_maps.py.


### <a id="hub"></a>Hub subscriber queues

Thread-safe subscribers each receive a queue. Broadcast returns number delivered, which /api/show reports. Closing sends stream termination to subscribers.


### <a id="watch"></a>Watcher thread

Scans about once a second only while at least one event client listens. Changes broadcast tree state; an open stream counts as activity. Initial tree event and 15-second keep-alives maintain streams.


### <a id="reap"></a>Idle reaper

Default 240 idle minutes; active requests and open pages prevent idle termination. shutdown closes streams and ends server. Evidence: run() and Relay.watch().


### <a id="http"></a>ThreadingHTTPServer

Bound to 127.0.0.1. Host must be loopback host/port; POST Origin when present must match. Request timeout 10 seconds. Responses use no-store, nosniff and self-only CSP. Static types are allow-listed.


## Author check show

```mermaid
sequenceDiagram
  actor agent as AI agent
  participant skill as Map skill
  participant files as Map files
  participant checker as Format checker
  participant relay as Relay server
  participant atlas as Atlas
  participant viewer as Viewer
  agent->>skill: Invoke map workflow
  skill->>files: Write Markdown
  skill->>checker: Run check_map.py
  checker-->>skill: OK or problems
  loop Fix until valid
    skill->>files: Revise map if needed
    skill->>checker: Recheck revised text
  end
  skill->>relay: Start or reuse and show pointer
  relay-)atlas: SSE show event
  atlas->>relay: Read map
  relay-->>atlas: Markdown text
  atlas->>viewer: load then setState
```


## Plays over

- #avagahana-architecture : Authoring

## Render for a document

```mermaid
sequenceDiagram
  actor agent as AI agent
  participant cli as render.py
  participant relay as Relay server
  participant page as Atlas page
  participant hidden as Hidden viewer
  agent->>cli: Picture of a map for a document
  cli->>relay: POST api/render
  relay-)page: SSE render event
  page->>relay: Claim it
  relay-->>page: Claimed
  page->>relay: Read map, unless a draft brings its text
  relay-->>page: Markdown text
  page->>hidden: mount with state, load, export
  hidden-->>page: SVG or PNG and report
  page->>relay: POST the answer
  relay-->>cli: The file
  cli-->>agent: STATUS=rendered FILE
```


## Details


### <a id="hidden"></a>Hidden viewer

The shared map-viewer/render-map.js helper mounts an offscreen viewer for one render and destroys it afterward; atlas/render.js keeps source/claim/answer transport: the reader's viewer, its place and marks, never move. No headless browser: the open page draws. Evidence: atlas/render.js; map-viewer/render-map.js; docs/relay-server-api.md.


## Live reload

```mermaid
sequenceDiagram
  actor writer as Agent or editor
  participant disk as Map folder
  participant watch as Relay watcher
  participant hub as Event hub
  participant source as Atlas source
  participant app as Atlas app
  participant render as Viewer
  writer->>disk: Save file
  loop About once a second with subscribers
    watch->>disk: Scan metadata
  end
  watch->>hub: Broadcast changed tree state
  hub-)source: SSE tree event
  source->>app: onChange
  app->>source: list
  source-->>app: Current paths and metadata
  opt Shown map metadata changed
    app->>source: read shown path
    source-->>app: Updated text
    app->>render: load same path
    render->>render: Preserve place and compare seen baseline
  end
  Note over source: SSE failure uses polling; show pointers require the event channel
```


## Viewer load lifecycle

```mermaid
stateDiagram-v2
  direction LR
  state "Mounted" as Mounted
  state "Ready to load" as Ready
  state "Parsing and preparing" as Loading
  state "Displaying map" as Displaying
  state "Previous map or empty view with problems" as Rejected
  state "Destroyed" as Destroyed
  [*] --> Mounted
  Mounted --> Ready : assets and theme ready
  Ready --> Loading : load text
  Loading --> Displaying : usable model
  Loading --> Rejected : fatal map problem
  Rejected --> Loading : corrected text
  Displaying --> Loading : new path or live reload
  Displaying --> Displaying : state and interaction
  Ready --> Destroyed : destroy
  Displaying --> Destroyed : destroy
  Rejected --> Destroyed : destroy
  Loading --> Destroyed : destroy
  Destroyed --> [*]
```


## Details


### <a id="Loading"></a>Conceptual lifecycle

These are explanatory states derived from mount/load/destroy behavior, not literal enum values. Evidence: viewer.js load and public object; docs/map-viewer-api.md. Same-path loads preserve focus, selection and open branches; a new path initializes a new place.


### <a id="Rejected"></a>Recoverable map errors

Fatal parse errors leave the previous map displayed and report map problems. Theme/host issues are also events and console messages; default showProblems displays map issues. Corrected input can be loaded again.


## Scenario: Edit and recover

- [*] --> Mounted : Host calls mount.
- Mounted --> Ready : Initial assets become ready.
- Ready --> Loading : First Markdown arrives.
- Loading --> Displaying : Parsed map draws.
- Displaying --> Loading : A rewrite arrives at the same path.
- Loading --> Rejected : Invalid map reports a problem and keeps the old drawing.
- Rejected --> Loading : Agent fixes the text.
- Loading --> Displaying : Updated map is shown.

## Object ownership

```mermaid
flowchart LR
  file["File model: main diagram and parts"]
  diagram["Diagram part"]
  node["Node: parent, children, note"]
  view["View: name, relations, optional deploy"]
  relation["Relationship or join"]
  deployment["Deployment: names, root, byId, relations"]
  sequence["Sequence payload"]
  message["Message"]
  note["Note: heading and body"]
  file -->|parts Map values| diagram
  diagram -->|root and byId| node
  diagram -->|views array| view
  view -->|relations array| relation
  view -->|optional deploy| deployment
  diagram -->|optional sequence| sequence
  sequence -->|participants| node
  sequence -->|messages and step.msgs| message
  node -->|optional note| note
  relation -->|optional note| note
  message -->|optional note| note
  click relation "#logical-map-model"
  click message "#logical-map-model"
```

## Details

### <a id="file"></a>The main diagram is the file model

parseMap returns the first diagram's model, enriched with a parts Map containing the further diagram models. The file and its main diagram are not two separately stored records. A further part has anchor and title. Evidence: model/map.js parseMap and parsePart.

### <a id="diagram"></a>Ownership is not an equality join

root and byId refer to node objects; views contains view objects; a view contains its relations and may carry a deployment object. These are JavaScript collections and object references, not foreign-key columns. They belong in this ownership picture, not on invented column joins in the ER picture. The first diagram's view and node IDs are scoped to that diagram; they are not global database keys.

### <a id="sequence"></a>Sequence payload and linked indexes

A sequence diagram part holds sequence.participants, sequence.messages, sequence.steps and sequence.groups. Steps refer to message objects through msgs. A box diagram's separate sequences index holds anchor/view/title descriptors for sequences that play over it. State and ER scenarios compile into synthetic sequence parts. Evidence: diagrams/sequence/parse.js and model/map.js addWalks/linkSequences.

### <a id="deployment"></a>A deployment is attached to a view

The built deployment has names, root, byId and relations. A view's deploy property holds that object; its environment names are not a stored environment primary-key column. Node copies preserve the diagram's IDs in a different placement. Evidence: model/deployments.js buildDeployment and model/map.js.

### <a id="note"></a>Notes have several possible owners

attachNotes creates a note with heading and body and assigns it to its target's note property. Targets can be nodes, identified relationships/joins, sequence messages or deployment infrastructure. There is no note owner ID field or note primary key. Evidence: model/sections.js attachNotes.

## Logical map model

```mermaid
erDiagram
  NODE {
    string id PK "grain"
    string label
    object parent
    array children
    string plan
  }
  RELATION {
    string eid UK
    string from FK
    string to FK
    string label
    array fromColumns
    array toColumns
    boolean cross
  }
  MESSAGE {
    int i PK "grain"
    int num
    string from FK
    string to FK
    string connectionId FK
    boolean back
    boolean self
  }
  NODE:::master
  class RELATION,MESSAGE transaction
```

## Relations

- RELATION.from relation-source@}o--|| NODE.id : starts at
- RELATION.to relation-target@}o--o| NODE.id : has local target
- MESSAGE.from message-source@}o--|| NODE.id : sent by
- MESSAGE.to message-target@}o--|| NODE.id : received by
- MESSAGE.connectionId message-connection@}o--o| RELATION.eid : selects when present

## Perspective: Message routing

- message-connection
- relation-source
- relation-target
- message-source
- message-target

## Scenario: Resolve a message | Message routing

- MESSAGE message-connection@--> RELATION : A generated scenario message carries connectionId, selecting a declared connection by eid in its selected view. Ordinary messages can omit it.
- RELATION relation-source@--> NODE : Follow that connection's source ID within its diagram.

## Details

### <a id="NODE"></a>IDs are scoped, not global database keys

This picture shows actual ID-bearing fields in the in-memory model, not a SQL schema or a serialization contract. An ER group (subgraph) is a node too, with no columns and its tables as children. byId indexes nodes by id within one diagram. A sequence's from/to IDs identify its participant nodes. A Plays over link validates corresponding participant IDs in a selected target diagram and view. Matching IDs from unrelated diagrams is not a valid join. The PK and UK marks describe uniqueness within those owning scopes; no new scope-key fields are implied.

### <a id="RELATION"></a>Optional identity and local versus cross-map targets

from is a source node ID in the owning diagram. For a local connection, to is a target node ID in that same diagram. A cross-map relation instead stores a map path and optional node fragment in to, so that end has zero matching local nodes. eid is optional on native Mermaid relationships; explicit column relationships have stable IDs. An ID reused in another view refers to the same connection, not a second definition. fromColumns and toColumns store the optional column lists used by the new ER format.

### <a id="MESSAGE"></a>Message identity is i, not its displayed number

i is the message's zero-based position in sequence.messages and is unique within that sequence. num is a display number: a call and its reply can share it, so num does not identify a message. Generated state/ER scenario messages may have connectionId; normal sequence messages can omit it. Evidence: diagrams/sequence/parse.js numberMessages and model/map.js addWalks.

### <a id="message-connection"></a>A selected connection is optional

For an ID-bearing generated scenario step, MESSAGE.connectionId resolves to RELATION.eid in the scenario's selected view. Some source connections have no eid, and ordinary sequence messages carry no connectionId. The relationship is therefore optional at the connection end, not a claim that every message references exactly one identified relationship. The owning diagram and selected view provide the lookup scope; the model does not store invented diagram_id or view_id columns.

#### Endpoint equality does not establish relationship identity

Within a specific Plays over target diagram and view, equal from/to IDs can find candidate directed relationships. Multiple relationships can have those same endpoints, so this two-column comparison finds candidates, not a unique foreign-key relationship. Reverse traversal also reverses the endpoint comparison; this example compares only the directed case. Use connectionId when a scenario selects one identified connection exactly.

## Plugin and quality

```mermaid
flowchart LR
  root["Repository plugin root"]
  claude["Claude manifests and catalog"]
  codex["Codex manifest and catalog"]
  skillShared["skills/map"]
  runtime["Shared runtime directories"]
  docs["Contract documents"]
  check["scripts/check.sh"]
  samples["check_samples.py"]
  browserTests["browser_tests.py"]
  differential["differential.py"]
  serverTests["test_server.py"]
  claude --> root
  codex --> root
  root --> skillShared
  root --> runtime
  skillShared --> docs
  check --> samples
  check --> claude
  check --> codex
  browserTests --> runtime
  differential --> samples
  differential --> runtime
  serverTests --> runtime
```


## Details


### <a id="root"></a>Repository plugin root

Current packaging installs the complete root for both clients. There is no deploy bundle or generation step for the plugin; the npm package for shared map pages is built by scripts/build_npm.py and published by GitHub Actions when a release is tagged (.github/workflows/publish.yml). Evidence: docs/deploy-targets.md and root .claude-plugin, .codex-plugin, .agents/plugins manifests.


### <a id="check"></a>scripts/check.sh

Dependency imports, forbidden terms from an external file, example/problem samples, emoji forms (check_emoji.py: no character a system may draw as an emoji), plugin structure and one version (check_version.py: both plugin.json files, map-viewer/version.js and the changelog's latest heading agree; no marketplace entry has one). Runs Claude plugin validation when CLI exists. Repository rule requires this before each commit.


### <a id="samples"></a>check_samples.py

Every example must pass with no problems at all, warnings included (the viewer's contract test holds them to none too); every coded problem has a sample; fixtures assert expected code sets. Viewer browser tests mirror this catalog. Evidence: scripts/check_samples.py; format/samples/; format/problems.json.


### <a id="browserTests"></a>browser_tests.py

Browser contract and scene snapshot runner. Covers viewer and atlas pages, map format agreement and scene output. These tests are available verification infrastructure; this map does not claim to have rerun them. Evidence: scripts/browser_tests.py; map-viewer/test/; atlas/test/.


### <a id="differential"></a>differential.py

The checker held to the viewer (WO-70): the repo's maps and seeded variants of them (ids swapped, heading case and spaces, a line dropped or doubled, a section doubled, a heading naming something the map lacks) go through check_map.check() and, in headless Chrome, the real parseMap with every walkthrough stop opened through the viewer's public state. A map the checker passes fails the run if the viewer throws, cannot open a stop, or reports a code the checker does not (side: viewer codes excused); a checker crash fails it too. Maps the checker fails while the viewer shows them are listed, never failed. scripts/validate.sh runs 1,000 variants; --full runs every one. Evidence: scripts/differential.py; map-viewer/test/differential.js; format/problems.json.


### <a id="serverTests"></a>test_server.py

Standard-library server endpoint, security guard, SSE, capability and CLI lifecycle tests. Evidence: relay-server/test_server.py.


### <a id="docs"></a>Contract documents

docs/map-format.md, map-viewer-api.md, map-source.md and relay-server-api.md define seams. Deliberate contract changes require a Contract entry in CHANGELOG.md. Sources and checked implementation take priority over historical planning text.


## Validation boundaries

```mermaid
flowchart LR
  author["Agent authored text"]
  pythonCheck["Python checker"]
  catalog["Problem code catalog"]
  jsParse["Viewer parser"]
  problemUI["Problem UI and events"]
  httpGuard["HTTP and path guards"]
  notesSafe["Safe DOM notes"]
  checks["Dependency checks"]
  author --> pythonCheck
  pythonCheck --> catalog
  author --> jsParse
  jsParse --> catalog
  jsParse --> problemUI
  author --> httpGuard
  author --> notesSafe
  checks --> jsParse
```


## Details


### <a id="pythonCheck"></a>Python checker

check_map.py plus check_common.py, check_state.py, check_er.py, check_scenarios.py. check_map.seq_names lists a map's sequence and scenario names for render.py. It checks the opening walk line, warns on walkthroughs with no opening walk (opening-walk-missing), and warns about a flowchart box no relation view draws (box-in-no-view) and a walkthrough stop with more than 30 boxes (walkthrough-stop-large). Strict problems fail; ignored Mermaid styling/unsupported presentation syntax can produce passing warnings. It also resolves cross-map references from map location upward.


### <a id="jsParse"></a>Viewer parser

Independent browser parser, not a call to Python. Same format and problem catalog, checked with fixtures. Large maps over 5000 nodes warn but still draw; label limits are 150 per line and 1000 total. Evidence: model/map.js, labels.js.


### <a id="problemUI"></a>Problem UI and events

Problem shape contains level, source, code, message, where. Map issues show by default (a packed snapshot sets showProblems none, for its readers); host/theme issues log and emit events unless showProblems all is chosen. Evidence: problems.js; docs/map-viewer-api.md.


### <a id="httpGuard"></a>HTTP and path guards

Relay refuses hidden/traversal paths, wrong Host/Origin and disallowed link schemes. Viewer is independent of these guards and can be embedded without relay. Evidence: serve_maps.py.


### <a id="notesSafe"></a>Safe DOM notes

Map text is rendered as safe text and supported elements. Raw HTML never enters notes; allowed links pass through host callbacks. This is distinct from the viewer own static chrome HTML. Evidence: notes.js; chrome.js.


### <a id="checks"></a>Dependency checks

scripts/check.sh enforces import boundaries, the absence of API URLs in viewer files and no emoji-capable characters. It does not enforce every documented behavior with static checks; contracts and browser tests cover additional seams.

