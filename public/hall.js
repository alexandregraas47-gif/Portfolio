/* Hall 3D de l'accueil : séquence d'images pilotée par le défilement (entrée dans le terminal),
   puis zoom sur l'écran des départs, qui laisse la place à l'écran HTML cliquable. */
(async () => {
  const sec = document.querySelector('.hall'), cv = document.getElementById('hallc'); if (!sec || !cv) return;
  const ctx = cv.getContext('2d'), N = 36, B = './frames/terminal/';
  const intro = document.getElementById('intro'), veil = document.getElementById('veil'), bw = document.getElementById('boardwrap');
  let board = { corners: [[0.32, 0.34], [0.59, 0.34], [0.59, 0.58], [0.32, 0.58]] };
  try { board = await (await fetch(B + 'board.json')).json(); } catch (e) {}
  const xs = board.corners.map((c) => c[0]), ys = board.corners.map((c) => c[1]);
  const R = { x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) };
  const imgs = []; let ready = 0;
  const load = (i) => new Promise((res) => { const im = new Image(); im.decoding = 'async'; im.onload = () => { ready++; res(); }; im.onerror = res; im.src = `${B}${String(i).padStart(3, '0')}.webp`; imgs[i] = im; });
  await load(1); load(N); for (let i = 2; i < N; i++) load(i);
  const still = () => document.body.classList.contains('still');
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), ease = (t) => t * t * (3 - 2 * t);
  let W = 0, H = 0, dpr = 1, last = -1;
  const size = () => { dpr = Math.min(2, devicePixelRatio || 1); W = cv.clientWidth; H = cv.clientHeight; cv.width = W * dpr; cv.height = H * dpr; last = -1; };
  addEventListener('resize', size); size();
  const near = (i) => { for (let d = 0; d < N; d++) for (const j of [i - d, i + d]) { const im = imgs[j]; if (j >= 1 && j <= N && im && im.complete && im.naturalWidth) return im; } return null; };
  function frame() {
    const r = sec.getBoundingClientRect(), span = sec.offsetHeight - innerHeight;
    const p = still() ? 1 : clamp(-r.top / span);
    const walk = clamp(p / 0.62), zoom = ease(clamp((p - 0.62) / 0.26)), show = clamp((p - 0.8) / 0.12);
    const i = Math.max(1, Math.round(1 + walk * (N - 1))), im = near(i);
    // image en « cover »
    if (im) {
      const s = Math.max(W / im.naturalWidth, H / im.naturalHeight), dw = im.naturalWidth * s, dh = im.naturalHeight * s, ox = (W - dw) / 2, oy = (H - dh) / 2;
      if (i !== last) { ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.drawImage(im, ox, oy, dw, dh); last = i; }
      // rectangle de l'écran dans la fenêtre
      const sx = ox + R.x0 * dw, sy = oy + R.y0 * dh, sw = (R.x1 - R.x0) * dw, sh = (R.y1 - R.y0) * dh;
      const tw = Math.min(1100, W * 0.94), k = 1 + (tw / sw - 1) * zoom;
      const cx = sx + sw / 2, cy = sy + sh / 2;
      const tx = cx + (W / 2 - cx) * zoom - cx * k, ty = cy + (H / 2 - cy) * zoom - cy * k;
      cv.style.transform = zoom > 0 ? `translate(${tx}px,${ty}px) scale(${k})` : '';
      cv.style.filter = `blur(${zoom * 6}px) brightness(${1 - zoom * 0.45})`;
      // l'écran HTML part de la taille de l'écran 3D et grandit avec lui
      const k0 = sw / tw, kk = k0 + (1 - k0) * zoom;
      const px = cx + (W / 2 - cx) * zoom, py = cy + (H / 2 - cy) * zoom;
      bw.style.transform = `translate(${px - W / 2}px,${py - H / 2}px) translate(-50%,-50%) scale(${kk})`;
      bw.style.opacity = show; bw.classList.toggle('on', show > 0.6);
    }
    intro.style.opacity = 1 - clamp(p / 0.14); intro.style.transform = `translateY(${-clamp(p / 0.14) * 40}px)`;
    veil.style.opacity = zoom * 0.9;
    requestAnimationFrame(frame);
  }
  frame();
})();
