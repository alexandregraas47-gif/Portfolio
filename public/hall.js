/* Hall 3D de l'accueil : séquence d'images jouée au clic (on traverse le terminal jusqu'à l'écran des départs),
   et l'écran des départs DE LA SCÈNE est vivant : l'écran HTML est posé dessus en perspective
   (homographie à partir des 4 coins exportés par Blender pour chaque image), cliquable et animé. */
(async () => {
  const sec = document.querySelector('.hall'), cv = document.getElementById('hallc'); if (!sec || !cv) return;
  const ctx = cv.getContext('2d'), N = 106, B = './frames/terminal/';
  const intro = document.getElementById('intro'), live = document.getElementById('board'), hint = document.getElementById('endhint');
  let data = null; try { data = await (await fetch(B + 'board.json')).json(); } catch (e) {}
  const LW = 1800, LH = 900;

  // images regroupées par 4 (planche 2×2) : l'image i est la case (i-1)%4 de la planche ceil(i/4)
  const at = [], A = Math.ceil(N / 4);
  const load = (a) => new Promise((res) => { const im = new Image(); im.decoding = 'async'; im.onload = res; im.onerror = res; im.src = `${B}a${String(a).padStart(2, '0')}.webp`; at[a] = im; });
  const imgs = new Proxy([], { get: (_, k) => { const i = +k; return i >= 1 && i <= N ? { im: at[Math.ceil(i / 4)], c: (i - 1) & 3, get complete() { return this.im && this.im.complete; }, get naturalWidth() { return this.im ? this.im.naturalWidth / 2 : 0; }, get naturalHeight() { return this.im ? this.im.naturalHeight / 2 : 0; } } : undefined; } });
  const FIRST = 37, A0 = Math.ceil(FIRST / 4);   // la marche commence à l'image 37 : avant, un poteau coupe l'écran des départs
  await load(A0); await load(A); for (let a = A0 + 1; a < A; a++) load(a);
  const blit = (f, x, y, w, h) => { const iw = f.naturalWidth, ih = f.naturalHeight; ctx.drawImage(f.im, (f.c & 1) * iw, (f.c >> 1) * ih, iw, ih, x, y, w, h); };

  const still = () => document.body.classList.contains('still');
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  let W = 0, H = 0, dpr = 1, last = -1, lastP = -1, ps = -1, mv = null;
  const START = (FIRST - 1) / (N - 1) * 0.85, STOP = 84 / 105 * 0.85;   // arrêt sur l'image 85 / 106 : l'écran est lisible et cliquable, sans coller au tableau
  const go = (b, ms) => new Promise((res) => { if (still()) ms = 1; mv = { a: Math.max(START, ps), b, t0: performance.now(), ms, res }; });
  const btn = document.getElementById('walkbtn');
  if (btn) btn.addEventListener('click', () => { btn.disabled = true; go(STOP, 2800); });
  // avant l'embarquement, on finit la marche jusqu'au point de départ des séquences de porte
  window.agHall = { toEnd: () => go(0.85, 700) };
  const size = () => { dpr = Math.min(2, devicePixelRatio || 1); W = cv.clientWidth; H = cv.clientHeight; cv.width = W * dpr; cv.height = H * dpr; last = -1; lastP = -1; };
  addEventListener('resize', size); size();
  const near = (i) => { for (let d = 0; d < N; d++) for (const j of [i - d, i + d]) { const im = imgs[j]; if (j >= 1 && j <= N && im && im.complete && im.naturalWidth) return j; } return 0; };

  // cadrage : plein cadre, mais sur écran étroit (téléphone) on recule et on centre l'écran des départs pour qu'il tienne en entier
  function fit(im, nq, far) {
    const iw = im.naturalWidth, ih = im.naturalHeight; let s = Math.max(W / iw, H / ih), cx = 0.5, cy = 0.5;
    if (nq) {
      const xs = nq.map((p) => p[0]), ys = nq.map((p) => p[1]), qw = Math.max(...xs) - Math.min(...xs);
      cx = xs.reduce((a, b) => a + b) / 4; cy = ys.reduce((a, b) => a + b) / 4;
      s = Math.max(Math.min(W / iw, H / ih), Math.min(s, (0.96 * W) / (qw * iw)));
      if (s * iw >= W && s * ih >= H) s *= 1 + 0.12 * far;   // au départ, une marge pour centrer l'écran et le remonter au-dessus du nom
    }
    const dw = iw * s, dh = ih * s;
    const ox = dw > W ? Math.min(0, Math.max(W - dw, W / 2 - cx * dw)) : (W - dw) / 2;
    const oy = dh > H ? Math.min(0, Math.max(H - dh, H * (0.5 - 0.1 * far) - cy * dh)) : (H - dh) / 2;
    return { ox, oy, dw, dh };
  }

  // homographie : rectangle (0,0)-(w,h) → quadrilatère (TL, TR, BR, BL)
  function homography(w, h, q) {
    const src = [[0, 0], [w, 0], [w, h], [0, h]], A = [], bv = [];
    for (let k = 0; k < 4; k++) {
      const [x, y] = src[k], [u, v] = q[k];
      A.push([x, y, 1, 0, 0, 0, -u * x, -u * y]); bv.push(u);
      A.push([0, 0, 0, x, y, 1, -v * x, -v * y]); bv.push(v);
    }
    // élimination de Gauss
    for (let c = 0; c < 8; c++) {
      let p = c; for (let r = c + 1; r < 8; r++) if (Math.abs(A[r][c]) > Math.abs(A[p][c])) p = r;
      [A[c], A[p]] = [A[p], A[c]]; [bv[c], bv[p]] = [bv[p], bv[c]];
      for (let r = 0; r < 8; r++) if (r !== c) { const f = A[r][c] / A[c][c]; for (let k = c; k < 8; k++) A[r][k] -= f * A[c][k]; bv[r] -= f * bv[c]; }
    }
    const m = bv.map((v, i) => v / A[i][i]); // a b c d e f g h
    return `matrix3d(${m[0]},${m[3]},0,${m[6]},${m[1]},${m[4]},0,${m[7]},0,0,1,0,${m[2]},${m[5]},0,1)`;
  }

  function frame() {
    // plus de défilement : la caméra avance au clic (bouton « Click here »), en douceur, et s'arrête à distance de l'écran
    const now = performance.now(), k = mv ? clamp((now - mv.t0) / mv.ms) : 1, e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
    ps = mv ? mv.a + (mv.b - mv.a) * e : ps < 0 ? START : ps;
    if (mv && k >= 1) { const r = mv.res; mv = null; r && r(); }
    const p = ps;
    const walk = clamp(p / 0.85), x = 1 + walk * (N - 1), i0 = Math.floor(x), ok = (j) => { const im = imgs[j]; return im && im.complete && im.naturalWidth; };
    const i = ok(i0) ? i0 : near(i0), j = Math.min(N, i0 + 1), b = i === i0 && ok(j) ? x - i0 : 0;   // fondu entre deux images voisines
    const key = i + ':' + b.toFixed(3);
    if (p !== lastP || last < 0 || key !== last) {
      lastP = p;
      const im = imgs[i];
      if (im) {
        const F0 = data && data.frames && data.frames[i - 1], F1 = data && data.frames && data.frames[j - 1];
        const nq = F0 && F1 && b ? F0.map((q, n) => [q[0] + (F1[n][0] - q[0]) * b, q[1] + (F1[n][1] - q[1]) * b]) : F0;
        const { ox, oy, dw, dh } = fit(im, nq, clamp((STOP - p) / (STOP - START)));
        if (key !== last) {
          ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
          if (dw < W - 1 || dh < H - 1) { const c = Math.max(W / im.naturalWidth, H / im.naturalHeight), cw = im.naturalWidth * c, ch = im.naturalHeight * c; ctx.globalAlpha = 0.28; blit(im, (W - cw) / 2, (H - ch) / 2, cw, ch); ctx.globalAlpha = 1; }
          blit(im, ox, oy, dw, dh);
          if (b > 0.01) { ctx.globalAlpha = b; blit(imgs[j], ox, oy, dw, dh); ctx.globalAlpha = 1; }
          last = key;
        }
        if (nq) {
          const q = nq.map(([x, y]) => [ox + x * dw, oy + y * dh]);
          live.style.transform = homography(LW, LH, q);
          live.style.opacity = 1;
        }
      }
      const end = p >= STOP - 0.002;
      live.classList.toggle('on', end);
      hint.classList.toggle('on', end);
      const gone = clamp((p - START) / 0.06); intro.style.opacity = 1 - gone; intro.style.transform = `translateY(${gone * 40}px)`;
      intro.style.visibility = gone >= 1 ? 'hidden' : 'visible';
    }
    requestAnimationFrame(frame);
  }
  if (location.hash === '#flights') { ps = STOP; mv = null; }   // retour d'une destination : on arrive directement devant le tableau
  frame();
})();
