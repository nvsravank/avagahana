// WO-70: the viewer's side of the checker-versus-viewer check (scripts/differential.py).
// For each map of the corpus the script serves (?corpus=<url of a JSON list of
// {id, name, text}>): the model's problem codes (parseMap), any throw, and, for a map
// with walkthroughs, every stop opened in a real viewer through the public state API.
// A stop that does not land (the panel says "(not in this map)", or the state does not
// hold the walk and stop asked for) is dead. Nothing here changes the viewer.
import { mount } from '../index.js';
import { parseMap } from '../model/map.js';

const out = document.getElementById('out');
const host = document.getElementById('a');
const text = (e) => String(e?.stack || e).slice(0, 400);

async function run() {
  const url = new URL(location.href).searchParams.get('corpus');
  const files = await fetch(url).then((r) => r.json());
  const results = {};
  let viewer = null;
  for (const f of files) {
    // a breath between maps, so the script's questions are answered, and where it is if one hangs
    window.diffAt = f.id;
    await new Promise((done) => setTimeout(done, 0));
    const r = { codes: [], messages: [], dead: [], threw: null };
    results[f.id] = r;
    let walks = 0;
    try {
      const m = parseMap(f.text, f.name);
      r.codes = [...new Set(m.problems.map((p) => p.code))].sort();
      r.messages = m.problems.slice(0, 12).map((p) => `${p.code}: ${String(p.message).slice(0, 200)}`);
      walks = (m.walkthroughs || []).length;
    } catch (e) {
      r.threw = `parseMap: ${text(e)}`;
      continue;
    }
    if (!walks) continue;
    try {
      viewer ??= mount(host, { storageKey: null });
      await viewer.load(f.text, f.name, { openingWalk: false });
      for (const w of viewer.contents().filter((e) => e.kind === 'walkthrough')) {
        for (let i = 1; i <= w.stops; i++) {
          viewer.setState({ walkthrough: w.label, stop: i });
          const title = host.querySelector('[data-mmv=stopTitle]')?.textContent || '';
          const st = viewer.state;
          if (/\(not in this map\)$/.test(title) || st.walkthrough !== w.label || st.stop !== i) {
            r.dead.push(`walk "${w.label}" stop ${i}: ${title || 'no stop panel'}`);
          }
        }
      }
      viewer.setState({ walkthrough: null });
    } catch (e) {
      r.threw = `viewer: ${text(e)}`;
      try { viewer?.destroy(); } catch { /* the next map starts a fresh viewer */ }
      viewer = null;
      host.replaceChildren();
    }
  }
  viewer?.destroy();
  return results;
}

run().then((results) => {
  window.diffResults = results;
  out.textContent = `${Object.keys(results).length} maps read`;
  window.testResults = { done: true };
}, (e) => {
  window.diffResults = { error: text(e) };
  out.textContent = `failed: ${text(e)}`;
  window.testResults = { done: false };
});
