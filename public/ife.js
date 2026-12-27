/* Écran de divertissement en vol (IFE) : carte du trajet LUX → MUC → SIN → CNS,
   un avion long-courrier vu de dessus suit les trois segments, la caméra l'accompagne.
   Distances réelles (orthodromie) : 431 + 10 057 + 5 007 km. Aucune autre donnée inventée.
   agIFE(conteneur, maps.world, { ms, loop }) → Promise résolue à l'arrivée (sauf en boucle). */
(() => {
  const KM = [431, 10057, 5007], TOT = KM.reduce((a, b) => a + b);
  // silhouette dessinée pour le portfolio : biréacteur long-courrier, ailes en flèche, nez vers le haut
  const PLANE = '<g class="ife-pl"><path d="M0-21c1.7 0 2.4 3 2.4 6v10.5l17.2 8.6v2.7L2.4 3.5v9l6.2 4.6v2.1L0 17.6l-8.6 1.6v-2.1l6.2-4.6v-9l-17.2 3.3v-2.7l17.2-8.6V-15c0-3 .7-6 2.4-6z" fill="#fff"/><rect x="-9.6" y="-1.2" width="2.6" height="6" rx="1.2" fill="#cfd8ea"/><rect x="7" y="-1.2" width="2.6" height="6" rx="1.2" fill="#cfd8ea"/></g>';
  const fmt = (n) => Math.round(n).toLocaleString('en-GB');
  const tz = () => { try { return new Intl.DateTimeFormat('en-GB', { timeZone: 'Australia/Brisbane', hour: '2-digit', minute: '2-digit' }).format(new Date()); } catch (e) { return '--:--'; } };
  window.agIFE = (el, w, o = {}) => new Promise((res) => {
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
})();
