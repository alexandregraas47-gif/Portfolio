/* Terminal (page d'accueil) : écran digital des départs + embarquement animé
   (carte d'embarquement scannée → passerelle → porte de l'avion) avant d'ouvrir la page du projet. */
(() => {
  const board = document.getElementById('board'); if (!board) return;
  const still = () => document.body.classList.contains('still');
  const rows = [...board.querySelectorAll('.fl')];

  // horloge de Berlin + titre trilingue, comme sur les écrans d'aéroport
  const fmt = (o) => { try { return new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Berlin', hour: '2-digit', minute: '2-digit', ...o }).format(new Date()); } catch (e) { return ''; } };
  const c1 = document.getElementById('clock'), c2 = document.getElementById('clock2');
  const tick = () => { if (c1) c1.textContent = fmt(); if (c2) c2.textContent = fmt({ second: '2-digit' }); };
  tick(); setInterval(tick, 1000);
  const dw = document.getElementById('depw'), W = ['Departures', 'Départs', 'Abflug']; let wi = 0;
  setInterval(() => { if (!dw || still()) return; dw.style.opacity = 0; setTimeout(() => { wi = (wi + 1) % W.length; dw.textContent = W[wi]; dw.style.opacity = 1; }, 350); }, 3200);

  // survol : « GO TO GATE » + aperçu de la destination
  const pv = document.getElementById('pv'), pvi = pv?.querySelector('img');
  rows.forEach((r) => {
    const rem = r.querySelector('.rem');
    r.addEventListener('mouseenter', () => { rem.textContent = 'GO TO GATE ' + r.dataset.gate; rem.classList.add('go'); if (pv) { pvi.src = r.dataset.img; pv.classList.add('on'); } });
    r.addEventListener('mouseleave', () => { rem.textContent = rem.dataset.base; rem.classList.remove('go'); pv?.classList.remove('on'); });
    r.addEventListener('mousemove', (e) => { if (pv) pv.style.transform = `translate(${e.clientX + 24}px,${e.clientY - 90}px) rotate(-2deg)`; });
    r.addEventListener('click', (e) => { e.preventDefault(); board_(r); });
    r.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); board_(r); } });
  });

  // embarquement
  const ov = document.getElementById('boarding');
  function board_(r) {
    const href = r.dataset.href;
    if (still()) { location.href = href; return; }
    pv?.classList.remove('on');
    const set = (k, v) => (ov.querySelector(`[data-k=${k}]`).textContent = v);
    set('dest', r.dataset.dest); set('flight', r.dataset.flight); set('gate', r.dataset.gate); set('time', r.dataset.time);
    ov.className = 'boarding on s1';
    const go = () => { location.href = href; };
    const T = [setTimeout(() => (ov.className = 'boarding on s2'), 1500), setTimeout(() => (ov.className = 'boarding on s3'), 3100), setTimeout(go, 3900)];
    ov.querySelector('.skip').onclick = () => { T.forEach(clearTimeout); go(); };
  }
  addEventListener('pageshow', (e) => { if (e.persisted) ov.className = 'boarding'; });
})();
