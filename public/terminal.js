/* Terminal (page d'accueil) : écran des départs vivant + embarquement dans la 3D.
   Clic sur un vol → marche accélérée jusqu'à SA porte (séquence rendue, l'écran de porte affiche le vol)
   → carte d'embarquement scannée → passerelle : la destination est visible au bout, on la traverse → page. */
(() => {
  const board = document.getElementById('board'); if (!board) return;
  const still = () => document.body.classList.contains('still');
  const rows = [...board.querySelectorAll('.fl')];
  const F = './frames/', NG = 52, NB = 36;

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
    return (cache[name] = { n, name, at, imgs: Array.from({ length: n }, (_, i) => ({ im: at[i >> 2], c: i & 3 })), meta: name === 'bridge' ? null : fetch(`${F}${name}/board.json`).then((r) => r.json()).catch(() => null) }); };
  const idle = window.requestIdleCallback || ((f) => setTimeout(f, 1500));
  idle(() => rows.forEach((r) => (seq('gate' + r.dataset.k, NG), seq('bridge', NB))));

  rows.forEach((r) => {
    const rem = r.querySelector('.rem');
    r.addEventListener('mouseenter', () => { rem.textContent = 'GO TO GATE'; rem.classList.add('go'); seq('gate' + r.dataset.k, NG); });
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
      draw(sq.imgs[i], quads && lerpQ(quads[i], quads[j], a), x / (sq.n - 1), quads && quads[sq.n - 1], x, sq.imgs[j], a); if (k < 1) requestAnimationFrame(f); else res(); };
    requestAnimationFrame(f);
  });
  // Passerelle (la même pour tous les vols). L'avion du rendu est remplacé par la vue de la destination :
  // position de l'ouverture [gauche, haut, droite, bas] sur l'image 1280×720, mesurée sur le rendu puis interpolée.
  const DOOR = [[0, 629, 312, 669, 391], [8, 629, 312, 670, 392], [16, 629, 309, 676, 400], [20, 629, 306, 682, 410], [24, 626, 302, 692, 422], [28, 619, 296, 704, 438], [32, 605, 285, 729, 467], [35, 586, 271, 770, 501]];
  const VIEW = { 'ksi-saturn': 'ksi-saturn-salle', 'fashion-lab': 'fashion-lab-salle', globalcareer: 'ui_globe', 'child-n-fun': 'childnfun-salle', australia: 'four-mile-reflets' };
  const views = {}, view = (r) => { const d = r.dataset.href.split('/')[0]; if (!views[d]) { views[d] = new Image(); views[d].src = `./${d}/img/${VIEW[d]}.webp`; } return views[d]; };
  const door = (x) => { let i = 0; while (i < DOOR.length - 2 && x > DOOR[i + 1][0]) i++; const p = DOOR[i], q = DOOR[i + 1], k = Math.min(1, (x - p[0]) / (q[0] - p[0])); return [1, 2, 3, 4].map((j) => p[j] + (q[j] - p[j]) * k); };
  function drawB(sq, x, z, vw, fade) {   // x : image de la séquence ; z : 0 → 1, traversée de l'ouverture
    const dpr = Math.min(2, devicePixelRatio || 1), W = innerWidth, H = innerHeight;
    if (cv.width !== W * dpr) { cv.width = W * dpr; cv.height = H * dpr; }
    const i = Math.min(sq.n - 1, Math.floor(x)), j = Math.min(sq.n - 1, i + 1), a = x - i, s = Math.max(W / 1280, H / 720), ox = (W - 1280 * s) / 2, oy = (H - 720 * s) / 2;
    let [l, t, r, b] = door(x); l = ox + l * s; r = ox + r * s; t = oy + t * s; b = oy + b * s;
    const cx = (l + r) / 2, cy = (t + b) / 2, Q = Math.pow(Math.max(W / (r - l), H / (b - t)) * 1.03, z), X = cx + (W / 2 - cx) * z, Y = cy + (H / 2 - cy) * z;
    const blit = (f) => { const w = f.im.naturalWidth / 2, h = f.im.naturalHeight / 2; ctx.drawImage(f.im, (f.c & 1) * w, (f.c >> 1) * h, w, h, ox, oy, 1280 * s, 720 * s); };
    ctx.setTransform(dpr * Q, 0, 0, dpr * Q, dpr * (X - cx * Q), dpr * (Y - cy * Q));
    ctx.globalAlpha = fade; blit(sq.imgs[i]); if (a > 0.01) { ctx.globalAlpha = a * fade; blit(sq.imgs[j]); } ctx.globalAlpha = fade;
    const w = (r - l) * Q, h = (b - t) * Q, L = X - w / 2, T = Y - h / 2;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.save(); ctx.beginPath(); ctx.rect(L, T, w, h); ctx.clip();
    if (vw.naturalWidth) { const k = Math.max(w / vw.naturalWidth, h / vw.naturalHeight), iw = vw.naturalWidth * k, ih = vw.naturalHeight * k; ctx.drawImage(vw, X - iw / 2, Y - ih / 2, iw, ih); }
    else { ctx.fillStyle = '#12141c'; ctx.fillRect(L, T, w, h); }
    // même voile sombre que la page d'arrivée, pour enchaîner sans coupure
    const g = ctx.createLinearGradient(0, H, 0, 0); g.addColorStop(0, `rgba(9,9,11,${.97 * z})`); g.addColorStop(.55, `rgba(9,9,11,${.8 * z})`); g.addColorStop(1, `rgba(9,9,11,${.6 * z})`); ctx.fillStyle = g; ctx.fillRect(L, T, w, h);
    ctx.restore(); ctx.strokeStyle = '#23252b'; ctx.lineWidth = Math.max(2, w * .035); ctx.strokeRect(L, T, w, h); ctx.globalAlpha = 1;
  }
  const walk = (sq, vw) => new Promise((res) => {
    const t0 = performance.now(), A = 1700, B = 800;
    const f = (t) => { if (ov.dataset.skip) return res(); const e = Math.max(0, t - t0), z = Math.min(1, Math.max(0, (e - A) / B));
      drawB(sq, Math.min(1, e / A) * (sq.n - 1), z * z * (2 - z), vw, Math.min(1, e / 260)); if (z < 1) requestAnimationFrame(f); else res(); };
    requestAnimationFrame(f);
  });
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const ready = (sq) => Promise.all(sq.at.map((im) => im.complete ? 0 : new Promise((r) => { im.onload = im.onerror = r; })));

  async function go(r) {
    const href = r.dataset.href;
    if (still()) { location.href = href; return; }
    ov.querySelectorAll('[data-k=dest]').forEach((e) => (e.textContent = r.dataset.dest));
    ov.querySelectorAll('[data-k=flight]').forEach((e) => (e.textContent = r.dataset.flight));
    ov.querySelectorAll('[data-k=gate]').forEach((e) => (e.textContent = r.dataset.gate));
    ov.querySelectorAll('[data-k=time]').forEach((e) => (e.textContent = r.dataset.time));
    if (!lb) { lb = board.cloneNode(true); lb.removeAttribute('id'); lb.querySelectorAll('[id]').forEach((e) => e.removeAttribute('id')); lb.classList.remove('on'); lb.style.opacity = 0; ov.insertBefore(lb, gs); }
    delete ov.dataset.skip; ov.className = 'boarding on s1 fresh'; void ov.offsetWidth;   // fondu enchaîné depuis le hall
    ov.querySelector('.skip').onclick = () => { ov.dataset.skip = 1; location.href = href; };
    document.documentElement.style.overflow = 'hidden';
    if (window.agHall) await window.agHall.toEnd();
    const g = seq('gate' + r.dataset.k, NG), br = seq('bridge', NB), vw = view(r);
    await ready(g); const meta = await g.meta;
    requestAnimationFrame(() => requestAnimationFrame(() => ov.classList.remove('fresh')));
    await play(g, meta && meta.gate, 2600);   // on presse le pas puis on s'arrête à la porte
    ov.className = 'boarding on s2'; await wait(1700);                                                     // carte scannée
    if (ov.dataset.skip) return;
    await ready(br); ov.className = 'boarding on s3'; gs.style.opacity = 0; if (lb) lb.style.opacity = 0;
    await walk(br, vw); if (ov.dataset.skip) return;
    try { sessionStorage.setItem('ag-arr', '1'); } catch (e) {}   // la page d'arrivée s'ouvre sans rideau
    location.href = href;
  }

  addEventListener('pageshow', (e) => { if (e.persisted) { ov.className = 'boarding'; document.documentElement.style.overflow = ''; } });
})();
