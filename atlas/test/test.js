// Browser-run checks of the atlas: the URL <-> state mapping, own-map links, both
// map sources and the map panel. Open through any static server (or the relay at
// /test/); results show on the page and in window.testResults.
//
// folderSource runs against a real folder handle from the browser's private file
// system (OPFS), the same kind of handle the folder picker returns.
import { parseHash, buildHash, ownMapLink, namesPlace, takeKey } from '../hash.js';
import { pickIds } from '../selection.js';
import { detectServer, serverSource, folderSource } from '../sources.js';
import { mapPanel } from '../tree.js';
import { navigationTests } from './navigation.js';
import { contentsBar } from '../bar.js';
import { renderThemeTests } from './render-themes.js';

// A folder handle in memory, with the part of the File System Access API that
// folderSource and these tests use.
function memoryFolder(name) {
  const entries = new Map();
  const missing = () => Object.assign(new Error('not found'), { name: 'NotFoundError' });
  return {
    kind: 'directory', name, memory: true,
    async isSameEntry(other) { return this === other; },
    async *values() { yield* entries.values(); },
    async getDirectoryHandle(n, { create } = {}) {
      if (!entries.has(n)) { if (!create) throw missing(); entries.set(n, memoryFolder(n)); }
      return entries.get(n);
    },
    async getFileHandle(n, { create } = {}) {
      if (!entries.has(n)) {
        if (!create) throw missing();
        let file = new File([''], n, { lastModified: Date.now() });
        entries.set(n, {
          kind: 'file', name: n,
          async getFile() { return file; },
          async createWritable() {
            let text = '';
            return { async write(t) { text = String(t); }, async close() { file = new File([text], n, { lastModified: Date.now() }); } };
          },
        });
      }
      return entries.get(n);
    },
    async removeEntry(n) { if (!entries.delete(n)) throw missing(); },
  };
}

const results = [];
const check = (name, ok, detail = '') => { document.body.dataset.lastCheck = name; results.push({ name, ok: !!ok, detail: ok ? '' : String(detail) }); };
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const show = (x) => JSON.stringify(x);

