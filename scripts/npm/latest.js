// latest.js — what a map page imports from a version range (avagahana@0.3/latest.js), so a
// shared page gets viewer fixes without being published again. Written into the package by
// scripts/build_npm.py, which fills in the version.
//
// A CDN resolves and caches a range file by file, so a page that loaded the whole viewer
// from a range could mix two releases. Only this file comes from the range: it loads
// everything else from the exact version it was released with.
const VERSION = '{{version}}';
const here = import.meta.url;
// .../avagahana@<range or tag>/latest.js -> .../avagahana@<VERSION>/artifact.js; a copy
// served from a plain folder has no version in its address and uses the file beside it
const exact = /\/avagahana@[^/]+\/latest\.js$/.test(here)
  ? here.replace(/@[^/@]+\/latest\.js$/, `@${VERSION}/artifact.js`)
  : new URL('artifact.js', here).href;

export async function mountMap(element, map) {
  return (await import(exact)).mountMap(element, map);
}
