# State diagrams and ER diagrams

## State diagrams (`stateDiagram-v2`)

How one thing changes over its life (an order, a job, a connection). Drawn as boxes:
states are boxes, composite states hold boxes, transitions are the arrows.

````markdown
```mermaid
stateDiagram-v2
  direction LR
  state "Awaiting payment" as Pending
  [*] --> Pending
  Pending --> Charging : submit
  Charging : entry / call the gateway
  state check <<choice>>
  Charging --> check
  check --> Paid : ok
  check --> Retrying : declined
  Retrying --> Charging : retry
  Paid --> [*]
  note right of Retrying : Same key every try
```
````

- `state "Label" as Id` for a readable name; `Id : text` adds a line under the name.
- `[*]` is the start (as a source) or an end (as a target). `<<choice>>`, `<<fork>>`,
  `<<join>>` are the only marks.
- `state X { … }` is a composite state; `--` inside splits it into concurrent regions.
- The checker warns about a state no path reaches and one no transition leaves that is
  not an end: read those, they are often the bug being explained.
- No `click` in a state diagram: link a state to another diagram with a link in its
  note (`[Retry rules](#retry-rules)`).

## ER diagrams (`erDiagram`)

A data model, drawn as tables in one of three layouts: **Hubs** (hub and spoke, the
default: one or two facts with their dimensions), **Flow** (columns along the foreign
keys: chains and transactional schemas) or **Balanced** (spread by distance: several
facts, no hubs, large schemas). Choose with the numbers, below ("Choose the layout").

````markdown
```mermaid
erDiagram
  ORDER_LINE }o--|| DATE : "ordered on"
  ORDER_LINE }o--|| PRODUCT : sells
  ORDER_LINE["Order line"] {
    bigint order_line_key PK
    int order_id "grain"
    int line_no "grain"
    int date_key FK
    decimal net_amount
  }
  ORDER_LINE:::fact
```
````

- Relationships `A <left><line><right> B : label`: `|o` zero or one, `||` exactly one,
  `}o` zero or more, `}|` one or more (mirrored on the right). `--` identifying, `..`
  not. Mermaid's word forms are not read.
- Columns: `type name [PK, FK, UK] ["comment"]`. The comment `"grain"` marks the
  columns that together say what one row is; mark it, readers rely on it. `string?`
  marks a type that may be empty. Names are plain words: no quotes, no spaces (Mermaid
  and GitHub reject them). The table's label (`ORDER["**Order**<br>_line_"]`) and
  comments may use `**bold**`, `_italic_` and `<br>`.
- **Say what each table is with a class.** The viewer guesses nothing: a table with no
  class is drawn in one plain colour. Six table classes are built in, each with its own
  colour and key label, so no `## Classes` line is needed:
  - warehouse (OLAP): `fact` (a measured event, one row per grain), `dimension` (what
    facts are described by), `bridge` (links two tables many-to-many);
  - application (OLTP): `master` (core things that last: customer, product),
    `transaction` (business records: order, order line, payment), `lookup` (code lists:
    country, currency, status; drawn muted).

  One per table (two is a checker error); it wins over the table's other classes. Class
  every table when the kinds matter; `class A,B,C transaction` does several at once.
- **Group tables by subject area with `subgraph`.** ER diagrams take Mermaid's
  `subgraph id [Title]` ... `end` (Mermaid 11.17+), as flowcharts do; groups nest. The
  reader sees a frame that closes like a box, its tables' lines then meeting the closed
  group. A table belongs to the group it is first named in, so declare it inside. Draw
  no relationship to a group and write no `direction` inside one (checker warnings).

  ```
  subgraph orders [Orders]
    ORDER["Order"] {
      int id PK
    }
    ORDER_LINE["Order line"] {
      int order_id FK "grain"
    }
  end
  ```
- **Crossing lines: only table order works.** Reordering columns does not untangle
  lines: the viewer draws each table's foreign keys in the order their lines leave it,
  in each view (the whole diagram, a join view, a table opened on its own), so write
  columns in the order that reads best and leave them. The order of the tables does
  move the picture (tables with as many relationships as each other are placed in the
  order they are written). When the lines tangle, try table orders as for box diagrams
  (`crossings.md`: when, and the draft script), with each layout and
  each perspective. SQL query layouts follow dependency columns instead.
