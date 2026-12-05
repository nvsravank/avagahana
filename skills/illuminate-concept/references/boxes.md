# Box diagrams (`flowchart`)

A system: boxes inside boxes (`subgraph … end`) and arrows between them. Layouts: Boxes,
Layers (and the List outline); `## Layout: layers` after the block opens it in Layers
(the report's `layouts` scores both: `render.md`). Subgraphs are the only "inside" a flowchart has; an arrow never means
"belongs to".

## Direction

- The first line sets the top level: `flowchart LR` reads left to right (pipelines, C4
  context and container pictures), `flowchart TB` top to bottom (layer diagrams).
- The inside of top-level boxes runs left to right whatever the first line says; each
  level further in turns 90 degrees. Children with no arrows between them line up
  across the way their box's arrows travel.
- `direction TB` / `direction LR` inside a subgraph overrides it for that box, and its
  children follow it whether or not they have arrows between them. Leave direction
  lines out unless the default looks wrong.

## Crossing arrows

Only when the person says the arrows tangle, or the report (`render.md`, "Check it")
shows crossings that are a large share of a small picture's arrows: read `crossings.md`
(the order of lines, and a draft script that tries orders). A few crossings among many
arrows are usually the best the picture allows: leave them.

## C4 levels and drilling in

- Put every level in one file, one subgraph level per C4 level: people and outside
  systems at the top, the system as a box, containers inside it, components inside
  those. The expand button's "one level" is then the context picture, "two levels" the
  containers, and drilling into a container (double-click) its components, with the
  real other ends of its arrows faded round it. Keep one system box at the top.
- Built-in classes: `person` and `external` draw as figures (a large icon, the label
  under it), `database` as a database: `class psp external`.

## Perspectives: what each picture shows

- The arrows inside the block are the default view ("Relations"); it is not "all".
- A **perspective** is a filtered view: a `## Perspective: <name>` section listing some of
  the diagram's arrows. It shows only the boxes those arrows use (and the boxes round
  them), laid out again.
- Use a perspective when the diagram has more arrows than one point needs, or to show one
  concern: synchronous calls in the block, events only in `## Perspective: Events` (the
  messaging boxes then appear only there). There is no "All" view, by design.
- Perspective lines: `- from --> to : label`, with Mermaid's arrow operators.
- Every walkthrough stop on a box diagram is its own perspective, made for that stop,
  except an opening stop that shows the whole picture.

A perspective can also say which boxes start open, after its arrow list:

```markdown
#### Perspective options
- Open: services, outside
- Focus: platform
```

- `Open` names boxes (subgraph ids). They and the boxes round them start open; every other
  box starts closed, and so do boxes inside an open one unless named.
- `Focus` drills into one box first; `Open` boxes must then be inside it. Leave Focus out to
  show the whole diagram.
- These apply each time the reader enters the perspective, including a walkthrough's
  Previous, Next and Return; opening boxes by hand afterwards is the reader's own.
- Fewer arrows do not always make a readable picture: verify each perspective
  (SKILL.md, "Verify the picture").

## Arrows and labels

- Operators carry meaning: `-->` a call, `-.->` asynchronous or an event, `==>` the main
  path, `--o` / `--x` other ends, `<-->` both ways. Labels: `-->|label|` in the block,
  `: label` in a perspective line. Keep labels short; they take room in the gaps. `<br>` gives
  a second line (a protocol under the verb: `reads<br>JDBC`); only two are drawn.
- A note on an arrow: give it an id (`orders e1@-->|charges| payments`, or on a
  perspective line `- retry e3@-.-> notify : resend`) and key a `## Details` entry by it. One id per
  arrow, never the same as a node's.
- Several arrows between one pair of drawn boxes merge into "N links" and show no
  notes, so note the arrows that stay single.
- Colour a line only where colour means something: `class e1 money`, or `:::money` at
  the end of a perspective line, and give the class a meaning in `## Classes`
  (`- money : - : Money moves`) so the key lists it under "Lines".

