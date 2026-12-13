<!-- Avagahana map: change it with the illuminate-concept skill -->

# Reading a captured revision

```mermaid
flowchart LR
  atlas[Atlas]
  viewer[Map viewer]
  checker[Map checker]
  atlas embeds@-->|embeds| viewer
  checker -->|checks maps for| viewer
```

## Node icons

- atlas : verified
- checker : verified
- embeds : verified

## Details

### <a id="atlas"></a>Atlas

The atlas hosts the viewer and owns page navigation.

#### Evidence

- Source: [Avagahana](#revision-reviewed)
  - File: atlas/app.js
  - Lines: 1-20
  - Supports: Imports the viewer through its public entry and supplies map sources.

- Source: [Avagahana](#revision-reviewed)
  - File: docs/map-source.md
  - Lines: 1-20
  - Supports: Describes the source interface used by the atlas.

### <a id="checker"></a>Map checker

The standalone checker reads the map format before a map is shown.

#### Evidence

- Source: [Avagahana](#revision-reviewed)
  - File: format/check_map.py
  - Lines: 1-29
  - Supports: Defines the checker command and its validation scope.

### <a id="embeds"></a>Atlas embeds the viewer

#### Evidence

- Source: [Avagahana](#revision-reviewed)
  - File: atlas/app.js
  - Lines: 13
  - Supports: Imports mount from the viewer's public entry.

## Sources

### Repository: avagahana

- Name: Avagahana
- URL: https://github.com/nvsravank/avagahana

The source revision behind this small architectural explanation. The links stay at
that revision even as the repository moves forward.

#### Revision: reviewed

- Branch: master
- Commit: 5ea89a71d2b85c926c9459320d5185e235774d76
- Reviewed: 2026-12-13