- **Write a layout in the first Write, from the schema's shape** (the last lines of this
  item), then **check it with the numbers** before the walkthrough. After writing the
  diagram, render it with `--report` (or `draft_report()`): the report's `layouts` gives
  each layout (`hubs`, `flow`, `balanced`) its `crossings`, `linesBehind`, `overlaps`,
  `groupOverlaps`, `cutLabels`, `smallestText` and `aspect`. Pick the one with fewest
  crossings, then fewest lines behind tables, then the aspect nearest 1 (square), and
  write it as a section line after the block: `## Layout: balanced`. Leave it out when
  `hubs` wins (the default). If the map has a walkthrough, write it after; give a stop its own `Layout:`
  only where that stop's part of the schema reads clearly better in another layout
  (`walkthroughs.md`). Say in the text which layout you chose and why, in a few words
  ("Balanced: 3 crossings against Hubs' 5").
  The shape, and the choice when no page can draw it (`STATUS=none`, or the server
  cannot start): several facts
  sharing dimensions, no clear hub, or 30 tables and more: `balanced`; a chain of
  foreign keys (customer, order, order line, shipment): `flow`; one or two facts with
  their dimensions: leave Hubs.

## Scenario: `## Scenario: <name>`

A path told as a story over a state or ER diagram: how an order gets stuck, how a query
joins its tables. After the diagram's block, a step per line:

```
## Scenario: Payment fails twice

- [*] --> Pending : The order is placed and waits for payment.
- Pending --> Charging : The shopper submits the card.
- Charging --> check : The gateway answers.
- check --> Retrying : Declined. The order waits and tries again.
```

- A step is a transition of the state diagram, its way round, or a relationship of the
  ER diagram, either way. Each step should start where the last ended.
- In an ER scenario, a step onto the many side of a relationship is marked "Rows multiply
  here": use scenarios to show where a join fans out.
- Play it like a sequence: its `seq` is `<diagram anchor>-scenario-<scenario name anchor>`,
  where the first diagram's anchor is its `# Title`'s (`# Order states` with the scenario
  above: `order-states-scenario-payment-fails-twice`):
  `show.py "<map>" --seq order-states-scenario-payment-fails-twice --step 1`.

## Column relationships and perspectives

When the columns are known (the user gave them, or you read the schema), always say which
column joins which: the relationship lines in the Mermaid block connect tables only, so
without `## Relations` the reader cannot see the join. Keep Mermaid valid: put column
connections outside its block, one line per relationship of the block.

```markdown
## Relations
- ORDER.customer_id order-customer@}o--|| CUSTOMER.id : placed by
- PAYMENT.order_id payment-order@}o--|| ORDER.id : pays

## Perspective: Payment by customer
- order-customer
- payment-order

## Scenario: Follow payment | Payment by customer
- PAYMENT payment-order@--> ORDER : Follow the declared relationship.
- ORDER order-customer@--> CUSTOMER : Find the customer.
```

- Declare every table and column in Mermaid. `TABLE.(a,b)` pairs with `TABLE.(x,y)` by
  position. The operators carry the model's real cardinality.
- A perspective of an ER diagram lists relationship ids from `## Relations` (`- id`), each
  id unique in the diagram. It holds only relationships the model really has, never a join
  one query happens to use: a query's joins belong in its `## Query:` section
  (`sql-queries.md`). Never invent a relationship to show a join.
- A perspective can choose the columns it starts with, even hiding keys; the rest stay a
  click away. It may then list tables alone, with no relationships:

  ```markdown
  #### Perspective options
  - Columns: ORDER.customer_id, CUSTOMER.id, CUSTOMER.name
  ```
- Notes use the usual `### <a id="id"></a>Title` anchors.
- A table of up to 15 columns shows them all. Above 15, primary keys, grain, foreign keys
  and connected columns always show; every connection meets its own column.
- Give scenario steps explicit ids when two relationships join the same tables: the checker
  rejects an ambiguous, missing or out-of-perspective step.

## Explain SQL

Explain a query with a flowchart `## Query:` that uses this ER diagram as its table
definitions: read `sql-queries.md`. Keep the original SQL; never rewrite it or drop a
predicate to make it draw.
