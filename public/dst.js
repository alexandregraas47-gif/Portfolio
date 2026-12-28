/* Pages des destinations : onglets, bouton « suivant », photos agrandies, modules interactifs */
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const tabs = $$('.tb button'), pns = $$('.pn'), nx = $('#nx'), end = $('#end'), wide = matchMedia('(min-width:861px)');
  let cur = 0;
  const fr = () => document.documentElement.lang === 'fr';
  const label = () => { const last = cur === tabs.length - 1; nx.hidden = last; end.hidden = !last; if (!last) nx.textContent = (fr() ? 'Suite : ' : 'Next: ') + tabs[cur + 1].textContent + ' →'; };
  function show(i, jump) {
    cur = i; tabs.forEach((t, k) => { t.setAttribute('aria-selected', k === i); t.tabIndex = k === i ? 0 : -1; }); pns.forEach((p, k) => (p.hidden = k !== i)); label();
    $('.pns').scrollTop = 0; if (jump && !wide.matches) scrollTo({ top: 0, behavior: 'instant' });
    pns[i].dispatchEvent(new Event('show'));
  }
  tabs.forEach((t, i) => { t.onclick = () => show(i, true); t.onkeydown = (e) => { const d = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key]; if (d) { e.preventDefault(); const n = (i + d + tabs.length) % tabs.length; show(n); tabs[n].focus(); } }; });
  nx.onclick = () => { show(cur + 1, true); tabs[cur].focus({ preventScroll: true }); };
  $$('.lang button').forEach((b) => b.addEventListener('click', label));
  try { const s = JSON.parse(localStorage.getItem('ag-seen')) || {}; $$('.nv-b a').forEach((a) => a.classList.toggle('seen', (s[document.body.dataset.dest] || []).includes(a.dataset.b))); } catch (e) {}

  // photos
  const lx = $('.lx'); let set = [], at = 0, from = null;
  const pic = (i) => { at = (i + set.length) % set.length; const b = set[at], im = $('img', b); $('img', lx).src = im.src; $('img', lx).alt = im.alt; $('p', lx).textContent = b.title || $('span', b)?.textContent || im.alt; };
  const shut = () => { if (!lx.classList.contains('on')) return; lx.classList.remove('on'); from?.focus(); };
  $$('.ph button').forEach((b) => (b.onclick = () => { from = b; set = $$('button', b.parentNode); pic(set.indexOf(b)); lx.classList.add('on'); $('.bk', lx).focus(); }));
  $('.bk', lx).onclick = shut; $('.a', lx).onclick = () => pic(at - 1); $('.b', lx).onclick = () => pic(at + 1);
  lx.addEventListener('click', (e) => { if (e.target === lx || e.target === $('div', lx)) shut(); });
  addEventListener('keydown', (e) => { if (!lx.classList.contains('on')) return; if (e.key === 'Escape') shut(); if (e.key === 'ArrowLeft') pic(at - 1); if (e.key === 'ArrowRight') pic(at + 1); });

  // boutons à choix unique
  $$('.sw').forEach((g) => { const bs = [...g.children]; bs.forEach((b, i) => (b.onclick = () => { bs.forEach((x) => x.setAttribute('aria-selected', x === b)); g.dispatchEvent(new CustomEvent('pick', { detail: i })); })); });
  // KSI : plans de cabine, cartes, convertisseur
  if ($('#seats')) {
    const B = '#d4af6a', P = '#8aa0c8', E = '#46597e', F = [[[['Business', 8, B], ['Premium Economy', 10, P], ['Economy', 26, E]], 'Three classes'], [[['Business', 10, B], ['Premium Economy', 12, P], ['Economy', 14, E]], 'Ultra-long-range version, three classes'], [[['Business', 8, B], ['Premium Economy', 8, P], ['Economy', 24, E]], 'Three classes'], [[['Business', 8, B], ['Economy', 30, E]], 'Two classes']];
    const fleet = (i) => { const [c, t] = F[i], n = c.reduce((a, x) => a + x[1], 0), w = 410 / n; let x = 100, h = ''; c.forEach(([, k, col]) => { for (let j = 0; j < k; j++) { for (const y of [56, 72]) h += `<rect x="${x + 1}" y="${y}" width="${w - 2}" height="12" rx="2" fill="${col}"/>`; x += w; } }); $('#seats').innerHTML = h; $('#cls').innerHTML = `<b>${t}.</b> ` + c.map((q) => `<span style="color:${q[2]}">■</span> ${q[0]}`).join(' &nbsp; '); };
    $('#sw-f').addEventListener('pick', (e) => fleet(e.detail)); fleet(0);
    const T = [['Silver', '#e6e9ee,#8d939c', '#111'], ['Gold', '#f3dc9b,#b88a3a', '#1a1205'], ['Midnight', '#1b2a55,#070b18', '#e8dcc0'], ['Onyx', '#2a2a2a,#000', '#d4af6a']];
    $('#sw-t').addEventListener('pick', (e) => { const [n, g, c] = T[e.detail], k = $('.crd'); k.style.setProperty('--cg', `linear-gradient(135deg,${g})`); k.style.color = c; $('b', k).textContent = n; });
    const m = $('#mi'), f = (n) => n.toLocaleString('en-US'), go = () => { $('#miv').textContent = f(+m.value); $('#pt').textContent = f(+m.value); $('#mb').textContent = f(Math.floor(m.value / 2)); }; m.oninput = go; go();
  }
  // Fashion Lab : tenue du jour
  if ($('#outfit')) {
    const ps = $$('.piece'), up = () => { const s = ps.filter((p) => p.getAttribute('aria-pressed') === 'true').map((p) => p.dataset.n); $('#outfit').textContent = s.length ? s.join(' + ') : 'Pick at least one piece.'; };
    ps.forEach((p) => (p.onclick = () => { p.setAttribute('aria-pressed', p.getAttribute('aria-pressed') !== 'true'); up(); })); up();
    $('.nudge .no').onclick = () => { $('.nudge').classList.add('gone'); $('#snooze').hidden = false; };
    $('.nudge .yes').onclick = () => { $('.nudge').innerHTML = '<b>Listing ready</b><span>Condition, suggested price and text generated. You publish it on Vinted or Vestiaire Collective.</span>'; };
  }
  // Australie : écran de vol, lancé quand son onglet s'ouvre
  const box = $('#ifebox');
  if (box) { let on = false; const go = () => { if (on || !box.offsetParent || !window.agIFE) return; on = true; fetch('maps.json').then((r) => r.json()).then((M) => agIFE(box, M.world, { ms: 6000, loop: !document.body.classList.contains('still') })); }; box.closest('.pn').addEventListener('show', go); addEventListener('load', go); }
  show(0);
})();
