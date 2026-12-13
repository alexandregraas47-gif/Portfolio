/* Hall 3D de l'accueil : séquence d'images pilotée par le défilement (on traverse le terminal),
   et l'écran des départs DE LA SCÈNE est vivant : l'écran HTML est posé dessus en perspective
   (homographie à partir des 4 coins exportés par Blender pour chaque image), cliquable et animé. */
(async () => {
  const sec = document.querySelector('.hall'), cv = document.getElementById('hallc'); if (!sec || !cv) return;
  const ctx = cv.getContext('2d'), N = 36, B = './frames/terminal/';
  const intro = document.getElementById('intro'), live = document.getElementById('board'), hint = document.getElementById('endhint');
  let data = null; try { data = await (await fetch(B + 'board.json')).json(); } catch (e) {}
  const LW = 1800, LH = 900;

  const imgs = [];
  const load = (i) => new Promise((res) => { const im = new Image(); im.decoding = 'async'; im.onload = res; im.onerror = res; im.src = `${B}${String(i).padStart(3, '0')}.webp`; imgs[i] = im; });
  await load(N); load(1); for (let i = 2; i < N; i++) load(i);

  const still = () => document.body.classList.contains('still');
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  let W = 0, H = 0, dpr = 1, last = -1, lastP = -1, ps = -1;
  const size = () => { dpr = Math.min(2, devicePixelRatio || 1); W = cv.clientWidth; H = cv.clientHeight; cv.width = W * dpr; cv.height = H * dpr; last = -1; lastP = -1; };
  addEventListener('resize', size); size();
  const near = (i) => { for (let d = 0; d < N; d++) for (const j of [i - d, i + d]) { const im = imgs[j]; if (j >= 1 && j <= N && im && im.complete && im.naturalWidth) return j; } return 0; };

  // cadrage : plein cadre, mais sur écran étroit (téléphone) on recule et on centre l'écran des départs pour qu'il tienne en entier
  function fit(im, nq) {
    const iw = im.naturalWidth, ih = im.naturalHeight; let s = Math.max(W / iw, H / ih), cx = 0.5, cy = 0.5;
    if (nq) {
      const xs = nq.map((p) => p[0]), ys = nq.map((p) => p[1]), qw = Math.max(...xs) - Math.min(...xs);
      cx = xs.reduce((a, b) => a + b) / 4; cy = ys.reduce((a, b) => a + b) / 4;
      s = Math.max(Math.min(W / iw, H / ih), Math.min(s, (0.96 * W) / (qw * iw)));
    }
    const dw = iw * s, dh = ih * s;
    const ox = dw > W ? Math.min(0, Math.max(W - dw, W / 2 - cx * dw)) : (W - dw) / 2;
    const oy = dh > H ? Math.min(0, Math.max(H - dh, H / 2 - cy * dh)) : (H - dh) / 2;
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
    const r = sec.getBoundingClientRect(), span = sec.offsetHeight - innerHeight;
    const target = still() ? 1 : clamp(-r.top / span);
    ps = Math.abs(target - ps) < 0.0004 || ps < 0 ? target : ps + (target - ps) * 0.14;   // caméra lissée : elle suit la molette sans à-coups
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
        const { ox, oy, dw, dh } = fit(im, nq);
        if (key !== last) {
          ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
          if (dw < W - 1 || dh < H - 1) { const c = Math.max(W / im.naturalWidth, H / im.naturalHeight), cw = im.naturalWidth * c, ch = im.naturalHeight * c; ctx.globalAlpha = 0.28; ctx.drawImage(im, (W - cw) / 2, (H - ch) / 2, cw, ch); ctx.globalAlpha = 1; }
          ctx.drawImage(im, ox, oy, dw, dh);
          if (b > 0.01) { ctx.globalAlpha = b; ctx.drawImage(imgs[j], ox, oy, dw, dh); ctx.globalAlpha = 1; }
          last = key;
        }
        if (nq) {
          const q = nq.map(([x, y]) => [ox + x * dw, oy + y * dh]);
          live.style.transform = homography(LW, LH, q);
          live.style.opacity = 1;
        }
      }
      const end = walk > 0.97;
      live.classList.toggle('on', walk > 0.55);
      hint.classList.toggle('on', end);
      intro.style.opacity = 1 - clamp(p / 0.14); intro.style.transform = `translateY(${-clamp(p / 0.14) * 40}px)`;
      intro.style.visibility = p > 0.15 ? 'hidden' : 'visible';
    }
    requestAnimationFrame(frame);
  }
  frame();
})();
