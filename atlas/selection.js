// selection.js — the reader's picks, for the agent (WO-73).
//
// Only while the atlas is live: on a relay that offers `selection`, with this run's key,
// and its event stream open. Then, with nothing picked, a green dot at the right end of the
// bar fades slowly between half and full strength (the agent can see what is picked);
// once something is picked, the viewer draws its pick marks (rings and order
// numbers), a button at the right end of the bar shows how many are picked, and opens an
// area under the bar of at most four lines that scrolls on its own: "Selected, in order"
// with Clear, then one row per pick (number, name, kind, a button to take it out).
//
// The agent asks the relay what is picked (selection.py); one open page answers (the
// focused one at once, others after a moment), with the map, where the reader is and the
// picks in order. The reader's words stay in the conversation: nothing here sends any.

const UNFOCUSED_WAIT_MS = 600;
const SVG_NS = 'http://www.w3.org/2000/svg';

const el = (tag, cls, text) => {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  return e;
};
function listIcon() {
  const s = document.createElementNS(SVG_NS, 'svg');
  for (const [k, v] of Object.entries({ viewBox: '0 0 24 24', width: 20, height: 20, fill: 'none', stroke: 'currentColor', 'stroke-width': 2, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'aria-hidden': 'true' })) s.setAttribute(k, v);
  for (const d of ['M4 7l2 2 3-3', 'M4 15l2 2 3-3', 'M13 8h7', 'M13 16h7']) {
    const p = document.createElementNS(SVG_NS, 'path');
    p.setAttribute('d', d);
    s.appendChild(p);
  }
  return s;
}

// What is picked, in order: the spotlight's set, else a selected line, else a node.
export function pickIds(state) {
  if (state?.spot?.length) return state.spot.map(String);
  if (state?.arrow) return [String(state.arrow)];
  if (state?.node) return [String(state.node)];
  return [];
}

// bar: the bar element; area: the element under it; viewer: the mounted viewer;
// applyTheme: the viewer's, so the area takes the bar's frame colours.
// -> {setLive(on), update(state), setTheme(t), answer(req, context)}
export function selectionPanel({ bar, area, viewer, applyTheme }) {
  const btn = el('button', 'atlas-sel-btn');
  btn.type = 'button';
  btn.hidden = true;
  btn.setAttribute('aria-expanded', 'false');
  btn.setAttribute('aria-controls', area.id);
  const count = el('span', 'atlas-sel-count', '0');
  btn.append(listIcon(), count);
  // live, nothing picked: a green dot in the button's place
  const dot = el('span', 'atlas-live');
  dot.hidden = true;
  dot.setAttribute('role', 'img');
  dot.setAttribute('aria-label', 'Live: the agent can see what you pick');
  dot.title = 'Live: the agent can see what you pick';
  bar.append(dot, btn);
  area.classList.add('atlas-sel-area');
  area.setAttribute('role', 'region');
  area.setAttribute('aria-label', 'Selected');
  area.hidden = true;

  let live = false;
  let open = false;
  let picks = [];
  let theme = null;

  function setHeight() {
    document.documentElement.style.setProperty('--atlas-sel-h', area.hidden ? '0px' : `${area.offsetHeight}px`);
  }
  function take(id) {
    const rest = picks.filter((p) => p !== id);
    viewer.setState(rest.length ? { spot: rest } : { spot: null, node: null, arrow: null });
  }
  function draw() {
    const show = live && picks.length > 0;
    btn.hidden = !show;
    dot.hidden = !live || show;
    if (!show) open = false;
    count.textContent = String(picks.length);
    btn.title = `Selected: ${picks.length}`;
    btn.setAttribute('aria-label', `Selected, ${picks.length}`);
    btn.setAttribute('aria-expanded', String(open));
    area.hidden = !open;
    area.replaceChildren();
    if (open) {
      const head = el('div', 'atlas-sel-head');
      head.append(el('span', null, 'Selected, in order. Ask about them in the conversation.'));
      const clear = el('button', 'atlas-sel-clear', 'Clear');
      clear.type = 'button';
      clear.addEventListener('click', () => viewer.setState({ spot: null, node: null, arrow: null }));
      head.append(clear);
      area.append(head);
      viewer.describe(picks).forEach((d, i) => {
        const row = el('div', 'atlas-sel-row');
        const x = el('button', 'atlas-sel-x', '×');
        x.type = 'button';
        x.setAttribute('aria-label', `Take ${d.label} out of the selection`);
        x.addEventListener('click', () => take(d.id));
        row.append(el('span', 'atlas-sel-n', String(i + 1)), el('span', 'atlas-sel-name', d.label), el('span', 'atlas-sel-kind', d.kind === 'unknown' ? '' : d.kind), x);
        area.append(row);
      });
    }
    setHeight();
  }
  btn.addEventListener('click', () => { open = !open; draw(); });

  return {
    setLive(on) {
      if (live === !!on) return;
      live = !!on;
      viewer.setPrefs({ pickMarks: live });
      draw();
    },
    update(state) {
      picks = pickIds(state);
      draw();
    },
    setTheme({ id, appearance }) {
      theme?.release();
      theme = applyTheme(area, id, { appearance });
    },
    // The agent's question: claim it (the focused page first), answer with what is picked.
    // shown: {path, mtime, size} of the map on screen, or null.
    async answer(req, { source, shown, wait = UNFOCUSED_WAIT_MS }) {
      if (!document.hasFocus() && wait && !(req.pages <= 1)) await new Promise((r) => setTimeout(r, wait));
      if (!(await source.claimSelection(req.id))) return;   // another page has it
      const st = viewer.state || {};
      const ids = shown ? pickIds(st) : [];
      const place = {};
      for (const k of ['layout', 'part', 'focus', 'view', 'env', 'page', 'seq', 'step', 'walkthrough', 'stop', 'edition']) if (st[k] != null) place[k] = st[k];
      await source.answerSelection(req.id, {
        path: shown?.path || null,
        title: shown ? viewer.title : null,
        mtime: shown?.mtime ?? null,
        size: shown?.size ?? null,
        state: place,
        picks: viewer.describe(ids),
      }).catch(() => {});
    },
  };
}
