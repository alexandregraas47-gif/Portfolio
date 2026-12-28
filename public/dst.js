/* Pages des destinations : onglets, bouton « suivant », photos agrandies, modules interactifs */
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const tabs = $$('.tb button'), pns = $$('.pn'), nx = $('#nx'), end = $('#end'), wide = matchMedia('(min-width:861px)');
  let cur = 0;
  // décor : une image par étape
  const bx = document.createElement('div'); bx.className = 'bgx'; bx.setAttribute('aria-hidden', 'true');
  const bgs = pns.map((p) => { const i = document.createElement('i'), [u, pos, z] = p.dataset.bg.split('|'); i.style.backgroundImage = `url("${u}")`; if (pos) i.style.backgroundPosition = pos; if (z) { i.style.setProperty('--z', z); i.style.transformOrigin = pos; } bx.append(i); return i; });
  document.body.prepend(bx);
  // l'avion avance d'étape en étape sur la carte d'embarquement
  const tb = $('.tb'), mid = (t) => t.offsetTop + t.offsetHeight / 2;
  const route = () => { const a = mid(tabs[0]), z = mid(tabs[tabs.length - 1]), c = mid(tabs[cur]); tb.style.setProperty('--y0', a + 'px'); tb.style.setProperty('--len', z - a + 'px'); tb.style.setProperty('--go', c - a + 'px'); tb.style.setProperty('--at', c - 16 + 'px'); tabs.forEach((t, k) => t.classList.toggle('dn', k < cur)); };
  addEventListener('resize', route); document.fonts?.ready.then(route);
  // chiffres qui montent
  const count = (b) => { const full = b.dataset.n || (b.dataset.n = b.textContent), end = parseInt(full), t0 = performance.now(); const f = (t) => { const k = Math.min(1, Math.max(0, (t - t0) / 900)); b.textContent = k < 1 ? Math.round(end * (1 - (1 - k) ** 3)) : full; if (k < 1) requestAnimationFrame(f); }; requestAnimationFrame(f); };
  // lumière qui suit la souris sur les cartes, écrans qui s'inclinent
  if (matchMedia('(hover:hover)').matches) addEventListener('mousemove', (e) => {
    const li = e.target.closest?.('.g li'); if (li) { const q = li.getBoundingClientRect(); li.style.setProperty('--mx', e.clientX - q.left + 'px'); li.style.setProperty('--my', e.clientY - q.top + 'px'); }
    const fg = $('.pn:not([hidden]) .sp figure'); if (fg && !document.body.classList.contains('still')) { fg.style.setProperty('--rx', (e.clientX / innerWidth - .5) * 2); fg.style.setProperty('--ry', (e.clientY / innerHeight - .5) * 2); }
  }, { passive: true });
  $$('.g,.pc,.ph,.ho,.ho2,.srt').forEach((g) => [...g.children].forEach((c, i) => c.style.setProperty('--i', i)));
  const fr = () => document.documentElement.lang === 'fr';
  const label = () => { const last = cur === tabs.length - 1; nx.hidden = last; end.hidden = !last; if (!last) nx.textContent = (fr() ? 'Continuer : ' : 'Continue: ') + tabs[cur + 1].textContent + ' →'; $('.wh').textContent = fr() ? `Étape ${cur + 1} sur ${tabs.length}` : `Step ${cur + 1} of ${tabs.length}`; };
  function show(i, jump) {
    cur = i; tabs.forEach((t, k) => { t.setAttribute('aria-selected', k === i); t.tabIndex = k === i ? 0 : -1; }); pns.forEach((p, k) => (p.hidden = k !== i)); label();
    bgs.forEach((b, k) => b.classList.toggle('on', k === i)); route(); if (!document.body.classList.contains('still')) $$('.nb b', pns[i]).forEach(count);
    $('.pns').scrollTop = 0; if (jump && !wide.matches) scrollTo({ top: 0, behavior: 'instant' });
    pns[i].dispatchEvent(new Event('show'));
  }
  tabs.forEach((t, i) => { t.onclick = () => show(i, true); t.onkeydown = (e) => { const d = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key]; if (d) { e.preventDefault(); const n = (i + d + tabs.length) % tabs.length; show(n); tabs[n].focus(); } }; });
  nx.onclick = () => { show(cur + 1, true); tabs[cur].focus({ preventScroll: true }); };
  $$('.lang button').forEach((b) => b.addEventListener('click', () => { label(); route(); }));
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
  // GlobalCareer : tri des offres
  const ofs = $$('.of');
  if (ofs.length) {
    const score = () => { const d = ofs.filter((o) => o.dataset.v), n = d.filter((o) => o.dataset.v === o.dataset.ok).length; $('.sc-r').textContent = d.length < ofs.length ? '' : fr() ? `Même choix que l'outil : ${n} sur ${ofs.length}.` : `Same choice as the tool: ${n} of ${ofs.length}.`; };
    ofs.forEach((o) => $$('.yn button', o).forEach((b) => (b.onclick = () => { o.dataset.v = b.dataset.v; $$('.yn button', o).forEach((x) => x.classList.toggle('on', x === b)); o.classList.toggle('ok', b.dataset.v === o.dataset.ok); o.classList.toggle('no', b.dataset.v !== o.dataset.ok); score(); })));
    $$('.lang button').forEach((b) => b.addEventListener('click', score));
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
