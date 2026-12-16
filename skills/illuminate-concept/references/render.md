# A picture for a document, slide or PDF

The reader's open atlas page draws the picture: no headless browser. It draws it in a
hidden second viewer, so what the reader sees never moves. SVG or PNG only; a PDF is
yours to make from them.

```bash
python3 "<plugin root>/relay-server/render.py" "<Topic>/<Name>.md" --maps-dir "<maps folder>" --out "<file>.svg" [options]
```

It prints:

- `STATUS=rendered FILE=... [REPORT=...] [WARNING=...]`: the file is written. A `--seq` the
  map does not have is drawn without it; the warning lists the names it has (a scenario is
  `<diagram anchor>-scenario-<name>`).
- `STATUS=none URL=...`: no page is open. Open the URL (or give it to the user), then
  run it again.
- `STATUS=not_running`: start the server first (`serve_maps.py`, as for showing a map).
- `STATUS=failed ERROR=...`: a bad map path, node id or flag, or the page could not draw it.
- The server cannot start (`serve_maps.py` prints `ERROR=...`): no picture can be made
  here. Say so and give the map file; never make a snapshot or an HTML page instead.

## What is in the picture

A perspective's options (which boxes start open, its focus) apply first; `--focus`,
`--expand` and `--close` override them, so leave those out to draw the perspective as
written. A walkthrough's exported reading page is described in `walkthroughs.md`.

The same flags as `show.py`, plus the picture's own:

- `--part <anchor>`, `--view <name>`, `--env <name>`, `--focus <id>`, `--layout <layout>`,
  `--colour-by changes` (a map with change marks).
- `--expand N` levels below the top (`--expand all` everything); `--close a,b` boxes
  shown closed.
- `--highlight a,b` these nodes in colour, everything else grey: the part the text
  talks about.
- `--crop <id>` that box and what it connects to, instead of the whole diagram.
- `--seq <anchor> --step N` a sequence (or scenario) at a step; `--seq <anchor> --steps all
  --out <folder>` one file per step (`step-01.svg`, ...), each with its step lit: a
  storyboard. `--steps 3-5` for some.
- `--before <file>` an earlier version of the map: the picture carries the ringed +, ~
  and − marks of what differs; `--edition before` draws the earlier file instead
  (removed things marked), `after` (the default) the map (added things marked). With
  `--report` the report's `changes` lists what changed, in the view drawn and in each view
  and deployment: the findings of a comparison, as data. See `compare.md`.
- `--draft <file>` draws that file in the map's place, on the reader's page but out of
  sight: try a change on a temp file (outside the maps folder) before making it. The
  map path still names the map. For many tries, import `draft_report` from `render.py`
  instead (`crossings.md`).
- `--theme <id>` (see `themes.md`), `--appearance light|dark`, `--look outline|poster`
  (a flowchart's look; default the map's `## Look:` line, else Outline).
- `--width <px>` or `--scale <x>`; `--background none` for a transparent background;
  `.png` (or `--format png` with `--steps`) for PNG. A PNG past the browser's limits
  (16,000 px a side) is scaled down.

The reader's "since you looked" marks and selection are never drawn; change marks
and an earlier version's marks are.

## Check it: `--report`

A screenshot hides cut labels, overlaps and lines on top of each other. `--report`
writes `<file>.report.json` beside the picture:

- `cutLabels`, `overlaps`: fix the map (shorter labels, fewer boxes in a group, another
  view) and render again.
- `crossings.count`: weigh it against `lines`. Many crossings mean the picture needs
  splitting into views or a `--crop`; a few avoidable ones can often be untangled by
  the order of lines (`crossings.md`; ER diagrams: `state-and-er.md`,
  "Crossing lines").
- `touching`: lines closer than 2 px at the output size; a larger `--width` or a
  smaller picture (`--crop`, `--expand`) helps.
- `smallestText.px`: under about 9 px the text will not read in the document; give a
  larger `--width` or a smaller picture.
- `colours`: each box's fill and outline (`stroke`) and why (`category 3`, `class database`), to describe
  the picture in the text ("the databases in teal").
- `linesBehind.count`: lines running behind a box they do not join; `groupOverlaps`:
  group frames over each other or over another group's box (also in `overlaps`).
