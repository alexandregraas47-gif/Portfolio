/* Écran de divertissement en vol (IFE) : globe 3D (imagerie satellite NASA Blue Marble avec relief, three.js),
   un A350 suit le trajet LUX → MUC → SIN → CNS, caméra fixe sur le globe entier.
   Sans WebGL : repli sur la carte plane (ife2d).
   Distances réelles (orthodromie) : 431 + 10 057 + 5 007 km. Aucune autre donnée inventée.
   agIFE(conteneur, maps.world, { ms, loop }) → Promise résolue à l'arrivée (sauf en boucle). */
(() => {
  const KM = [431, 10057, 5007], TOT = KM.reduce((a, b) => a + b);
  // silhouette dessinée pour le portfolio : biréacteur long-courrier, ailes en flèche, nez vers le haut
  const PLANE = '<g class="ife-pl"><path d="M0-21c1.7 0 2.4 3 2.4 6v10.5l17.2 8.6v2.7L2.4 3.5v9l6.2 4.6v2.1L0 17.6l-8.6 1.6v-2.1l6.2-4.6v-9l-17.2 3.3v-2.7l17.2-8.6V-15c0-3 .7-6 2.4-6z" fill="#fff"/><rect x="-9.6" y="-1.2" width="2.6" height="6" rx="1.2" fill="#cfd8ea"/><rect x="7" y="-1.2" width="2.6" height="6" rx="1.2" fill="#cfd8ea"/></g>';
  const fmt = (n) => Math.round(n).toLocaleString('en-GB');
  const tz = () => { try { return new Intl.DateTimeFormat('en-GB', { timeZone: 'Australia/Brisbane', hour: '2-digit', minute: '2-digit' }).format(new Date()); } catch (e) { return '--:--'; } };
  const ife2d = (el, w, o = {}) => new Promise((res) => {
    const ms = o.ms || 4200, P = w.pts;
    el.innerHTML = `<div class="ife">
      <div class="ife-top"><span><b>AG 007</b> · Luxembourg → Cairns</span><span class="ife-live">● Flight map</span></div>
      <svg class="ife-map" viewBox="0 0 ${w.W} ${w.H}" preserveAspectRatio="xMidYMid slice"><defs><pattern id="ifeg" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0v40" fill="none" stroke="rgba(120,160,230,.08)" stroke-width="1"/></pattern></defs>
        <rect x="-2000" y="-2000" width="5000" height="5000" fill="url(#ifeg)"/><path class="ife-land" d="${w.land}"/>
        ${w.legs.map((d) => `<path class="ife-rest" d="${d}"/><path class="ife-done" d="${d}"/>`).join('')}
        ${Object.entries(P).map(([k, [x, y]]) => `<g class="ife-pt"><circle cx="${x}" cy="${y}" r="3"/><text x="${x + 7}" y="${y + (k === 'LUX' ? -6 : k === 'MUC' ? 12 : -6)}">${k}</text></g>`).join('')}
        ${PLANE}</svg>
      <div class="ife-bot"><div><small>Distance to destination</small><b class="ife-km">${fmt(TOT)} km</b></div><div><small>Current leg</small><b class="ife-leg">LUX → MUC</b></div><div><small>Local time in Cairns</small><b>${tz()}</b></div></div>
      <div class="ife-bar"><i></i></div></div>`;
    const svg = el.querySelector('svg'), pl = el.querySelector('.ife-pl'), done = [...el.querySelectorAll('.ife-done')], km = el.querySelector('.ife-km'), lg = el.querySelector('.ife-leg'), bar = el.querySelector('.ife-bar i');
    const L = done.map((p) => p.getTotalLength()); done.forEach((p, i) => { p.style.strokeDasharray = L[i]; p.style.strokeDashoffset = L[i]; });
    // part du temps par segment : le court Luxembourg–Munich garde une durée lisible
    const share = [0.14, 0.5, 0.36], names = ['LUX → MUC', 'MUC → SIN', 'SIN → CNS'];
    const ease = (k) => k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
    let t0 = null, vb = null;
    const step = (t) => {
      if (el.dataset.stop) return res();
      t0 = t0 ?? t; let k = (t - t0) / ms; if (o.loop) k = k % 1.25; k = Math.min(1, k);
      const g = ease(k); let i = 0, acc = 0; while (i < 2 && g > acc + share[i]) { acc += share[i]; i++; }
      const f = Math.min(1, (g - acc) / share[i]);
      done.forEach((p, j) => { p.style.strokeDashoffset = j < i ? 0 : j > i ? L[j] : L[j] * (1 - f); });
      const a = done[i].getPointAtLength(L[i] * f), b = done[i].getPointAtLength(Math.min(L[i], L[i] * f + 2)), c = f > 0.99 ? done[i].getPointAtLength(L[i] * f - 2) : a;
      const ang = Math.atan2(b.y - c.y || b.y - a.y, b.x - c.x || b.x - a.x) * 180 / Math.PI + 90;
      pl.setAttribute('transform', `translate(${a.x} ${a.y}) rotate(${ang}) scale(.55)`);
      const gone = KM.slice(0, i).reduce((s, v) => s + v, 0) + KM[i] * f;
      km.textContent = fmt(TOT - gone) + ' km'; lg.textContent = names[i]; bar.style.width = (gone / TOT * 100) + '%';
      // caméra : suit l'avion, recule au milieu du long segment
      const z = 1.9 - 0.6 * Math.sin(Math.PI * g), vw = w.W / z, vh = w.H / z, tx = Math.max(0, Math.min(w.W - vw, a.x - vw / 2)), ty = Math.max(0, Math.min(w.H - vh, a.y - vh / 2));
      vb = vb ? vb.map((v, n) => v + ([tx, ty, vw, vh][n] - v) * 0.12) : [tx, ty, vw, vh];
      svg.setAttribute('viewBox', vb.map((v) => v.toFixed(1)).join(' '));
      if (k < 1 || o.loop) requestAnimationFrame(step); else res();
    };
    requestAnimationFrame(step);
  });

  // ---------- globe 3D ----------
  const BASE = (document.currentScript && document.currentScript.src || location.href).replace(/[^/]*$/, '');
  let THREEp = null;
  const three = () => (THREEp = THREEp || import(BASE + 'vendor/three.module.min.js'));
  const APT = { LUX: [49.63, 6.21], MUC: [48.35, 11.79], SIN: [1.36, 103.99], CNS: [-16.88, 145.75] }, ORDER = ['LUX', 'MUC', 'SIN', 'CNS'];
  const texCache = {};
  const planeTex = (T) => { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
    g.translate(128, 128); g.scale(5.6, 5.6); g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = 3; g.shadowOffsetY = 1.2;
    g.fillStyle = '#fff'; g.fill(new Path2D('M0-21c1.7 0 2.4 3 2.4 6v10.5l17.2 8.6v2.7L2.4 3.5v9l6.2 4.6v2.1L0 17.6l-8.6 1.6v-2.1l6.2-4.6v-9l-17.2 3.3v-2.7l17.2-8.6V-15c0-3 .7-6 2.4-6z'));
    g.shadowColor = 'transparent'; g.fillStyle = '#cfd8ea'; g.fillRect(-9.6, -1.2, 2.6, 6); g.fillRect(7, -1.2, 2.6, 6);
    const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t; };
  async function ife3d(el, o) {
    const T = await three();
    const ms = o.ms || 4200;
    el.innerHTML = `<div class="ife ife3"><canvas class="ife-gl"></canvas><div class="ife-lbl"></div>
      <div class="ife-top"><span><b>AG 007</b> · Luxembourg → Cairns<small class="ife-leg">LUX → MUC</small></span><span class="ife-live">● Flight map</span></div>
      <div class="ife-bot"><div><small>Distance to destination</small><b class="ife-km">${fmt(TOT)} km</b></div><div><small>Local time in Cairns</small><b>${tz()}</b></div></div>
      <div class="ife-bar"><i></i></div><span class="ife-cr">Imagery: NASA Blue Marble</span></div>`;
    const cv = el.querySelector('canvas'), lbl = el.querySelector('.ife-lbl'), km = el.querySelector('.ife-km'), lg = el.querySelector('.ife-leg'), bar = el.querySelector('.ife-bar i');
    const R = new T.WebGLRenderer({ canvas: cv, antialias: true, powerPreference: 'high-performance' });
    R.setPixelRatio(Math.min(2, devicePixelRatio || 1)); R.outputColorSpace = T.SRGBColorSpace;
    const scene = new T.Scene(); scene.background = new T.Color(0x040a15);
    const cam = new T.PerspectiveCamera(34, 1, 0.01, 50);
    const load = (u, srgb) => texCache[u] || (texCache[u] = new Promise((r) => new T.TextureLoader().load(BASE + u, (t) => { if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = R.capabilities.getMaxAnisotropy(); r(t); }, undefined, () => r(null))));
    const [map, nrm, spec] = await Promise.all([load('earth/satellite.webp', true), load('earth/relief-normal.webp'), load('earth/oceans.webp')]);
    // la Terre : imagerie satellite + relief (carte de normales) + reflets sur les océans
    const earth = new T.Mesh(new T.SphereGeometry(1, 160, 120), new T.MeshPhongMaterial({ map, normalMap: nrm, normalScale: new T.Vector2(2.2, 2.2), specularMap: spec, specular: new T.Color(0x3a5070), shininess: 22 }));
    scene.add(earth);
    // atmosphère : halo bleu sur le pourtour
    scene.add(new T.Mesh(new T.SphereGeometry(1.03, 96, 64), new T.ShaderMaterial({ side: T.BackSide, transparent: true, depthWrite: false, blending: T.AdditiveBlending,
      vertexShader: 'varying vec3 n;varying vec3 v;void main(){n=normalize(normalMatrix*normal);vec4 p=modelViewMatrix*vec4(position,1.);v=normalize(-p.xyz);gl_Position=projectionMatrix*p;}',
      fragmentShader: 'varying vec3 n;varying vec3 v;void main(){float d=abs(dot(n,v));float f=smoothstep(0.,.45,d)*pow(1.-d,2.2);gl_FragColor=vec4(.38,.64,1.,1.)*f*2.8;}' })));
    // étoiles discrètes
    { const g = new T.BufferGeometry(), a = []; for (let i = 0; i < 1400; i++) { const v = new T.Vector3().randomDirection().multiplyScalar(18 + Math.random() * 10); a.push(v.x, v.y, v.z); } g.setAttribute('position', new T.Float32BufferAttribute(a, 3)); scene.add(new T.Points(g, new T.PointsMaterial({ color: 0x9fb4e8, size: 0.035, transparent: true, opacity: 0.7 }))); }
    scene.add(new T.AmbientLight(0xffffff, 0.55));
    const sun = new T.DirectionalLight(0xfff4e0, 2.3); scene.add(sun);
    // trajet : grands cercles, l'arc monte un peu au-dessus de la surface
    const ll = (la, lo, r = 1) => { const a = (lo + 180) / 360 * Math.PI * 2, t = (90 - la) * Math.PI / 180; return new T.Vector3(-Math.cos(a) * Math.sin(t) * r, Math.cos(t) * r, Math.sin(a) * Math.sin(t) * r); };
    const legs = [0, 1, 2].map((i) => { const A = ll(...APT[ORDER[i]]), B = ll(...APT[ORDER[i + 1]]), w = A.angleTo(B), n = Math.max(24, Math.round(w * 160)), pts = [];
      for (let j = 0; j <= n; j++) { const t = j / n, s = Math.sin(w), p = A.clone().multiplyScalar(Math.sin((1 - t) * w) / s).add(B.clone().multiplyScalar(Math.sin(t * w) / s)); pts.push(p.normalize().multiplyScalar(1.006 + 0.05 * Math.min(1, w) * Math.sin(Math.PI * t))); }
      const curve = new T.CatmullRomCurve3(pts), tube = new T.TubeGeometry(curve, n * 2, 0.0065, 8, false);
      const done = new T.Mesh(tube, new T.MeshBasicMaterial({ color: 0xffdc9a })); done.geometry.setDrawRange(0, 0); scene.add(done);
      const rest = new T.Line(new T.BufferGeometry().setFromPoints(curve.getPoints(n * 2)), new T.LineDashedMaterial({ color: 0xffe6b8, dashSize: 0.03, gapSize: 0.022, transparent: true, opacity: 0.75 })); rest.computeLineDistances(); scene.add(rest);
      return { curve, done, cnt: tube.index.count }; });
    // aéroports : points lumineux + étiquettes
    const ring = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); x.strokeStyle = 'rgba(255,226,174,.75)'; x.lineWidth = 9; x.beginPath(); x.arc(64, 64, 52, 0, 7); x.stroke(); x.fillStyle = '#ffe2ae'; x.beginPath(); x.arc(64, 64, 22, 0, 7); x.fill(); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; })();
    const tags = ORDER.map((k) => { const p = ll(...APT[k], 1.003), m = new T.Mesh(new T.SphereGeometry(0.008, 16, 12), new T.MeshBasicMaterial({ color: 0xffffff })); m.position.copy(p); scene.add(m);
      if (k === 'LUX' || k === 'CNS') { const s = new T.Sprite(new T.SpriteMaterial({ map: ring, transparent: true, depthTest: false })); s.scale.setScalar(0.12); s.position.copy(p); scene.add(s); }
      const d = document.createElement('span'); d.textContent = k === 'MUC' ? '' : k; lbl.appendChild(d); return { p, d, k }; });
    // l'avion : A350 en 3D (modèle d'Alexandre, livrée Singapore Airlines repeinte), axe local : x = ailes, y = nez, z = haut. Repli : silhouette 2D
    const PL = el.clientWidth < 600 ? 0.48 : 0.4;   // longueur affichée (agrandie pour rester lisible à l'échelle de la Terre)
    const plane = new T.Group(); plane.matrixAutoUpdate = false;
    // scène à part, dessinée par-dessus le globe : les ailes ne s'enfoncent jamais dans la Terre
    const sky = new T.Scene(); sky.add(plane, new T.AmbientLight(0xffffff, 1.5)); const key = new T.DirectionalLight(0xfff4e0, 2); sky.add(key, key.target);
    try {
      const { GLTFLoader } = await import(BASE + 'vendor/GLTFLoader.js');
      const [{ default: b64 }, liv] = await Promise.all([import(BASE + 'earth/a350.js'), load('earth/a350-sia.webp', true)]);
      if (liv) { liv.flipY = false; liv.needsUpdate = true; }
      const gl = await new GLTFLoader().parseAsync(Uint8Array.from(atob(b64), (c) => c.charCodeAt(0)).buffer, ''), m = gl.scene;
      const box = new T.Box3().setFromObject(m), sz = box.getSize(new T.Vector3()), ctr = box.getCenter(new T.Vector3());
      m.position.sub(ctr); const piv = new T.Group(); piv.add(m);
      // le modèle arrive nez vers -Z, haut vers +Y : on le tourne dans le repère de l'avion
      piv.rotation.set(Math.PI / 2, 0, 0); piv.scale.setScalar(PL / Math.max(sz.x, sz.y, sz.z));
      m.traverse((c) => { if (c.isMesh) c.material = new T.MeshStandardMaterial({ map: liv, color: 0xffffff, metalness: 0.05, roughness: 0.5, side: T.DoubleSide }); });
      plane.add(piv);
    } catch (e) { plane.add(new T.Mesh(new T.PlaneGeometry(0.4, 0.4), new T.MeshBasicMaterial({ map: planeTex(T), transparent: true, depthWrite: false }))); }
    const names = ['LUX → MUC', 'MUC → SIN', 'SIN → CNS'];
    const ease = (k) => k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
    let dist = 3.7; const size = () => { const w = el.clientWidth || 1, h = el.clientHeight || 1; R.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix();
      dist = Math.hypot(1, 1 / (Math.tan(17 * Math.PI / 180) * Math.min(0.88, cam.aspect * 0.84)));  /* le globe entier tient toujours à l'écran */ };
    const ro = new ResizeObserver(size); ro.observe(el); size();
    let visible = true; const io = new IntersectionObserver((es) => { visible = es[0].isIntersecting; }); io.observe(el);
    // caméra immobile, centrée entre le départ et l'arrivée (même cadrage que GlobalCareer)
    const N = new T.Vector3(0, 1, 0), camDir = ll(12, 85).normalize(), BANK = 0.3; let first = true, t0 = null, track = null;
    // trajet vu de l'écran : l'avion a toujours la queue et le nez posés sur le trait
    const FRONT = 0.7, build = () => {
      cam.position.copy(camDir).multiplyScalar(dist); cam.up.copy(N); cam.lookAt(0, 0, 0); cam.updateMatrixWorld();
      const a = []; let s = 0;
      legs.forEach((L, i) => { for (let j = i ? 1 : 0; j <= 200; j++) { const r = L.curve.getPointAt(j / 200).sub(cam.position), q = r.multiplyScalar((dist - FRONT) / -r.dot(camDir)).add(cam.position); if (a.length) s += q.distanceTo(a[a.length - 1].q); a.push({ q, s, i, f: j / 200 }); } });
      track = { a, L: s, d: dist };
    };
    const on = (s) => { const a = track.a; let n = 1; while (n < a.length - 1 && a[n].s < s) n++; const A = a[n - 1], B = a[n], u = Math.min(1, Math.max(0, (s - A.s) / (B.s - A.s || 1))); return { q: A.q.clone().lerp(B.q, u), i: B.i, f: A.i === B.i ? A.f + (B.f - A.f) * u : B.f * u }; };
    return new Promise((res) => {
      const stop = () => { ro.disconnect(); io.disconnect(); R.dispose(); res(); };
      const step = (t) => {
        if (el.dataset.stop || !el.isConnected) return stop();
        requestAnimationFrame(step); if (!visible && !first) return;
        t0 = t0 ?? t; let k = (t - t0) / ms; if (o.loop) k = k % 1.25; const end = !o.loop && k >= 1; k = Math.min(1, k);
        if (!track || track.d !== dist) build();
        const g = ease(k), c = PL / 2 + g * (track.L - PL), { i, f } = on(g * track.L), mid = on(c), tail = on(c - PL / 2).q, nose = on(c + PL / 2).q;
        legs.forEach((L, j) => L.done.geometry.setDrawRange(0, j < mid.i ? L.cnt : j > mid.i ? 0 : Math.floor(L.cnt * mid.f / 6) * 6));
        // vu du dessus, dans l'axe du trajet, à peine incliné pour laisser voir les bandes et le titre
        const fw = nose.clone().sub(tail).normalize(), x0 = new T.Vector3().crossVectors(fw, camDir), p = nose.clone().add(tail).multiplyScalar(0.5);
        const u2 = camDir.clone().multiplyScalar(Math.cos(BANK)).addScaledVector(x0, -Math.sin(BANK)), x = new T.Vector3().crossVectors(fw, u2); plane.matrix.makeBasis(x, fw, u2); plane.matrix.setPosition(p);
        const gone = KM.slice(0, i).reduce((s, v) => s + v, 0) + KM[i] * f;
        km.textContent = fmt(TOT - gone) + ' km'; lg.textContent = names[i]; bar.style.width = (gone / TOT * 100) + '%';
         
        sun.position.copy(cam.position).add(new T.Vector3().crossVectors(N, camDir).multiplyScalar(-1.6)).addScaledVector(N, 1.4);
        key.position.copy(sun.position); R.autoClear = true; R.render(scene, cam); R.autoClear = false; R.clearDepth(); R.render(sky, cam); first = false;
        const W = el.clientWidth, H = el.clientHeight, cd = cam.position.clone().normalize();
        tags.forEach(({ p: q, d }) => { const v = q.clone().project(cam), vis = q.clone().normalize().dot(cd) > 0.15 && v.z < 1;
          d.style.opacity = vis ? 1 : 0; d.style.transform = `translate(${(v.x * 0.5 + 0.5) * W + (d.textContent === 'CNS' ? -14 : 8)}px,${(-v.y * 0.5 + 0.5) * H + (d.textContent === 'CNS' ? 22 : -26)}px)`; });
        if (end) { el.dataset.stop = 1; }
      };
      requestAnimationFrame(step);
    });
  }
  window.agIFEPreload = () => { three().catch(() => {}); ['earth/satellite.webp', 'earth/relief-normal.webp', 'earth/oceans.webp', 'earth/a350-sia.webp'].forEach((u) => { const i = new Image(); i.src = BASE + u; }); };
  window.agIFE = (el, w, o = {}) => {
    delete el.dataset.stop;
    let gl = false; try { gl = !!document.createElement('canvas').getContext('webgl2'); } catch (e) {}
    if (!gl) return ife2d(el, w, o);
    return ife3d(el, o).catch(() => ife2d(el, w, o));
  };
})();
