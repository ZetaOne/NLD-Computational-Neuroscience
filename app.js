/* Books on NLD-Computational-Neuroscience: ticker, floating books, shelf */
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const BOOKS = JSON.parse($('#books-data').textContent);
  const page = document.body.dataset.page;               // home | book
  let cur = +(document.body.dataset.cur || 0);

  /* ---------------- ticker: titles drift; the current one glides to the centre ---------------- */
  const tick = $('.ticker'), track = $('.track');
  let period = 0, off = 0, target = null;
  function layoutTicker() {
    const items = $$('.tk', track).filter(e => !e.dataset.clone);
    $$('.tk[data-clone]', track).forEach(e => e.remove());
    const base = items.map(e => e.cloneNode(true));
    period = track.scrollWidth + parseFloat(getComputedStyle(track).gap || 0);
    const need = Math.ceil((tick.clientWidth * 3) / period) + 1;
    for (let k = 0; k < need; k++) for (const b of base) { const c = b.cloneNode(true); c.dataset.clone = 1; track.append(c) }
    $$('.tk', track).forEach(e => e.addEventListener('click', onTk));
    markTicker();
  }
  function onTk(e) {
    const i = +e.currentTarget.dataset.i;
    if (page === 'home') { e.preventDefault(); show(i, true) }
  }
  function markTicker() { $$('.tk', track).forEach(e => e.classList.toggle('on', +e.dataset.i === cur)) }
  function centreOn(i) {
    const mid = tick.clientWidth / 2;
    let best = null, bd = 1e9;
    for (const e of $$('.tk', track)) {
      if (+e.dataset.i !== i) continue;
      const c = e.offsetLeft + e.offsetWidth / 2 - off;   // screen position of its centre
      const d = c - mid;
      if (d > -40 && d < bd) { bd = d; best = e }
    }
    if (best) target = off + bd;
  }

  /* ---------------- 3D books: idle float + drag to turn ---------------- */
  const stage = $('.stage');
  const slots = stage ? $$('.slot', stage) : [];
  const bgs = stage ? $$('.bgs img', stage) : [];
  let user = 0, vel = 0, dragging = false, lastX = 0, hover = false, t0 = performance.now();
  function pose(t) {
    const sl = page === 'home' ? slots[cur] : slots[0];     // a book page has its one book in the first slot
    const b = sl && $('.b3', sl);
    if (!b) return;
    const s = still ? 0 : t / 1000;
    const ry = -26 + 18 * Math.sin(s * .32) + user, rx = 9 + 4 * Math.sin(s * .45 + 1), rz = -5 + 4 * Math.sin(s * .23);
    b.style.setProperty('--ry', ry.toFixed(2) + 'deg'); b.style.setProperty('--rx', rx.toFixed(2) + 'deg');
    b.style.setProperty('--rz', rz.toFixed(2) + 'deg');
    b.style.translate = `0 ${(still ? 0 : 9 * Math.sin(s * .7)).toFixed(1)}px`;
  }
  if (stage) {
    stage.addEventListener('pointerdown', e => {
      if (e.target.closest('a,button')) return;
      dragging = true; lastX = e.clientX; vel = 0; stage.classList.add('drag'); stage.setPointerCapture(e.pointerId);
    });
    stage.addEventListener('pointermove', e => {
      if (!dragging) return;
      const dx = e.clientX - lastX; lastX = e.clientX; user += dx * .45; vel = dx * .45;
    });
    const up = () => { dragging = false; stage.classList.remove('drag') };
    stage.addEventListener('pointerup', up); stage.addEventListener('pointercancel', up);
    stage.addEventListener('pointerenter', () => hover = true); stage.addEventListener('pointerleave', () => hover = false);
    stage.addEventListener('dblclick', () => { user = 0; vel = 0 });
  }

  /* ---------------- home: switch books ---------------- */
  let lastSwitch = performance.now();
  function show(i, byUser) {
    i = (i + BOOKS.length) % BOOKS.length;
    if (i === cur && slots[cur]?.classList.contains('in')) return;
    const prev = slots[cur];
    if (prev) { prev.classList.remove('in'); prev.classList.add('out') }
    cur = i; user = 0; vel = 0;
    const nx = slots[cur];
    if (nx) {
      nx.classList.remove('out'); nx.classList.add('pre'); nx.hidden = false;
      requestAnimationFrame(() => requestAnimationFrame(() => { nx.classList.remove('pre'); nx.classList.add('in') }));
    }
    if (prev && prev !== nx) setTimeout(() => { if (!prev.classList.contains('in')) prev.hidden = true }, 900);
    bgs.forEach((im, k) => im.classList.toggle('on', k === cur));
    const b = BOOKS[cur];
    const cap = $('.cap');
    if (cap) {
      $('.cap .nm').textContent = b.title;
      $('.cap .count').textContent = `${cur + 1} of ${BOOKS.length}`;
      const open = $('.cap .open'), det = $('.cap .det');
      open.href = b.read || b.soon; open.classList.toggle('off', !b.read); open.classList.toggle('read-pulse', !!b.read);
      open.innerHTML = b.read ? 'Open book [+]' : 'In preparation [+]';
      if (b.read) { open.target = '_blank'; open.rel = 'noopener' } else { open.removeAttribute('target') }
      det.href = b.href;
    }
    const c = b.colors, bs = document.body.style;          // the page takes the book's colours
    bs.setProperty('--tint', c.tint); bs.setProperty('--ink', c.ink); bs.setProperty('--cloth', c.cloth);
    markTicker(); centreOn(cur);
    if (byUser) lastSwitch = performance.now() + 6000;      // a little longer after the reader chooses
    else lastSwitch = performance.now();
  }
  $$('.cap [data-step]').forEach(a => a.addEventListener('click', e => { e.preventDefault(); show(cur + +a.dataset.step, true) }));

  /* ---------------- shelf ---------------- */
  const sbs = $$('.sb:not(.ghost)');
  function openShelf(el) { sbs.forEach(s => s.classList.toggle('open', s === el)) }
  sbs.forEach(el => {
    el.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') { openShelf(el); if (page === 'home') show(+el.dataset.i, true) } });
    el.addEventListener('click', e => {
      if (e.target.closest('a')) return;
      if (!el.classList.contains('open')) { openShelf(el); if (page === 'home') show(+el.dataset.i, true) }
      else location.href = BOOKS[+el.dataset.i].href;
    });
    el.addEventListener('focus', () => { if (!el.matches(':focus-visible')) return; openShelf(el); if (page === 'home') show(+el.dataset.i, true) });   // keyboard only: a tap focuses too
  });
  const shelf = $('.shelf');
  if (shelf) shelf.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') openShelf(null) });

  /* ---------------- keys ---------------- */
  addEventListener('keydown', e => {
    if (e.target.closest('input,textarea')) return;
    if (e.key === 'Escape' && page === 'book') location.href = document.body.dataset.root;
    if (page === 'home' && (e.key === 'ArrowRight' || e.key === 'ArrowLeft') && !e.target.closest('.sb')) show(cur + (e.key === 'ArrowRight' ? 1 : -1), true);
    if (e.key.toLowerCase() === 'b' && !e.metaKey && !e.ctrlKey) $('#catalogue')?.scrollIntoView({ behavior: still ? 'auto' : 'smooth' });
  });

  /* ---------------- frame loop ---------------- */
  let lt = performance.now();
  function frame(t) {
    const dt = Math.min(64, t - lt) / 1000; lt = t;
    if (!dragging) { user += vel; vel *= .93; if (Math.abs(vel) < .01) vel = 0; if (!vel) user *= Math.pow(.25, dt) }
    pose(t - t0);
    if (track && period) {
      if (target !== null) { const d = target - off; off += d * Math.min(1, dt * 3.2); if (Math.abs(d) < .5) target = null }
      else if (!still) off += dt * 14;
      if (off > period) { off -= period; if (target !== null) target -= period }
      track.style.transform = `translate3d(${-off.toFixed(1)}px,0,0)`;
    }
    if (page === 'home' && !still && !hover && !dragging && !document.hidden && !$('.sb.open') && t - lastSwitch > 8000) show(cur + 1);
    requestAnimationFrame(frame);
  }
  addEventListener('load', () => { layoutTicker(); centreOn(cur); off = target ?? 0; target = null });
  addEventListener('resize', () => { layoutTicker(); centreOn(cur) });
  if (page === 'home') { slots.forEach((s, k) => { s.hidden = k !== cur; s.classList.toggle('in', k === cur) }); bgs.forEach((im, k) => im.classList.toggle('on', k === cur)) }
  requestAnimationFrame(frame);
})();
