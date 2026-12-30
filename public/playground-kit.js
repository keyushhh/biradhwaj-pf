// The playground's tools: draw, leave a note, add a sticker, shuffle. The canvas calls playKit once it is on the page.
// What a visitor makes is kept in their own browser only.
window.playKit = ({ box, stage, zoom, tween }) => {
  if (!box || !stage || box.querySelector('.play-bar')) return;
  const KEY = 'playground', INK = ['#111212', '#e61f5c', '#005ed9', '#2eb67d'], PAPER = ['#f5dda1', '#a4e5f8', '#a1dfc5', '#fabed1'];
  const STICKERS = {
    heart: '/site/46e2a17268f6-JUnMqT8Qvgy4qXyHMyMFixluE.svg',
    smiley: '/site/26ff40ed07a8-j1txL4jzAkhcOCLvdJyu7cdmdc.svg',
    flower: '/site/0a32631e74ad-21grU6l1dWSbhywxo3slnW2OaO0.png',
    rainbow: '/site/7fd6ab1179e6-Ay6UwXx6wHLQOecM35hd5LRxp7M.svg',
    cactus: '/site/2361d7858002-wjJVW6wXiEdpt3FsVxX6WgN57A.svg',
  };
  const make = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const num = (n, d = 0) => Number.isFinite(n) ? Math.round(n * 10) / 10 : d;
  const spread = n => (Math.random() - .5) * n;
  let mine = [], ink = INK[0], full = false;

  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(mine.map(m => m.data))); } catch { /* private window or full: the canvas still works */ } };
  // a point on the screen, as a place on the canvas
  const at = e => { const o = stage.getBoundingClientRect(); return [num((e.clientX - o.left) / zoom.current), num((e.clientY - o.top) / zoom.current)]; };
  const middle = () => { const b = box.getBoundingClientRect(); return at({ clientX: b.left + b.width / 2, clientY: b.top + b.height / 2 }); };

  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('class', 'play-ink'); svg.setAttribute('aria-hidden', 'true'); stage.append(svg);
  const trace = p => 'M' + p.map(q => q.join(' ')).join('L') + (p.length < 2 ? 'l.1 0' : '');

  const remove = m => { m.el.remove(); mine = mine.filter(x => x !== m); show(); save(); };
  const place = m => { m.el.style.translate = `calc(${m.data.x}px - 50%) calc(${m.data.y}px - 50%)`; m.el.style.rotate = m.data.r + 'deg'; };

  function movable(m) {
    const { el, data } = m;
    el.dataset.image = 'mine'; el.tabIndex = 0;
    el.addEventListener('pointerdown', e => {
      if (el.isContentEditable) return e.stopPropagation();
      e.stopPropagation(); e.preventDefault(); el.focus({ preventScroll: true });
      const [x, y] = at(e), from = [data.x, data.y]; let moved = false;
      stage.append(el); el.classList.add('held'); el.setPointerCapture(e.pointerId);
      const move = v => { const [a, b] = at(v); if (Math.hypot(a - x, b - y) > 4) moved = true; if (moved) { data.x = num(from[0] + a - x); data.y = num(from[1] + b - y); place(m); } };
      const end = () => { el.removeEventListener('pointermove', move); el.classList.remove('held'); if (moved) save(); else if (data.k === 'note') write(m); };
      el.addEventListener('pointermove', move);
      el.addEventListener('lostpointercapture', end, { once: true });
    });
    el.addEventListener('keydown', e => {
      if (el.isContentEditable) { e.stopPropagation(); if (e.key === 'Escape' || (e.key === 'Enter' && !e.shiftKey)) { e.preventDefault(); el.blur(); } return; }
      const by = { ArrowLeft: [-10, 0], ArrowRight: [10, 0], ArrowUp: [0, -10], ArrowDown: [0, 10] }[e.key];
      if (by) { data.x += by[0]; data.y += by[1]; place(m); save(); }
      else if (e.key === 'Delete' || e.key === 'Backspace') remove(m);
      else if (e.key === 'Enter' && data.k === 'note') write(m);
      else return;
      e.preventDefault();
    });
  }

  function write(m) {
    const { el, data } = m; el.contentEditable = 'true'; el.focus({ preventScroll: true });
    getSelection().selectAllChildren(el); getSelection().collapseToEnd();
    el.addEventListener('blur', () => { el.contentEditable = 'false'; data.text = el.textContent = el.textContent.trim().slice(0, 140); data.text ? save() : remove(m); }, { once: true });
  }

  function add(data) {
    if (mine.length >= 200) { full = true; show(); return; }
    let el;
    if (data.k === 'line') {
      el = document.createElementNS(svg.namespaceURI, 'path');
      el.setAttribute('d', trace(data.p)); el.setAttribute('stroke', data.c); svg.append(el);
    } else {
      el = data.k === 'note'
        ? make('div', { className: 'play-mine play-note', textContent: data.text })
        : make('img', { className: 'play-mine', src: STICKERS[data.s], alt: data.s + ' sticker', draggable: false });
      if (data.k === 'note') { el.style.background = data.c; el.setAttribute('role', 'textbox'); el.setAttribute('aria-label', 'Your note');
        el.addEventListener('paste', e => { e.preventDefault(); document.execCommand('insertText', false, e.clipboardData.getData('text/plain').slice(0, 140)); }); }
      stage.append(el);
    }
    const m = { data, el }; if (data.k !== 'line') { place(m); movable(m); }
    mine.push(m); show(); return m;
  }
  const pop = m => { if (m && !calm) m.el.animate([{ scale: .4 }, { scale: 1.12 }, { scale: 1 }], { duration: 260, easing: 'ease-out' }); return m; };

  // --- the bar
  const button = (label, run, props) => { const b = make('button', { type: 'button', textContent: label, ...props }); b.addEventListener('click', run); return b; };
  const bar = make('div', { className: 'play-bar' }), tray = make('div', { className: 'play-tray', hidden: true }), hint = make('p', { className: 'play-hint' });
  bar.setAttribute('role', 'toolbar'); bar.setAttribute('aria-label', 'Playground tools');
  const pad = make('div', { className: 'play-pad', hidden: true });
  const open = kind => {
    const now = tray.dataset.kind === kind ? '' : kind; tray.dataset.kind = now; tray.hidden = !now; pad.hidden = now !== 'draw';
    draw.setAttribute('aria-pressed', now === 'draw'); stick.setAttribute('aria-expanded', now === 'stickers');
    tray.replaceChildren(...(now === 'draw'
      ? INK.map((c, i) => { const b = button('', () => { ink = c; for (const x of tray.children) x.setAttribute('aria-pressed', x === b); }, { className: 'play-ink-pick' }); b.style.setProperty('--c', c); b.setAttribute('aria-label', ['Black', 'Pink', 'Blue', 'Green'][i] + ' pen'); b.setAttribute('aria-pressed', c === ink); return b; })
      : now === 'stickers'
        ? Object.keys(STICKERS).map(s => { const b = button('', () => { const [x, y] = middle(); pop(add({ k: 'sticker', s, x: num(x + spread(260)), y: num(y + spread(200)), r: num(spread(24)) })); save(); }); b.append(make('img', { src: STICKERS[s], alt: '' })); b.setAttribute('aria-label', 'Add a ' + s); return b; })
        : []));
  };
  const draw = button('Draw', () => open('draw')), stick = button('Stickers', () => open('stickers'));
  const note = button('Note', () => { open(''); const [x, y] = middle(); const m = pop(add({ k: 'note', text: '', c: PAPER[mine.length % 4], x: num(x + spread(120)), y: num(y + spread(80)), r: num(spread(10)) })); if (m) write(m); });
  const shuffle = button('Shuffle', () => {
    const b = box.getBoundingClientRect(), w = Math.min(b.width / zoom.current, 1500), h = b.height / zoom.current;
    for (const el of stage.children) if (el.place) tween.to(el.place, { x: spread(w * .85) - el.offsetWidth / 2, y: spread(h * .8) - el.offsetHeight / 2, duration: calm ? 0 : .9, ease: 'power3.out' });
  });
  const undo = button('Undo', () => { const m = mine.at(-1); if (m) remove(m); });
  const clear = button('Clear mine', () => { for (const m of mine) m.el.remove(); mine = []; full = false; show(); save(); });
  bar.append(draw, note, stick, shuffle, undo, clear);
  function show() {
    undo.disabled = clear.disabled = !mine.length; if (mine.length < 200) full = false;
    hint.textContent = full ? 'The canvas is full. Undo or clear something to add more.' : mine.length ? 'Saved in this browser. Only you can see it.' : 'Drag anything. Draw on it, leave a note, add a sticker.';
  }

  pad.addEventListener('pointerdown', e => {
    e.stopPropagation(); e.preventDefault(); pad.setPointerCapture(e.pointerId);
    const m = add({ k: 'line', c: ink, p: [at(e)] }); if (!m) return;
    const move = v => { const q = at(v), l = m.data.p.at(-1); if (Math.hypot(q[0] - l[0], q[1] - l[1]) < 3 || m.data.p.length > 1500) return; m.data.p.push(q); m.el.setAttribute('d', trace(m.data.p)); };
    pad.addEventListener('pointermove', move);
    pad.addEventListener('lostpointercapture', () => { pad.removeEventListener('pointermove', move); save(); }, { once: true });
  });
  const ui = make('div', { className: 'play-ui' }, hint, tray, bar);
  ui.addEventListener('pointerdown', e => e.stopPropagation());
  box.append(pad, ui);

  try {
    for (const d of JSON.parse(localStorage.getItem(KEY)) || []) {
      const base = { x: num(d.x), y: num(d.y), r: num(d.r) };
      if (d.k === 'line' && INK.includes(d.c) && Array.isArray(d.p) && d.p.length && d.p.every(q => q.length === 2 && q.every(Number.isFinite))) add({ k: 'line', c: d.c, p: d.p });
      else if (d.k === 'note' && PAPER.includes(d.c) && typeof d.text === 'string' && d.text) add({ ...base, k: 'note', c: d.c, text: d.text.slice(0, 140) });
      else if (d.k === 'sticker' && Object.hasOwn(STICKERS, d.s)) add({ ...base, k: 'sticker', s: d.s });
    }
  } catch { /* nothing saved, or not readable: start empty */ }
  show();
};
