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
  let W = 0, H = 0, dpr = 1, last = -1, lastP = -1;
  const size = () => { dpr = Math.min(2, devicePixelRatio || 1); W = cv.clientWidth; H = cv.clientHeight; cv.width = W * dpr; cv.height = H * dpr; last = -1; lastP = -1; };
  addEventListener('resize', size); size();
  const near = (i) => { for (let d = 0; d < N; d++) for (const j of [i - d, i + d]) { const im = imgs[j]; if (j >= 1 && j <= N && im && im.complete && im.naturalWidth) return im; } return null; };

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
    const p = still() ? 1 : clamp(-r.top / span);
    if (p !== lastP || last < 0) {
      lastP = p;
      const walk = clamp(p / 0.85), f = 1 + walk * (N - 1), i = Math.round(f), im = near(i);
      if (im) {
        const s = Math.max(W / im.naturalWidth, H / im.naturalHeight), dw = im.naturalWidth * s, dh = im.naturalHeight * s, ox = (W - dw) / 2, oy = (H - dh) / 2;
        if (i !== last) { ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.drawImage(im, ox, oy, dw, dh); last = i; }
        if (data && data.frames && data.frames[i - 1]) {
          const q = data.frames[i - 1].map(([x, y]) => [ox + x * dw, oy + y * dh]);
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
