# A whole map in one file

Every part a map of real code has, in the order it goes: the marker, a layer diagram with
roles, an arrow id, `## Node icons` with confidence marks, `## Sources`, a perspective,
notes with `#### Evidence`, a sequence that plays over the diagram, `## Opening walk:` and
a short walk. Copy its shape; draw what your subject has, not every kind shown here. A
map of something not read (a plan, a brainstorm) has no marks, no evidence and no Sources.

Sections belong to the diagram block above them: the sequence's message marks
(`## Node icons`), notes and evidence go after the sequence, never in the first
diagram's sections. `Version control` is `git` (the default, leave it out) or `none`.
A walk stop's `Notes` name ids of that stop's own diagram.

Write the whole map in one Write, then run the checker. The rules for each kind are in
its reference (SKILL.md, "Pick the diagram"); this file only shows how they fit together.

````markdown
<!-- Avagahana map: change it with the illuminate-concept skill -->

# Shop

```mermaid
flowchart TB
  subgraph people [People]
    shopper["Shopper"]
  end
  subgraph channels [Channels]
    web["Storefront"]
  end
  subgraph services [Services]
    api["Orders API"]
  end
  subgraph data [Data]
    db[("Orders DB")]
  end
  subgraph outside [Outside]
    psp["Card provider"]
  end
  shopper -->|buys| web
  web e2@-->|POST /orders| api
  api -->|writes| db
  api e1@-->|charges| psp
  classDef plain stroke-width: 0
  class people plain
  class shopper person
  class psp external
  class db database
```

## Node icons

- api : verified
- e1 : verified
- e2 : verified

## Sources

### Repository: shop

- Name: Shop
- URL: https://github.com/example/shop

#### Revision: shop-reviewed

- Branch: main
- Commit: 0123456789abcdef0123456789abcdef01234567
- Reviewed: 2026-11-29

## Perspective: Payment

- api e1@--> psp : charges

## Details

### <a id="api"></a>Orders API

Checks the basket, stores the order, then takes payment.

#### Evidence

- Source: [Shop](#revision-shop-reviewed)
  - File: orders/api.py
  - Lines: 12-40
  - Supports: Stores the order before charging the card.

### <a id="e1"></a>Orders API charges the card provider

Every charge carries an idempotency key, so a retry never charges twice.

#### Evidence

- Source: [Shop](#revision-shop-reviewed)
  - File: orders/payments.py
  - Lines: 8-31
  - Supports: Sends the charge with the basket id as its idempotency key.

### <a id="e2"></a>Storefront posts the order

#### Evidence

- Source: [Shop](#revision-shop-reviewed)
  - File: web/checkout.js
  - Lines: 55-70
  - Supports: Posts the basket to /orders when the shopper pays.

## Checkout

```mermaid
sequenceDiagram
  actor shopper as Shopper
  participant web as Storefront
  participant api as Orders API
  participant db as Orders DB
  participant psp as Card provider
  shopper->>web: buys
  web->>api: POST /orders
  api->>db: insert order
  loop until paid or two retries
    %% id: m-charge
    api->>psp: charge
    psp-->>api: result
  end
  api-->>web: 201 Created
```

## Plays over

- #shop : Relations

## Node icons

- m-charge : verified

## Details

### <a id="m-charge"></a>charge

The same idempotency key on every try, so the provider charges once.

#### Evidence

- Source: [Shop](#revision-shop-reviewed)
  - File: orders/payments.py
  - Lines: 20-31
  - Supports: Retries the charge twice with the same key.

## Opening walk: Getting around Shop

## Walkthrough: Getting around Shop

Shop sells to shoppers on the web and takes card payments. For an engineer new to it: one
API owns every order, and it is the only part that talks to the card provider.

### Diagram: Shop

Start from the layers: the Storefront calls the Orders API, which owns the database and
the card provider.

#### Stop options
- Title: One API owns every order
- Notes: api

### Sequence: Checkout

A purchase stores the order first, then charges; a declined card is retried twice with the
same key.

#### Stop options
- Title: The order is stored before the card is charged
- Notes: m-charge
````
