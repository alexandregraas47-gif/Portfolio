/* Terminal (page d'accueil) : écran des départs vivant + embarquement dans la 3D.
   Clic sur un vol → marche accélérée jusqu'à SA porte (séquence rendue, l'écran de porte affiche le vol)
   → carte d'embarquement scannée → on avance dans la passerelle jusqu'à la porte de l'avion → page du projet. */
(() => {
  const board = document.getElementById('board'); if (!board) return;
  const still = () => document.body.classList.contains('still');
  const rows = [...board.querySelectorAll('.fl')];
  const F = './frames/', NG = 52, NB = 70;

  // horloge de Berlin + titre trilingue
  const fmt = (o) => { try { return new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Berlin', hour: '2-digit', minute: '2-digit', ...o }).format(new Date()); } catch (e) { return ''; } };
  const c1 = document.getElementById('clock'), c2 = document.getElementById('clock2');
  const tick = () => { if (c1) c1.textContent = fmt(); if (c2) c2.textContent = fmt({ second: '2-digit' }); };
  tick(); setInterval(tick, 1000);
  const dw = document.getElementById('depw'), W = ['Departures', 'Départs', 'Abflug']; let wi = 0;
  setInterval(() => { if (!dw || still()) return; dw.style.opacity = 0; setTimeout(() => { wi = (wi + 1) % W.length; dw.textContent = W[wi]; dw.style.opacity = 1; }, 350); }, 3200);

  // séquences : préchargement discret après le hall
  const cache = {};
  // les images sont regroupées par 4 (planche 2×2) : une image = { im: planche, c: case 0..3 }
  const seq = (name, n) => { if (cache[name]) return cache[name];
    const at = Array.from({ length: Math.ceil(n / 4) }, (_, a) => { const im = new Image(); im.decoding = 'async'; im.src = `${F}${name}/a${String(a + 1).padStart(2, '0')}.webp`; return im; });
    return (cache[name] = { n, name, at, imgs: Array.from({ length: n }, (_, i) => ({ im: at[i >> 2], c: i & 3 })), meta: name.startsWith('bridge') ? Promise.resolve(null) : fetch(`${F}${name}/board.json`).then((r) => r.json()).catch(() => null) }); };
  const idle = window.requestIdleCallback || ((f) => setTimeout(f, 1500));
  idle(() => rows.forEach((r) => { if (!r.dataset.mode) seq('gate' + r.dataset.k, NG); }));   // la passerelle de chaque vol se charge pendant la marche vers sa porte

  rows.forEach((r) => {
    const rem = r.querySelector('.rem');
    r.addEventListener('mouseenter', () => { rem.textContent = 'GO TO GATE'; rem.classList.add('go'); if (r.dataset.mode) auLoad(); else seq('gate' + r.dataset.k, NG); });
    r.addEventListener('mouseleave', () => { rem.textContent = rem.dataset.base; rem.classList.remove('go'); });
    r.addEventListener('click', (e) => { e.preventDefault(); go(r); });
    r.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(r); } });
  });

  // rendu plein écran (cover) + homographie pour l'écran de porte
  const ov = document.getElementById('boarding'), cv = document.getElementById('tripc'), ctx = cv.getContext('2d'), gs = document.getElementById('gatescr');
  // au départ de la marche, l'écran des départs reste allumé (copie posée sur la première image), puis s'efface
  let lb = null, endQuad = null;
  fetch(F + 'terminal/board.json').then((r) => r.json()).then((d) => { endQuad = d.frames[d.frames.length - 1]; }).catch(() => {});
  function homography(w, h, q) {
    const src = [[0, 0], [w, 0], [w, h], [0, h]], A = [], b = [];
    for (let k = 0; k < 4; k++) { const [x, y] = src[k], [u, v] = q[k]; A.push([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.push(u); A.push([0, 0, 0, x, y, 1, -v * x, -v * y]); b.push(v); }
    for (let c = 0; c < 8; c++) { let p = c; for (let r = c + 1; r < 8; r++) if (Math.abs(A[r][c]) > Math.abs(A[p][c])) p = r; [A[c], A[p]] = [A[p], A[c]]; [b[c], b[p]] = [b[p], b[c]]; for (let r = 0; r < 8; r++) if (r !== c) { const f = A[r][c] / A[c][c]; for (let k = c; k < 8; k++) A[r][k] -= f * A[c][k]; b[r] -= f * b[c]; } }
    const m = b.map((v, i) => v / A[i][i]);
    return `matrix3d(${m[0]},${m[3]},0,${m[6]},${m[1]},${m[4]},0,${m[7]},0,0,1,0,${m[2]},${m[5]},0,1)`;
  }
  // cadrage : plein cadre ; sur écran étroit on recule peu à peu (k = avancée de la marche) pour garder l'écran de porte entier
  function draw(im, quad, k = 0, last = null, fi = 99, im2 = null, a = 0) {
    const dpr = Math.min(2, devicePixelRatio || 1), Wd = innerWidth, Hd = innerHeight;
    if (cv.width !== Wd * dpr) { cv.width = Wd * dpr; cv.height = Hd * dpr; }
    if (!im || !im.im.naturalWidth) return;
    const iw = im.im.naturalWidth / 2, ih = im.im.naturalHeight / 2, blit = (f, x, y, w, h) => ctx.drawImage(f.im, (f.c & 1) * iw, (f.c >> 1) * ih, iw, ih, x, y, w, h), s0 = Math.max(Wd / iw, Hd / ih);
    // cadre « qui garde ce quad en entier » ; départ = cadrage de fin du hall (écran des départs), arrivée = écran de la porte
    const aim = (q, m) => { if (!q) return [s0, 0.5, 0.5]; const xs = q.map((p) => p[0]), ys = q.map((p) => p[1]), qw = Math.max(...xs) - Math.min(...xs);
      return [Math.max(Math.min(Wd / iw, Hd / ih), Math.min(s0, (m * Wd) / (qw * iw))), xs.reduce((a, b) => a + b) / 4, ys.reduce((a, b) => a + b) / 4]; };
    const A = last ? aim(endQuad, 0.96) : [s0, 0.5, 0.5], Z = last ? aim(last, 0.9) : A;
    const s = A[0] + (Z[0] - A[0]) * k, cx = A[1] + (Z[1] - A[1]) * k, cy = A[2] + (Z[2] - A[2]) * k;
    const dw = iw * s, dh = ih * s;
    const ox = dw > Wd ? Math.min(0, Math.max(Wd - dw, Wd / 2 - cx * dw)) : (Wd - dw) / 2;
    const oy = dh > Hd ? Math.min(0, Math.max(Hd - dh, Hd / 2 - cy * dh)) : (Hd - dh) / 2;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.fillStyle = '#000'; ctx.fillRect(0, 0, Wd, Hd); if (dw < Wd - 1 || dh < Hd - 1) { const c = Math.max(Wd / iw, Hd / ih), cw = iw * c, ch = ih * c; ctx.globalAlpha = 0.28; blit(im, (Wd - cw) / 2, (Hd - ch) / 2, cw, ch); ctx.globalAlpha = 1; } blit(im, ox, oy, dw, dh);
    if (im2 && a > 0.01 && im2.im.naturalWidth) { ctx.globalAlpha = a; blit(im2, ox, oy, dw, dh); ctx.globalAlpha = 1; }   // fondu entre deux images voisines
    if (lb) { if (endQuad && fi < 3) { lb.style.transform = homography(1800, 900, endQuad.map(([x, y]) => [ox + x * dw, oy + y * dh])); lb.style.opacity = Math.max(0, 1 - fi / 2.5); } else lb.style.opacity = 0; }
    if (quad) { gs.style.transform = homography(1600, 900, quad.map(([x, y]) => [ox + x * dw, oy + y * dh])); gs.style.opacity = 1; } else gs.style.opacity = 0;
  }
  // lecture d'une séquence à vitesse régulière (le ralenti de départ et d'arrivée est déjà dans le rendu),
  // avec fondu entre deux images voisines pour un mouvement continu
  const lerpQ = (q1, q2, a) => q1 && q2 ? q1.map((p, j) => [p[0] + (q2[j][0] - p[0]) * a, p[1] + (q2[j][1] - p[1]) * a]) : q1;
  const play = (sq, quads, ms) => new Promise((res) => {
    const t0 = performance.now();
    const f = (t) => { if (ov.dataset.skip) return res(); const k = Math.min(1, (t - t0) / ms), x = k * (sq.n - 1), i = Math.min(sq.n - 1, Math.floor(x)), j = Math.min(sq.n - 1, i + 1), a = x - i;
      draw(sq.imgs[i], quads && lerpQ(quads[i], quads[j], a), x / (sq.n - 1), quads && quads[sq.n - 1], sq.name.startsWith('bridge') ? 99 : x, sq.imgs[j], a); if (k < 1) requestAnimationFrame(f); else res(); };
    requestAnimationFrame(f);
  });
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const ready = (sq) => Promise.all(sq.at.map((im) => im.complete ? 0 : new Promise((r) => { im.onload = im.onerror = r; })));

  async function go(r) {
    const href = r.dataset.href;
    if (still()) { location.href = href; return; }
    if (r.dataset.mode === 'photo') return goPhoto(r, href);
    ov.querySelectorAll('[data-k=dest]').forEach((e) => (e.textContent = r.dataset.dest));
    ov.querySelectorAll('[data-k=flight]').forEach((e) => (e.textContent = r.dataset.flight));
    ov.querySelectorAll('[data-k=gate]').forEach((e) => (e.textContent = r.dataset.gate));
    ov.querySelectorAll('[data-k=time]').forEach((e) => (e.textContent = r.dataset.time));
    if (!lb) { lb = board.cloneNode(true); lb.removeAttribute('id'); lb.querySelectorAll('[id]').forEach((e) => e.removeAttribute('id')); lb.classList.remove('on'); lb.style.opacity = 0; ov.insertBefore(lb, gs); }
    delete ov.dataset.skip; ov.className = 'boarding on s1 fresh'; void ov.offsetWidth;   // fondu enchaîné depuis le hall
    ov.querySelector('.skip').onclick = () => { ov.dataset.skip = 1; location.href = href; };
    document.documentElement.style.overflow = 'hidden';
    if (window.agHall) await window.agHall.toEnd();
    const g = seq('gate' + r.dataset.k, NG), br = seq('bridge' + r.dataset.k, NB);
    await ready(g); const meta = await g.meta;
    requestAnimationFrame(() => requestAnimationFrame(() => ov.classList.remove('fresh')));
    await play(g, meta && meta.gate, 2600);   // on presse le pas puis on s'arrête à la porte
    ov.className = 'boarding on s2'; await wait(1700);                                                     // carte scannée
    ov.className = 'boarding on s3'; await ready(br); gs.style.opacity = 0; if (lb) lb.style.opacity = 0;
    await play(br, null, 2800);                                                // la passerelle
    ov.className = 'boarding on s3 s5'; await wait(550);
    location.href = href;
  }

  // vol AG 007 : pas de porte 3D. Carte scannée → séquence 1 « Australia » (écran de vol : l'avion fait le trajet, puis Four Mile Beach en couches, koala)
  // → séquence 2 « Wildlife Habitat » (photos de terrain) → page. Uniquement des photos et vidéos réelles.
  const au = document.getElementById('autr');
  let auDone = null, auMaps = null;
  function auLoad() {
    if (auDone || !au) return auDone;
    const port = innerHeight > innerWidth;
    const ims = [];
    au.querySelectorAll('[data-bg]').forEach((e) => { const u = port && e.dataset.bgv ? e.dataset.bgv : e.dataset.bg; const im = new Image(); im.src = u; ims.push(im); e.style.backgroundImage = `url("${u}")`; });
    au.querySelectorAll('img[data-src]').forEach((e) => { e.src = e.dataset.src; ims.push(e); });
    if (window.agIFEPreload) window.agIFEPreload();
    const mp = fetch('australia/maps.json').then((r) => r.json()).then((m) => (auMaps = m)).catch(() => null);
    return (auDone = Promise.all([mp, ...ims.map((im) => im.complete ? 0 : new Promise((r) => { im.onload = im.onerror = r; }))]));
  }
  async function goPhoto(r, href) {
    ov.querySelectorAll('[data-k=dest]').forEach((e) => (e.textContent = r.dataset.dest));
    ov.querySelectorAll('[data-k=flight]').forEach((e) => (e.textContent = r.dataset.flight));
    ov.querySelectorAll('[data-k=gate]').forEach((e) => (e.textContent = r.dataset.gate));
    ov.querySelectorAll('[data-k=time]').forEach((e) => (e.textContent = r.dataset.time));
    delete ov.dataset.skip; ov.className = 'boarding on s1 fresh'; void ov.offsetWidth;
    ov.querySelector('.skip').onclick = () => { ov.dataset.skip = 1; location.href = href; };
    document.documentElement.style.overflow = 'hidden'; gs.style.opacity = 0;
    const ld = auLoad();
    ov.className = 'boarding on s2'; await Promise.all([wait(1700), Promise.race([ld, wait(2500)])]);   // carte scannée
    if (ov.dataset.skip) return;
    const phs = [...au.querySelectorAll('.ph')], fw = document.getElementById('ifew');
    au.className = 'au-tr on'; void au.offsetWidth; au.classList.add('v1'); ov.className = 'boarding on s3';
    // séquence 1 : l'écran de vol, l'avion fait le trajet Luxembourg → Cairns
    if (auMaps && window.agIFE) await window.agIFE(fw, auMaps.world, { ms: 5600 }); else await wait(1500);
    await wait(250); if (ov.dataset.skip) return;
    au.className = 'au-tr on v2'; await wait(1900); if (ov.dataset.skip) return;   // Four Mile Beach, en couches
    au.className = 'au-tr on v3'; await wait(1700); if (ov.dataset.skip) return;   // le koala se dévoile
    au.className = 'au-tr on v4'; phs.forEach((p, i) => setTimeout(() => p.classList.add('on'), 150 + i * 170));   // séquence 2 : Wildlife Habitat
    await wait(2500); if (ov.dataset.skip) return;
    au.className = 'au-tr on v4 v5'; ov.className = 'boarding on s3 s5'; await wait(550);
    location.href = href;
  }
  addEventListener('pageshow', (e) => { if (e.persisted) { ov.className = 'boarding'; if (au) { au.className = 'au-tr'; au.querySelectorAll('.ph').forEach((p) => p.classList.remove('on')); } document.documentElement.style.overflow = ''; } });
})();