- `layout` and `layouts`: the layout drawn, and every layout the diagram draws scored
  the same way (`crossings`, `linesBehind`, `overlaps`, `groupOverlaps`, `cutLabels`,
  `smallestText`, `aspect`). Choose the diagram's `## Layout:` from them: fewest
  crossings, then fewest lines behind, then nearest square (`state-and-er.md`, "Choose
  the layout"; for a box diagram Boxes or Layers, for a mind map Mind map or Org chart).

## For a document

- Choose a theme for the document: `themes.py list` gives each theme's name and
  description; pick the one the description says is for documents or the user's brand.
  None fits: the built-in `default`.
- Light appearance for print, unless the document is dark.
- SVG for documents and slides that take it (sharp, editable, every node has its label
  as a title and its id as `data-id`); PNG for anything else.
- Each picture gets a sentence in the text saying what it shows.

## To a phone

The user follows the conversation on another device and asks to see the map there. Send
pictures, never unasked, and only with a tool that sends files to the user; without one
(a terminal), give the files' paths.

- The page is drawn on this machine even with the user away: start the server and open
  the page (SKILL.md step 4). A hidden or background page draws. `STATUS=none` and no way
  to open a page: say so; never send a snapshot instead.
- One PNG per view, perspective or walk stop, never the whole map in one: a phone shows
  about 400 px across. `--scale 2`. A view much wider than tall will not read: send a
  perspective, a `--crop`, or the boxes the point needs.
- A walkthrough: one PNG per stop, drawn as the stop is (its diagram or perspective,
  `--spot` its spotlight, `--seq`/`--step` its step), sent in order with the stop's words
  as the message.
- Caption each picture with what it shows. The user names parts back in words.
- After an edit, send again only the pictures that changed.
- Write the PNGs outside the maps folder.

## Sending a map

- A person who should explore the map (open boxes, switch views, play a sequence) and
  has no atlas: a snapshot, one HTML file that opens from disk with no server.

  ```bash
  python3 "<plugin root>/relay-server/pack.py" "<Topic>/<Name>.md" --maps-dir "<maps folder>" --out "<file>.html" [options]
  ```

  It needs no open page. Options as above (`--part --view --env --focus --layout
  --colour-by --seq --step --theme --appearance`), plus `--since <older file>` to show
  every reader what changed since that version and `--before <older file>` for Before
  and After. It prints `STATUS=packed FILE=... SIZE=...` or `STATUS=failed ERROR=...`.
- A person without the plugin who should open the live map in a browser or chat (a Claude
  artifact): a web page. Only when the user asks to share or publish the map, and only
  with a tool that publishes web pages.

  ```bash
  python3 "<plugin root>/relay-server/cdn_page.py" "<Topic>/<Name>.md" --maps-dir "<maps folder>" --out "<file>.html" [options]
  ```

  The page holds the map's text and loads the viewer, its icons and its font from the
  `avagahana` npm package on jsDelivr, so it is a few KB plus the map: read it, then
  publish it. Options as for a snapshot, without `--theme` (the built-in theme only). It
  follows viewer fixes (patch releases) by itself; `--pin` keeps it on this plugin's exact version.
  It prints `STATUS=written FILE=... SIZE=... NPM=ok|old|missing|unchecked`. `missing`: the
  page would not open; say so and offer a snapshot instead. `old`: the newest viewer on npm
  is older than this plugin; publish, and look that the map draws whole. `unchecked`: no
  answer from jsDelivr; publish and look.
  - Before publishing, tell the user what goes with the map: its file paths, commits and
    evidence, to everyone they share it with.
  - A new page is private to the user; they share it themselves (the agent cannot).
  - After an edit to the map, write the page again and republish it to the same artifact:
    readers' link stays the same. A copy that must not change (a review) is a new
    artifact, written with `--pin`.
  - Unlike a snapshot, the page needs the network: the reader's browser loads the viewer
    from jsDelivr.
- A document or slide: SVG or PNG (above).
- Some email and chat services block HTML attachments: when unsure, send the SVG as
  well. A snapshot is a copy, not a signature: anyone can edit it.
