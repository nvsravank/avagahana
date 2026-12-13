// Contract checks for WO-73, pick marks: off by default; a host's pickMarks (option or
// setPrefs) lets Shift-click pick in every diagram type, switch on or off, and draws a
// ring and order number on each of two or more picks, in ink, never in an export;
// describe() names picked ids.
import { mount } from '../index.js';

const MIND = '# Mind\n\n```mermaid\nmindmap\n  n1((Root))\n    n2[One]\n    n3[Two]\n    n4[Three]\n```\n';
const FLOW = '# Flow\n\n```mermaid\nflowchart LR\n  subgraph g [Group]\n    a["A"]\n    b["B"]\n  end\n  c["C"]\n  a -->|one| b\n  b -->|two| c\n```\n';

export async function testPicks(check, wait) {
  const host = document.getElementById('a');
  const q = (sel) => host.querySelector(sel);
  const qa = (sel) => [...host.querySelectorAll(sel)];
  const g = (id) => q(`:is([data-mmv=frames], [data-mmv=nodes]) > [data-id="${id}"]`);
  const tap = (el, shiftKey = false) => { for (const type of ['pointerdown', 'pointerup']) el.dispatchEvent(new PointerEvent(type, { bubbles: true, button: 0, clientX: 5, clientY: 5, shiftKey })); };
  const key = (k) => document.dispatchEvent(new KeyboardEvent('keydown', { key: k, bubbles: true }));
  const rings = () => qa('[data-mmv=picks] .mmv-pick-ring').length;
  const nums = () => qa('[data-mmv=picks] .mmv-pick-num text').map((t) => t.textContent).join(',');
  let v = mount(host, { storageKey: null });
  try {
    // off by default: Shift-click on a mind map is a plain click, nothing is drawn
    await v.load(MIND, 'mind.md'); await wait(80);
    tap(g('n2')); await wait(30);
    tap(g('n3'), true); await wait(60);
    check('picks: off by default, Shift-click on a mind map picks one', JSON.stringify(v.state.spot) === '["n3"]' && rings() === 0, JSON.stringify(v.state.spot));

    // on: Shift-click adds and takes back, in order; two or more get rings and numbers
    v.setPrefs({ pickMarks: true });
    tap(g('n2')); await wait(30);
    check('picks: one pick draws no ring (the selection mark is enough)', rings() === 0);
    tap(g('n4'), true); await wait(30);
    tap(g('n3'), true); await wait(60);
    check('picks: on, Shift-click adds mind-map nodes in order', JSON.stringify(v.state.spot) === '["n2","n4","n3"]', JSON.stringify(v.state.spot));
    check('picks: each gets a ring and its order number', rings() === 3 && nums() === '1,2,3', `${rings()} ${nums()}`);
    const ink = Object.assign(document.createElement('span'), { style: 'color: var(--mmv-ink)' });
    q('.mmv').appendChild(ink);
    check('picks: the marks are ink', getComputedStyle(q('.mmv-pick-ring')).stroke === getComputedStyle(ink).color, `${getComputedStyle(q('.mmv-pick-ring')).stroke} ${getComputedStyle(ink).color}`);
    ink.remove();
    tap(g('n4'), true); await wait(60);
    check('picks: Shift-click takes one back and renumbers', JSON.stringify(v.state.spot) === '["n2","n3"]' && nums() === '1,2', `${JSON.stringify(v.state.spot)} ${nums()}`);
    const d = v.describe(['n2', 'zz']);
    check('picks: describe names a mind-map node, its parent, and an unknown id',
      d[0].kind === 'node' && d[0].label === 'One' && d[0].parent?.id === 'n1' && d[1].kind === 'unknown', JSON.stringify(d));
    const svg = await v.export({ format: 'svg' });
    check('picks: an export never carries the marks', !String(svg.data).includes('mmv-pick'));
    key('Escape'); await wait(60);
    check('picks: Escape with nothing open clears them', v.state.spot.length === 0 && rings() === 0, JSON.stringify(v.state.spot));

    // a box diagram, the spotlight switch off: a line too, numbered at its middle; no fading
    await v.load(FLOW, 'flow.md'); await wait(100);
    tap(g('a')); await wait(30);
    tap(q('.mmv-flow-hit[data-arrow="b>c"]'), true); await wait(80);
    check('picks: with the switch off, Shift-click adds a line', JSON.stringify(v.state.spot) === '["a","b>c"]', JSON.stringify(v.state.spot));
    check('picks: a box gets a ring, a line only its number; nothing fades', rings() === 1 && nums() === '1,2' && !q('.mmv').classList.contains('is-spotlit'), `${rings()} ${nums()}`);
    const line = v.describe(['b>c'])[0];
    check('picks: describe names a line by its ends and label', line.kind === 'line' && line.from === 'b' && line.to === 'c' && line.text === 'two' && line.label === 'B → C', JSON.stringify(line));
    const box = v.describe(['a'])[0];
    check('picks: describe gives a box its group', box.kind === 'box' && box.parent?.id === 'g' && box.parent.label === 'Group', JSON.stringify(box));

    // turned off: the marks go, picks stay as state
    v.setPrefs({ pickMarks: false }); await wait(30);
    check('picks: turned off, the marks go', rings() === 0 && qa('[data-mmv=picks] > *').length === 0);
    v.destroy();

    // as a mount option
    v = mount(host, { storageKey: null, pickMarks: true });
    await v.load(FLOW, 'flow.md'); await wait(100);
    tap(g('a')); await wait(30);
    tap(g('c'), true); await wait(60);
    check('picks: the mount option turns them on', rings() === 2 && nums() === '1,2', `${rings()} ${nums()}`);
  } finally {
    v.destroy();
  }
}