try {
  // ---- hash -> state ----
  let h = parseHash('#/Topic/My%20map.md?layout=org&focus=n8&node=n13');
  check('hash: path, layout, focus, node', same(h, { path: 'Topic/My map.md', state: { layout: 'org', focus: 'n8', node: 'n13' }, prefs: {} }), show(h));
  check('hash: nothing named is null', parseHash('') === null && parseHash('#') === null && parseHash('#/') === null);
  h = parseHash(buildHash('a.md', { layout: 'layers', part: 'data', walkthrough: 'A first read', stop: 3 }));
  check('hash: the walk and its stop, round trip (WO-68)', h.state.walkthrough === 'A first read' && h.state.stop === 3 && h.state.part === 'data', show(h.state));
  check('hash: a walk with no stop is its first', parseHash('#/a.md?walk=Main').state.stop === 1);
  // the relay run's key (WO-73): taken out of the fragment, the rest kept
  const K = 'abcdefghijklmnop_-12';
  check('key: alone in the fragment', same(takeKey(`#key=${K}`), { key: K, hash: '' }), show(takeKey(`#key=${K}`)));
  check('key: a map link\'s only parameter', same(takeKey(`#/a.md?key=${K}`), { key: K, hash: '#/a.md' }), show(takeKey(`#/a.md?key=${K}`)));
  check('key: last among parameters', same(takeKey(`#/a.md?node=n3&key=${K}`), { key: K, hash: '#/a.md?node=n3' }), show(takeKey(`#/a.md?node=n3&key=${K}`)));
  check('key: first among parameters', same(takeKey(`#/a.md?key=${K}&node=n3`), { key: K, hash: '#/a.md?node=n3' }), show(takeKey(`#/a.md?key=${K}&node=n3`)));
  check('key: none, or too short, leaves the fragment', same(takeKey('#/a.md?node=n3'), { key: null, hash: '#/a.md?node=n3' }) && takeKey('#key=short').key === null);
  check('key: a map link with its key still parses to the same place', same(parseHash(takeKey(`#/a.md?node=n3&key=${K}`).hash), parseHash('#/a.md?node=n3')));
  // what is picked, in order (WO-73)
  check('picks: the spotlight set, in order', same(pickIds({ spot: ['b', 'a>b'], node: 'b' }), ['b', 'a>b']));
  check('picks: else a selected line, else a node, else none', same(pickIds({ spot: [], arrow: 'a>b' }), ['a>b']) && same(pickIds({ spot: [], node: 'n2' }), ['n2']) && same(pickIds({}), []));
  check('hash: a layout alone names no place; a diagram, a walk do', !namesPlace({ layout: 'layers', rels: true }) && namesPlace({ part: 'data' }) && namesPlace({ walkthrough: 'Main' }));
  h = parseHash('#/garden.md');
  check('hash: a path alone', same(h, { path: 'garden.md', state: {}, prefs: {} }), show(h));
  h = parseHash('#/a.md?view=Runtime&env=prod&rels=1');
  check('hash: view, env and rels', same(h.state, { view: 'Runtime', env: 'prod', rels: true }), show(h.state));
  check('hash: rels=0 is off', parseHash('#/a.md?rels=0').state.rels === false);
  h = parseHash('#/a.md?layout=boxes&view=Checkout&seq=checkout&step=4');
  check('hash: a sequence playing (seq, step) round trip', h.state.seq === 'checkout' && h.state.step === 4
    && buildHash('a.md', h.state) === '#/a.md?layout=boxes&view=Checkout&seq=checkout&step=4', JSON.stringify(h.state));
  check('hash: a bad step is dropped; a step without seq is not written', parseHash('#/a.md?seq=x&step=0').state.step === undefined
    && !buildHash('a.md', { step: 3 }).includes('step') && parseHash('#/a.md?layout=lifelines').state.layout === 'lifelines');
  h = parseHash('#/a.md?layout=layers&part=shop-system-containers&focus=ord');
  check('hash: layers layout and the diagram (part)', same(h.state, { layout: 'layers', part: 'shop-system-containers', focus: 'ord' }), show(h.state));
  check('hash: an open node page round trip', parseHash('#/a.md?layout=boxes&page=orders').state.page === 'orders'
    && buildHash('a.md', { layout: 'boxes', node: 'orders', page: 'orders' }) === '#/a.md?layout=boxes&node=orders&page=orders', buildHash('a.md', { layout: 'boxes', page: 'orders' }));
  check('hash: a map picked as Before round-trips (WO-43)', buildHash('r/after.md', { layout: 'hubs' }, null, 'r/before.md') === '#/r/after.md?layout=hubs&before=r%2Fbefore.md'
    && parseHash('#/r/after.md?layout=hubs&before=r%2Fbefore.md').before === 'r/before.md' && !('before' in parseHash('#/a.md')));
  check('hash: the diagram (part) round trip', buildHash('a.md', { layout: 'boxes', part: 'ideas', node: 'x' }) === '#/a.md?layout=boxes&part=ideas&node=x', buildHash('a.md', { layout: 'boxes', part: 'ideas', node: 'x' }));
  // the viewer checks a layout against the map's type; the URL keeps any well-formed one
  check('hash: a malformed layout is dropped', !('layout' in parseHash('#/a.md?layout=No%20pe!').state));
  check('hash: a new type\'s layout is kept', parseHash('#/a.md?layout=hubs').state.layout === 'hubs');
  check('hash: a box diagram\'s layout round-trips', parseHash(buildHash('c4.md', { layout: 'boxes', view: 'Data flow' })).state.layout === 'boxes'
    && parseHash(buildHash('c4.md', { layout: 'boxes', view: 'Data flow' })).state.view === 'Data flow');
  h = parseHash('#/Topic/Q%3F%20and%20%26.md?node=n1');
  check('hash: ? and & inside the path', h.path === 'Topic/Q? and &.md' && h.state.node === 'n1', show(h));
  check('hash: unencoded spaces (hand-written links)', parseHash('#/My map.md?node=n2').path === 'My map.md');
  check('hash: a bad escape keeps the raw text', parseHash('#/100%.md').path === '100%.md');
  check('hash: no leading slash still works', parseHash('#garden.md').path === 'garden.md');
  // old links fixed the looks: theme=light|dark, scheme=colorful|blues
  h = parseHash('#/a.md?theme=dark&scheme=blues&look=outline');
  check('hash: old looks become prefs', same(h.prefs, { appearance: 'dark', colourBy: 'level', look: 'outline' }), show(h.prefs));
  h = parseHash('#/a.md?theme=work&appearance=light&colourBy=category');
  check('hash: a theme id and the new names', same(h.prefs, { theme: 'work', appearance: 'light', colourBy: 'category' }), show(h.prefs));

  // ---- state -> hash ----
  check('build: the layout when named, empty fields left out',
    buildHash('Topic/My map.md', { layout: 'mindmap', focus: null, node: null, view: null, env: null, rels: false }) === '#/Topic/My%20map.md?layout=mindmap');
  check('build: no layout named, none in the link (the diagram\'s ## Layout: wins, WO-47)', buildHash('a.md', { focus: 'n2' }) === '#/a.md?focus=n2', buildHash('a.md', { focus: 'n2' }));
  check('build: every field', buildHash('a.md', { layout: 'list', focus: 'n2', node: 'n3', view: 'V', env: 'E', rels: true })
    === '#/a.md?layout=list&focus=n2&node=n3&view=V&env=E&rels=1');
  for (const path of ['Topic/My map.md', 'Q? and &.md', 'a/b/c d/é.md', '100%.md']) {
    const st = { layout: 'org', focus: 'n1', node: 'n2', rels: true };
    const back = parseHash(buildHash(path, st));
    check(`round trip: ${path}`, back.path === path && same(back.state, st), show(back));
  }
  // the relay's show.py prints links like this one
  h = parseHash(new URL('http://127.0.0.1:18300/#/Garden%20club/garden.md?node=n7&focus=n6').hash);
  check('hash: the relay server\'s links', h.path === 'Garden club/garden.md' && h.state.node === 'n7' && h.state.focus === 'n6', show(h));

  // ---- own map links ----
  const page = 'http://localhost:18300/';
  check('own link: same host', ownMapLink('http://localhost:18300/#/a.md?focus=n2', page)?.state.focus === 'n2');
  check('own link: 127.0.0.1 and localhost are one host', ownMapLink('http://127.0.0.1:18300/#/a.md', page)?.path === 'a.md');
  check('own link: another port is not', ownMapLink('http://127.0.0.1:18301/#/a.md', page) === null);
  check('own link: another host is not', ownMapLink('https://example.com/#/a.md', page) === null);
  check('own link: no map in the hash is not', ownMapLink('http://localhost:18300/', page) === null && ownMapLink('http://localhost:18300/#top', page) === null);
  check('own link: another page on the host is not', ownMapLink('http://localhost:18300/other/#/a.md', page) === null);
  check('own link: atlas under a folder', ownMapLink('http://127.0.0.1:8000/atlas/index.html#/a.md', 'http://127.0.0.1:8000/atlas/')?.path === 'a.md');
  check('own link: mailto is not', ownMapLink('mailto:x@example.com', page) === null);

  // ---- server source (fetch stubbed) ----
  const calls = [];
  const reply = (status, body, type = 'application/json') => new Response(typeof body === 'string' ? body : JSON.stringify(body), { status, headers: { 'Content-Type': type } });
  const fakeServer = (caps) => async (url, init = {}) => {
    const u = new URL(url);
    calls.push(`${init.method || 'GET'} ${u.pathname}${u.search}`);
    if (u.pathname === '/api/info') return reply(200, { app: 'avagahana', version: '0', capabilities: caps });
    if (u.pathname === '/api/tree') return reply(200, { state: 's1', maps: [{ path: 'a.md', title: 'A', mtime: 1, size: 2 }] });
    if (u.pathname === '/api/map') return u.searchParams.get('p') === 'a b.md' ? reply(200, '# A', 'text/plain') : reply(404, { error: 'no' });
    if (u.pathname === '/api/open' || u.pathname === '/api/shutdown') return reply(200, { ok: true });
    return reply(404, 'nope', 'text/html');
  };
  const base = new URL('http://127.0.0.1:18300/');
  const all = ['tree', 'map', 'events', 'show', 'open', 'shutdown'];
  const info = await detectServer(base, fakeServer(all));
  check('detect: the relay answers', same(info?.capabilities, all), show(info));
  check('detect: a 404 is no server', await detectServer(base, async () => reply(404, 'File not found', 'text/html')) === null);
  check('detect: an HTML page is no server', await detectServer(base, async () => reply(200, '<!doctype html>', 'text/html')) === null);
  check('detect: a network error is no server', await detectServer(base, async () => { throw new TypeError('Failed to fetch'); }) === null);
  let src = serverSource(base, info, fakeServer(all));
  check('server: capabilities from /api/info', same(src.capabilities, { shutdown: true, openExternal: true }));
  check('server: shutdown and openExternal present', typeof src.shutdown === 'function' && typeof src.openExternal === 'function');
  check('server: list', (await src.list()).maps[0].path === 'a.md');
  check('server: read encodes the path', (await src.read('a b.md')) === '# A' && calls.includes('GET /api/map?p=a%20b.md'), calls.join(', '));
  let threw = '';
  try { await src.read('missing.md'); } catch (x) { threw = x.message; }
  check('server: read rejects a missing map', threw.includes('missing.md'), threw);
  await src.openExternal('https://example.com/');
  check('server: openExternal posts /api/open', calls.includes('POST /api/open'));
  src = serverSource(base, { capabilities: ['tree', 'map'] }, fakeServer(['tree', 'map']));
  check('server: --no-open / --no-shutdown hide them', same(src.capabilities, { shutdown: false, openExternal: false }) && !src.shutdown && !src.openExternal);

  // the reader's picks (WO-73): only with the relay's selection, its events and a key;
  // the keyed calls carry it
  const keyed = [];
  const withKey = async (url, init = {}) => {
    const u = new URL(url);
    keyed.push(`${init.method || 'GET'} ${u.pathname} ${(init.headers || {})['X-Avagahana-Key'] || '-'}`);
    if (u.pathname === '/api/selection/key') return reply(200, { ok: (init.headers || {})['X-Avagahana-Key'] === 'k1' });
    if (u.pathname.startsWith('/api/selection/')) return reply(200, { claimed: true, ok: true });
    return reply(404, 'nope', 'text/html');
  };
  const selCaps = { capabilities: ['tree', 'events', 'selection'] };
  check('selection: needs the capability, events and a key',
    serverSource(base, selCaps, withKey, { key: 'k1' }).selection === true
    && serverSource(base, selCaps, withKey).selection === false
    && serverSource(base, { capabilities: ['tree', 'events'] }, withKey, { key: 'k1' }).selection === false);
  src = serverSource(base, selCaps, withKey, { key: 'k1' });
  check('selection: the key is checked', (await src.keyOk()) === true && (await serverSource(base, selCaps, withKey, { key: 'old' }).keyOk()) === false);
  await src.claimSelection('0123456789abcdef');
  await src.answerSelection('0123456789abcdef', { picks: [] });
  check('selection: claim and answer carry the key', keyed.includes('POST /api/selection/0123456789abcdef/claim k1') && keyed.includes('POST /api/selection/0123456789abcdef k1'), keyed.join(', '));

  // ---- folder source (a real folder handle from OPFS; an in-memory one in headless
  // Chrome, where an OPFS call stalls the page's clock and never answers) ----
  const headless = /HeadlessChrome/.test(navigator.userAgent);
  const opfs = (!headless && await navigator.storage.getDirectory().catch(() => null)) || memoryFolder('');
  check(`folder: using ${opfs.memory ? 'an in-memory folder (no OPFS here)' : 'a real folder handle (OPFS)'}`, true);
  await opfs.removeEntry('atlas-test', { recursive: true }).catch(() => {});
  const root = await opfs.getDirectoryHandle('atlas-test', { create: true });
  const write = async (path, text) => {
    const parts = path.split('/');
    let dir = root;
    for (const p of parts.slice(0, -1)) dir = await dir.getDirectoryHandle(p, { create: true });
    const w = await (await dir.getFileHandle(parts.at(-1), { create: true })).createWritable();
    await w.write(text);
    await w.close();
  };
  await write('garden.md', 'Some words first\n# Community garden\n');
  await write('Topic/Sub folder/deep map.md', 'no heading here\n');
  await write('Topic/flow.mmd', '# Flow\n');
  await write('Topic/notes.txt', '# Not a map\n');
  await write('.hidden.md', '# Hidden\n');
  await write('.git/inside.md', '# Hidden folder\n');
  await write('Topic/.drafts/x.md', '# Hidden subfolder\n');
  const folder = folderSource(root);
  check('folder: no shutdown, no openExternal', same(folder.capabilities, { shutdown: false, openExternal: false }) && !folder.shutdown && !folder.openExternal);
  // Headless dump-dom also stalls IndexedDB. Use a small asynchronous handle
  // store here; interactive browser runs exercise the real storage and handles.
  const originalIDB = window.indexedDB;
  if (headless) {
    const stored = new Map();
    Object.defineProperty(window, 'indexedDB', { configurable: true, value: {
      open() {
        const open = {};
        queueMicrotask(() => {
          open.result = {
            close() {},
            transaction() {
              const tx = { objectStore: () => ({
                get(key) { const req = { result: stored.get(key) }; queueMicrotask(() => tx.oncomplete()); return req; },
                put(value, key) { stored.set(key, value); const req = { result: key }; queueMicrotask(() => tx.oncomplete()); return req; },
              }) };
              return tx;
            },
          };
          open.onsuccess();
        });
        return open;
      },
    } });
  }
  try {
    const folderId = await folder.identity();
    check('folder: identity stable during visit', folderId === await folder.identity());
    check('folder: different directory has different identity', folderId !== await folderSource(await root.getDirectoryHandle('Other', { create: true })).identity());
    check('folder: identity stable across source instances', folderId === await folderSource(root).identity());
  } finally {
    if (headless) Object.defineProperty(window, 'indexedDB', { configurable: true, value: originalIDB });
  }
  let tree = await folder.list();
  check('folder: maps only, hidden left out, sorted', same(tree.maps.map((m) => m.path), ['Topic/Sub folder/deep map.md', 'Topic/flow.mmd', 'garden.md']), show(tree.maps.map((m) => m.path)));
  const byPath = Object.fromEntries(tree.maps.map((m) => [m.path, m]));
  check('folder: title from the first # heading', byPath['garden.md'].title === 'Community garden');
  check('folder: else the file name', byPath['Topic/Sub folder/deep map.md'].title === 'deep map');
  check('folder: mtime in seconds, size in bytes', byPath['Topic/flow.mmd'].size === 7 && Math.abs(byPath['Topic/flow.mmd'].mtime - Date.now() / 1000) < 600, show(byPath['Topic/flow.mmd']));
  check('folder: read', (await folder.read('Topic/flow.mmd')) === '# Flow\n');
  check('folder: read nested with spaces', (await folder.read('Topic/Sub folder/deep map.md')) === 'no heading here\n');
  for (const bad of ['.hidden.md', '.git/inside.md', 'Topic/notes.txt', '../garden.md', 'Topic//flow.mmd', 'missing.md']) {
    let err = null;
    try { await folder.read(bad); } catch (x) { err = x; }
    check(`folder: read refuses ${bad}`, err instanceof Error);
  }
  const first = tree.state;
  check('folder: the same listing has the same state', (await folder.list()).state === first);
  await new Promise((r) => setTimeout(r, 20));
  await write('garden.md', '# Community garden, edited\n');
  tree = await folder.list();
  check('folder: an edit changes the state', tree.state !== first);
  check('folder: and the title', tree.maps.find((m) => m.path === 'garden.md').title === 'Community garden, edited');
  const second = tree.state;
  await root.removeEntry('Topic', { recursive: true });
  check('folder: a removal changes the state', (await folder.list()).state !== second);
  await opfs.removeEntry('atlas-test', { recursive: true });

  // ---- map panel ----
  const slot = document.getElementById('slot');
  const picked = [];
  const panel = mapPanel(slot, { onPick: (p) => picked.push(p) });
  panel.setMaps([
    { path: 'garden.md', title: 'Community garden' },
    { path: 'Topic/b.md', title: 'Beta' },
    { path: 'Topic/a.md', title: 'Alpha' },
    { path: 'Topic/Inner/c.md', title: 'Gamma' },
  ]);
  panel.setCurrent('Topic/a.md', 'Alpha');
  panel.open();
  const q = (s) => [...slot.querySelectorAll(s)];
  const visible = (e) => !e.closest('.is-closed');
  const top = q('.atlas-tree > .atlas-folder, .atlas-tree > .atlas-map').map((e) => e.textContent);
  check('panel: folders first, then maps by title', same(top, ['Topic', 'Community garden']), show(top));
  const inTopic = q('.atlas-tree > .atlas-kids > *').filter((e) => !e.matches('.atlas-kids')).map((e) => e.textContent);
  check('panel: inside a folder too', same(inTopic, ['Inner', 'Alpha', 'Beta']), show(inTopic));
  check('panel: folders start closed', q('.atlas-map').filter(visible).length === 1);
  check('panel: the button shows the current map', slot.querySelector('.atlas-pill').textContent === 'Alpha');
  q('.atlas-folder')[0].click();
  check('panel: a click opens a folder', same(q('.atlas-map').filter(visible).map((e) => e.textContent), ['Alpha', 'Beta', 'Community garden']), show(q('.atlas-map').filter(visible).map((e) => e.textContent)));
  check('panel: the current map is marked', slot.querySelector('.atlas-map.is-on')?.textContent === 'Alpha');
  panel.close();
  panel.open();
  check('panel: folders close again on reopen', q('.atlas-map').filter(visible).length === 1);
  const filter = slot.querySelector('.atlas-filter');
  filter.value = 'gam';
  filter.dispatchEvent(new Event('input'));
  check('panel: a filter opens the folders that match', same(q('.atlas-map').filter(visible).map((e) => e.textContent), ['Gamma']), show(q('.atlas-map').filter(visible).map((e) => e.textContent)));
  filter.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter' }));
  check('panel: Enter opens the first match', same(picked, ['Topic/Inner/c.md']) && !panel.isOpen, show(picked));
  panel.open();
  filter.value = 'zzz';
  filter.dispatchEvent(new Event('input'));
  check('panel: "No maps match."', slot.querySelector('.atlas-empty')?.textContent === 'No maps match.');
  panel.say('No map "x.md" here.');
  check('panel: a message shows', !slot.querySelector('.atlas-message').hidden);
  document.body.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }));
  check('panel: a click elsewhere closes it', !panel.isOpen);
  panel.destroy();
  // ---- contents bar ----
  const barEl = document.createElement('header');
  barEl.style.width = '320px';
  document.body.appendChild(barEl);
  const picks = [];
  let names = 0;
  const bar = contentsBar(barEl, { onName() { names++; }, onPick: (s) => picks.push(s) });
  const items = [
    { kind: 'diagram', label: 'Shop', part: null, first: true, state: { seq: null, part: null, view: null } },
    { kind: 'view', label: 'Overview', part: null, diagram: 'Shop', state: { seq: null, part: null, view: null } },
    { kind: 'view', label: 'Data flow', part: null, diagram: 'Shop', state: { seq: null, part: null, view: 'Data flow' } },
    { kind: 'deployment', label: 'Production', part: null, diagram: 'Shop', state: { seq: null, part: null, env: 'Production' } },
    { kind: 'diagram', label: 'Orders', part: 'orders', state: { seq: null, part: 'orders', view: null } },
    { kind: 'scenario', label: 'Pay then ship', part: 'orders', diagram: 'Orders', state: { seq: 'orders-scenario-pay-then-ship', step: 1 } },
    { kind: 'sequence', label: 'Checkout', part: 'checkout', unlinked: true, state: { seq: 'checkout', step: 1 } },
    { kind: 'walkthrough', label: 'Security', part: null, stops: 2, stopList: [{ kind: 'diagram', label: 'Shop' }, { kind: 'view', label: 'Data flow' }], state: { walkthrough: 'Security', stop: 1 } },
  ];
  bar.setContents(items);
  const tops = () => [...barEl.querySelectorAll('.atlas-item')];
  const topText = () => tops().map((b) => b.textContent);
  const item = (text) => tops().find((b) => b.textContent === text);
  const pop = barEl.querySelector('.atlas-pop');
  const col = (cls) => [...pop.querySelectorAll(`.${cls}`)].map((b) => b.textContent);
  const press = (b) => b.dispatchEvent(new MouseEvent('click', { bubbles: true, detail: 0 }));
  const mouse = (b) => { b.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, pointerType: 'mouse' })); b.dispatchEvent(new MouseEvent('click', { bubbles: true, detail: 1 })); };
  const tap = (b) => { b.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, pointerType: 'touch' })); b.dispatchEvent(new MouseEvent('click', { bubbles: true, detail: 1 })); };
  check('bar: plain items, no pills: Walks, then each diagram, the first called Overview', show(topText()) === show(['Walks', 'Overview', 'Orders', 'Checkout']) && !barEl.querySelector('.atlas-chip, .atlas-label'), show(topText()));
  check('bar: items are buttons the keyboard reaches; those with more say so', tops().every((b) => b.tagName === 'BUTTON' && b.tabIndex === 0) && item('Overview').getAttribute('aria-haspopup') === 'menu' && !item('Checkout').hasAttribute('aria-haspopup'));
  const current = () => barEl.querySelector('.atlas-item[aria-current=page]')?.textContent;
  bar.setState({ part: null, view: null });
  check('bar: the diagram shown is marked', current() === 'Overview', current());
  bar.setState({ part: 'orders', view: 'Lines' });
  check('bar: a view of a further diagram marks that diagram', current() === 'Orders', current());
  bar.setState({ part: null, seq: 'orders-scenario-pay-then-ship', step: 3 });
  check('bar: a scenario playing marks its diagram', current() === 'Orders', current());
  bar.setState({ part: null, view: 'Data flow', walkthrough: 'Security', stop: 2 });
  check('bar: a walkthrough open marks Walks, and the diagram it shows', current() === 'Overview' && item('Walks').classList.contains('is-on') && !item('Orders').classList.contains('is-on'), current());
  press(item('Overview'));
  check('bar: Enter or Space opens the popup: the groups, then the picked group\'s entries', !pop.hidden && item('Overview').getAttribute('aria-expanded') === 'true' && show(col('atlas-grp-label')) === show(['Perspectives', 'Deployments']) && show(col('atlas-entry')) === show(['Overview', 'Data flow']), show([col('atlas-grp-label'), col('atlas-entry')]));
  check('bar: the entry shown is marked in the popup', pop.querySelector('.atlas-entry[aria-current=true]')?.textContent === 'Data flow');
  [...pop.querySelectorAll('.atlas-grp')].find((b) => b.textContent.startsWith('Deployments')).click();
  check('bar: picking a group fills the second column', show(col('atlas-entry')) === show(['Production']), show(col('atlas-entry')));
  [...pop.querySelectorAll('.atlas-entry')].find((b) => b.textContent === 'Production').click();
  check('bar: an entry hands over its state and closes the popup', show(picks.at(-1)) === show({ seq: null, part: null, env: 'Production' }) && pop.hidden, show(picks.at(-1)));
  press(item('Walks'));
  check('bar: Walks lists the walkthroughs with their stop counts, and the stops in order', show(col('atlas-grp')) === show(['Security2 stops']) && show(col('atlas-entry')) === show(['1. Shop', '2. Data flow']) && pop.querySelector('.atlas-entry[aria-current=true]')?.textContent === '2. Data flow', show([col('atlas-grp'), col('atlas-entry')]));
  [...pop.querySelectorAll('.atlas-entry')][0].click();
  check('bar: a stop opens the walkthrough there', show(picks.at(-1)) === show({ walkthrough: 'Security', stop: 1 }), show(picks.at(-1)));
  const n = picks.length;
  tap(item('Orders'));
  check('bar: a tap opens perspectives/scenarios without individual join navigation', !pop.hidden && picks.length === n && show(col('atlas-grp-label')) === show(['Perspectives', 'Scenarios']) && show(col('atlas-entry')) === show(['Overview']), show([col('atlas-grp-label'), col('atlas-entry')]));
  barEl.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
  check('bar: Escape closes it', pop.hidden);
  // Exercise both input capabilities explicitly. Headless Windows/Linux can
  // report hover:none even when we dispatch a synthetic mouse PointerEvent.
  const originalMedia = window.matchMedia;
  try {
    window.matchMedia = (q) => q === '(hover: none)' ? { matches: false } : originalMedia.call(window, q);
    mouse(item('Orders'));
    check('bar: a mouse click on a hover device opens the diagram', show(picks.at(-1)) === show({ seq: null, part: 'orders', view: null }) && pop.hidden, show(picks.at(-1)));
    const beforeNonHover = picks.length;
    window.matchMedia = (q) => q === '(hover: none)' ? { matches: true } : originalMedia.call(window, q);
    mouse(item('Orders'));
    check('bar: a mouse-reported tap on a non-hover device opens its popup', !pop.hidden && picks.length === beforeNonHover);
    barEl.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
  } finally { window.matchMedia = originalMedia; }
  mouse(item('Checkout'));
  check('bar: an item with nothing under it opens at once', show(picks.at(-1)) === show({ seq: 'checkout', step: 1 }));
  check('bar: no scroll bar; more beyond the edge shows an arrow', getComputedStyle(barEl.querySelector('.atlas-scroll')).overflowX === 'auto' && !barEl.querySelector('.atlas-arrow.is-right').hidden && barEl.querySelector('.atlas-arrow.is-left').hidden);
  bar.setContents([items[0]]);
  check('bar: one diagram and nothing else: no items', !barEl.querySelector('.atlas-item'));
  check('bar: nothing more, no arrows', barEl.querySelector('.atlas-arrow.is-right').hidden && barEl.querySelector('.atlas-arrow.is-left').hidden);
  bar.setContents(items.slice(0, 4));
  check('bar: one diagram with perspectives: its item, with a popup', show(topText()) === show(['Overview']) && item('Overview').getAttribute('aria-haspopup') === 'menu', show(topText()));
  bar.setState({ part: null, view: null });
  check('bar: and it is marked', current() === 'Overview', current());
  bar.setTitle('Shop platform');
  check('bar: the word mark leads the scroller; the map name (shown when narrow) sits beside the logo, not scrolling', barEl.querySelector('.atlas-scroll').firstElementChild.textContent === 'avagahana' && barEl.querySelector('.atlas-logo + .atlas-mapname')?.textContent === 'Shop platform' && !barEl.querySelector('.atlas-mapname').hidden);
  check('bar: the logo is a picture, never a control', barEl.querySelector('.atlas-logo').tagName === 'SPAN' && !barEl.querySelector('.atlas-logo button, button.atlas-logo'));
  barEl.querySelector('.atlas-mapname').click();
  check('bar: the map name is the control', names === 1 && barEl.querySelector('.atlas-mapname').tagName === 'BUTTON');
  bar.setLogo(false);
  check('bar: the logo can be hidden; the word mark stays', barEl.querySelector('.atlas-logo').hidden && barEl.querySelector('.atlas-wordmark')?.textContent === 'avagahana');
  check('bar: the mark is the website\'s two waves', barEl.querySelectorAll('.atlas-logo .atlas-wave').length === 2);
  barEl.remove();

  await navigationTests(check);
  await renderThemeTests(check, memoryFolder);
  check('panel: destroy removes it', !slot.childElementCount);
} catch (e) {
  check('test run finished', false, e.stack || e);
}

window.testResults = results;
const failed = results.filter((r) => !r.ok);
const out = document.getElementById('out');
out.replaceChildren();
const head = document.createElement('p');
head.className = failed.length ? 'fail' : 'pass';
head.textContent = `${results.length - failed.length} / ${results.length} passed`;
out.appendChild(head);
for (const r of results) {
  const row = document.createElement('div');
  row.className = r.ok ? 'pass' : 'fail';
  row.textContent = `${r.ok ? '✓' : '✗'} ${r.name}${r.detail ? ` — ${r.detail}` : ''}`;
  out.appendChild(row);
}
