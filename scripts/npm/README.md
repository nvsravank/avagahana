# avagahana

Read-only viewer for [Avagahana](https://github.com/nvsravank/avagahana) maps: diagrams an
AI agent writes as Markdown text. Plain ES modules, no build step, no dependencies.
This package is the viewer only; the agent skills, the atlas and the map checker are in
the repository.

## On a web page

```html
<div id="map" style="position:fixed;inset:0"></div>
<script type="module">
  import { mount } from 'https://cdn.jsdelivr.net/npm/avagahana@{{version}}/index.js';
  mount(document.getElementById('map'), { text: mapText, path: 'map.md' });
</script>
```

The viewer loads its stylesheet, icons and fonts from beside `index.js`.

## Where a page may not fetch files

Some hosts (a Claude artifact, for one) let a page import modules from a CDN but not
fetch files from it. There, use `artifact.js`: it loads the same files as modules
(`text/`) and mounts the map with them.

```html
<div id="map" style="position:fixed;inset:0"></div>
<script type="module">
  import { mountMap } from 'https://cdn.jsdelivr.net/npm/avagahana@{{version}}/artifact.js';
  mountMap(document.getElementById('map'), { text: mapText, path: 'map.md' });
</script>
```

## Following new versions

`avagahana@0.3/latest.js` has the same `mountMap` and follows the newest 0.3.x release. It
loads the rest of the viewer from its own exact version, so one page never mixes two
releases. From 0.3.9 on, a patch release only adds to the map format and to `mountMap`;
anything else is a new minor version (0.4.0), which such a page does not pick up. Import
an exact version, as above, for a page that must not change.

## Licences

- Code: MIT (`LICENSE`).
- Icons: Phosphor Icons, MIT (`vendor/phosphor/LICENSE`).
- Fonts: Atkinson Hyperlegible Next, SIL Open Font License 1.1 (`themes/default/fonts/OFL.txt`).
- Cloud icons: the official AWS, Azure and Google Cloud architecture icons in
  `vendor/aws`, `vendor/azure` and `vendor/gcp` (and their copies under `text/vendor/`),
  unchanged, used only in architecture diagrams to stand for the vendor's own products.
  They are not covered by the MIT licence; they belong to their vendors and are used
  under the vendors' terms (see the `NOTICE.md` in each folder).
