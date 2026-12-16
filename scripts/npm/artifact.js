// artifact.js — the npm package's entry for a page that may import modules from this
// package's CDN address but may not fetch files there (a Claude artifact). Written into
// the package by scripts/build_npm.py; it is not part of map-viewer/.
//
// The package carries every file the viewer would fetch (stylesheet, icon indexes, icon
// SVGs, the built-in theme's fonts) a second time as a module under text/ that exports
// its contents (fonts as base64). This hands them to the viewer through its assets
// option and a copy of the built-in theme, the way a snapshot does (snapshot.js), so a
// map page carries only the map. Everything is found relative to this file.
import { mount } from './index.js';
import builtIn from './themes/default/theme.js';
import fontFiles from './text/default-fonts.js';

const load = (path) => import(new URL(`text/${path}.js`, import.meta.url).href).then((m) => m.default);

// map: { text, path } and any other mount option (state, prefs, since, before, marks)
export function mountMap(element, map) {
  const faces = (builtIn.font?.faces || []).map((f, i) => ({
    weight: f.weight,
    style: f.style,
    data: () => load(`themes/default/fonts/AtkinsonHyperlegibleNext-${fontFiles[i]}.woff2`),
  }));
  const theme = { ...builtIn, font: faces.length ? { family: builtIn.font.family, faces } : undefined };
  return mount(element, {
    ...map,
    assets: load,
    themes: [theme],
    theme: theme.id,
    defaultTheme: false,
    storageKey: null,
    showProblems: 'none',
    crossMapNote: 'Not on this page',
  });
}