## Classes and looks

- A class names a meaning (person, database, queue, service), never a colour; the theme
  colours it. `## Classes` lines: `- name : icon : Label` (`-` for no icon). A class flows
  down into a box until a node names its own.
- `class a,b,c name` gives one class to several ids (commas, no spaces). One class per
  line; two classes for a node are two lines.
- `classDef` styles that are used: `stroke-dasharray` (`6 4` dashed, `2 3` dotted),
  `stroke-width`, `opacity`. `stroke-width: 0` removes a box (no border, no fill): use it
  for a group that only arranges, like a row of people on top. Colours, fonts, `style`
  and `linkStyle` are ignored.
- Shapes: `{"…"}` decision (keep its text short), `[("…")]` database, `[["…"]]` queue or
  subroutine, `(["…"])` stadium. Icons for flowchart nodes go in `## Node icons`
  (`- db : ph database`; any `ph <name>` from the Phosphor set), sparingly.
- Cloud infrastructure (AWS, Azure, Google Cloud icons, main icons, the Poster look):
  read `cloud.md` before drawing a deployment or infrastructure diagram.

## Layer diagrams

- `flowchart TB` with one top-level subgraph per layer (People, Channels, Edge,
  Services, Data, Outside). The Layers layout makes every row as wide as the widest; layers
  with no arrows between them share a row.
- People across the top: `subgraph people [People]`, `classDef plain stroke-width: 0`,
  `class people plain`, and the people themselves `class … person`.
- Layers stacks only the top level: a single top-level system box draws as one
  band. For a layer picture, make the layers themselves the top-level subgraphs.
- Name a layer for its responsibility in this system (what the parts in it do for the
  layer above), in the reader's words, not after folders, packages or frameworks.
  Every node in a layer shares that responsibility; a node that fits two layers is two
  parts, or the layers are drawn wrong.
- Give each node a role through a class (`person`, `external`, `database`, or a
  meaning of your own in `## Classes`, such as `service`, `queue`, `job`): the key then
  reads as the cast of the picture. Keep the class list short and the same across the
  map's diagrams.
- Arrows should mostly run down the layers. Many arrows going back up, or skipping
  layers, mean the layers are not the real ones: regroup before drawing.

## Several diagrams in one file

- Further Mermaid blocks, each under its own heading (`## Orders service components`).
  Link a node into one with `click orders "#orders-service-components"` (the heading's
  GitHub anchor). One node may open several: one `click` line each. Every further
  diagram must be reachable from the first by such links.
- The sections after a block belong to that diagram; `## Classes` of the first diagram
  hold for all.
- A node that opens diagrams deserves a note saying what it is and why to look inside.
  In a note, `[title](#heading-anchor)` links to another diagram of the file.

## Deployments: `## Deployment: <env>`

- After the diagram, a flowchart block per environment
  (`## Deployment: Staging, Test` when they are the same).
- Name the diagram's services by bare id, no label (a label makes a new box); what is
  inside them comes along. Infrastructure is subgraphs or labelled nodes with new ids.
  Leave people and outside systems out: what is not named stays put.
- Draw arrows only between infrastructure (`rds -.->|copy| snap`).
- Read the warnings: an unknown id is a renamed node, and a node placed in one
  environment but not another is drift.
- A load balancer between the customer and the cluster makes arrows detour round it:
  leave it out, or put it inside the cluster box.

## Pitfalls

- Everything in the default view makes a dense picture: split it into perspectives.
- An arrow label wraps at 40 characters, two lines at most (the rest is cut with …). In a
  left-to-right picture the longest label in a gap sets its width; top to bottom, each
  labelled arrow in a gap can add a row. Keep labels to a verb or two.
- A whole big map at fit shows names as bars too small to read: give the reader a
  perspective, or move their page to a box with `--focus`.
- A node's page already draws its arrows, perspectives and environments: a note is for what
  the pictures cannot say.
