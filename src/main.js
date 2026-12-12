import '@fontsource-variable/archivo/wdth.css';
import '@fontsource/instrument-serif/latin-400-italic.css';
import './style.css';
import CONTENT from './content.json';
import TOWER from './generated/tower.json';

/* La Tour d'Alex — version pré-calculée.
   Toutes les images ont été rendues dans Blender (dossier blender/). Le site ne fait que les afficher
   au rythme du scroll : fluide sur n'importe quel ordinateur ou téléphone.

   Parcours : une « station » par salle (bureau, puis un étage par projet), puis le contact.
   Entre deux stations : on ressort de la salle (images à l'envers), les portes de l'ascenseur se ferment,
   la cabine descend, les portes s'ouvrent, on avance dans la salle suivante. */

const $ = (s) => document.querySelector(s);
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const sg = (f, a, b) => clamp((f - a) / (b - a), 0, 1);
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const BASE = document.body.dataset.base ?? import.meta.env.BASE_URL;
const esc = (v) => String(v ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

/* ---------- les stations ---------- */
const projects = Object.fromEntries(CONTENT.projects.map((p) => [p.slug, p]));
const LOBBY = TOWER.rooms.find((r) => r.slug === 'lobby');
const upper = TOWER.rooms.filter((r) => r.slug !== 'lobby');
// numéro d'étage = position dans la tour (bureau tout en haut, hall = G)
const rooms = upper.map((r, i) => ({ ...r, ...(r.slug === 'office' ? { title: CONTENT.office.title } : projects[r.slug]), n: String(upper.length - i).padStart(2, '0') }));
const STATIONS = [...rooms, { slug: LOBBY ? 'lobby' : 'contact', title: CONTENT.contact.title, n: 'G', contact: true, focus: LOBBY?.focus }];
const floorLabel = (s) => (s.n === 'G' ? 'Ground floor' : `Floor ${s.n}`);
const N = STATIONS.length;

/* ---------- chargement des images ---------- */
const url = (name, i) => `${BASE}frames/${name}/${String(i).padStart(3, '0')}.webp`;
const seqs = {};
function seq(name, count) {
  const imgs = new Array(count + 1);
  return (seqs[name] = { name, count, imgs, loaded: 0 });
}
const ELEV = seq('elevator', TOWER.elevator.count);
rooms.forEach((r) => seq(r.slug, r.count));
if (LOBBY) seq('lobby', LOBBY.count);

function load(s, i) {
  if (s.imgs[i]) return s.imgs[i].p;
  const im = new Image();
  im.decoding = 'async';
  const p = new Promise((ok) => {
    im.onload = () => { s.loaded++; ok(); };
    im.onerror = () => ok();
  });
  im.src = url(s.name, i);
  s.imgs[i] = { im, p };
  return p;
}
/** Image prête la plus proche de i (évite un écran vide pendant le chargement). */
function frame(s, i) {
  i = clamp(Math.round(i), 1, s.count);
  for (let d = 0; d < s.count; d++) {
    for (const j of [i - d, i + d]) {
      const e = j >= 1 && j <= s.count && s.imgs[j];
      if (e && e.im.complete && e.im.naturalWidth) return e.im;
    }
  }
  return null;
}
async function loadAll(s, step = 1) {
  const order = [];
  for (let i = s.count; i >= 1; i -= step) order.push(i);
  for (let k = 0; k < order.length; k += 6) await Promise.all(order.slice(k, k + 6).map((i) => load(s, i)));
}

/* ---------- HUD : panneaux, points, afficheur d'ascenseur ---------- */
const hud = $('#hud'), dotsEl = $('#dots'), panels = [];
STATIONS.forEach((s, k) => {
  const sec = document.createElement('section');
  sec.className = 'st';
  if (s.slug === 'office') {
    sec.classList.add('intro');
    sec.innerHTML = `<div class="box"><span class="tag accent">Alexandre Graas · ICN Business School · Nancy → Berlin</span><h1 class="big">Alex</h1><h2 class="big"><span class="serif accent">Brand</span> &amp; marketing</h2></div>`;
  } else if (s.contact) {
    sec.classList.add('end');
    const S = CONTENT.site || {};
    const links = (S.email ? `<a href="mailto:${esc(S.email)}">${esc(S.email)}</a>` : '<span>[email to add]</span>')
      + (S.linkedin ? `<a href="${esc(S.linkedin)}" target="_blank" rel="noopener">LinkedIn ↗</a>` : '<span>[LinkedIn to add]</span>')
      + (S.pdf ? `<a href="${esc(BASE + S.pdf)}" download>Portfolio PDF ↓</a>` : '');
    sec.innerHTML = `<div class="box"><span class="tag accent">An idea, a project?</span><h2 class="big">Let's talk.</h2><div class="links">${links}</div><a class="pill" href="../index.html">Back to the portfolio</a> <button class="pill ghost" data-top type="button">Ride up again ↑</button></div>`;
  } else {
    sec.classList.add(s.panel === 'r' ? 'r' : 'l');
    const extra = (s.role ? `<p class="role"><b>My role:</b> ${esc(s.role)}</p>` : '')
      + (s.team?.length ? `<p class="team"><span class="serif">with</span> ${s.team.map(esc).join(', ')}</p>` : '');
    sec.innerHTML = `<div class="box"><span class="floorlab">Floor ${esc(s.n)}</span><span class="tag">${esc(s.tag)}</span><h2 class="big">${esc(s.title)}</h2><div class="more"><p>${esc(s.text)}</p>${extra}<ul class="chips">${(s.chips || []).map((c) => `<li>${esc(c)}</li>`).join('')}</ul>${s.link ? `<a class="pill case" href="${esc(BASE + s.link)}">View the case study ↗</a>` : ''}</div><button class="toggle" type="button" aria-expanded="false">Read more</button></div>`;
    const tg = sec.querySelector('.toggle');
    tg.addEventListener('click', () => { const o = sec.classList.toggle('open'); tg.setAttribute('aria-expanded', o); tg.textContent = o ? 'Show less' : 'Read more'; });
  }
  hud.insertBefore(sec, $('#hint'));
  panels.push(sec);
  const b = document.createElement('button');
  b.type = 'button';
  b.setAttribute('aria-label', `Go to: ${s.title}`);
  b.addEventListener('click', () => goto(k));
  dotsEl.appendChild(b);
});
const dots = [...dotsEl.children];
hud.querySelectorAll('[data-top]').forEach((b) => b.addEventListener('click', () => goto(0)));

/* titres trop longs : on réduit jusqu'à ce qu'ils tiennent */
function fitTitles() {
  panels.forEach((sec) => {
    const h = sec.querySelector('h2.big');
    if (!h || sec.classList.contains('intro') || sec.classList.contains('end')) return;
    h.style.fontSize = '';
    let size = parseFloat(getComputedStyle(h).fontSize), n = 20;
    while (h.scrollWidth > h.clientWidth + 1 && size > 18 && n--) { size *= 0.92; h.style.fontSize = size + 'px'; }
  });
}

/* ---------- scroll : 1 station = max(640, 1,5 écran) ---------- */
let STEP = 1;
const sp = $('#sp');
function layout() {
  STEP = Math.max(640, innerHeight * 1.5);
  sp.style.height = (N - 1) * STEP + innerHeight + 'px';
}
function goto(k) { scrollTo({ top: k * STEP, behavior: reduce ? 'auto' : 'smooth' }); }
addEventListener('keydown', (e) => {
  if (e.target.closest?.('input,textarea')) return;
  const k = Math.round(scrollY / STEP);
  if (['PageDown', 'ArrowRight'].includes(e.key)) { e.preventDefault(); goto(Math.min(N - 1, k + 1)); }
  if (['PageUp', 'ArrowLeft'].includes(e.key)) { e.preventDefault(); goto(Math.max(0, k - 1)); }
});

/* ---------- dessin ---------- */
const canvas = $('#gl'), ctx = canvas.getContext('2d');
let W = 1, H = 1, dpr = 1;
function resize() {
  dpr = Math.min(devicePixelRatio || 1, 2);
  W = canvas.width = Math.round(innerWidth * dpr);
  H = canvas.height = Math.round(innerHeight * dpr);
  layout(); fitTitles();
}
/** Dessine une image en « cover », centrée sur fx (0–1, point d'intérêt horizontal) ; dx/dy = tremblement. */
function draw(im, alpha = 1, fx = 0.5, dx = 0, dy = 0) {
  if (!im) return;
  const s = Math.max(W / im.naturalWidth, H / im.naturalHeight) * 1.02;
  const w = im.naturalWidth * s, h = im.naturalHeight * s;
  const x = clamp(W / 2 - fx * w, W - w, 0), y = (H - h) / 2;
  ctx.globalAlpha = alpha;
  ctx.drawImage(im, x + dx * dpr, y + dy * dpr, w, h);
  ctx.globalAlpha = 1;
}
function glare(alpha) {       // lumière du palier quand les portes s'ouvrent sur le rez-de-chaussée
  ctx.globalAlpha = alpha; ctx.fillStyle = '#0A0E33'; ctx.fillRect(0, 0, W, H); ctx.globalAlpha = 1;
}

/* ---------- boucle ---------- */
const bar = $('#bar'), lab = $('#lab'), hint = $('#hint'), lift = $('#lift'), liftNum = $('#liftNum'), liftName = $('#liftName');
let smoothP = 0, last = -1;
const portrait = () => innerWidth < innerHeight;

function render(t) {
  const tgt = clamp(scrollY / ((N - 1) * STEP), 0, 1);
  smoothP = reduce ? tgt : smoothP + (tgt - smoothP) * 0.1;
  if (Math.abs(tgt - smoothP) < 1e-5) smoothP = tgt;
  const u = smoothP * (N - 1), seg = Math.min(N - 2, Math.floor(u)), f = u - seg;
  const from = STATIONS[seg], to = STATIONS[seg + 1];
  const A = seqs[from.slug], B = seqs[to.slug] ?? null;
  const fxA = portrait() ? from.focus ?? 0.5 : 0.5, fxB = portrait() ? to.focus ?? 0.5 : 0.5;
  const E = ELEV.count;

  ctx.fillStyle = '#0A0E33'; ctx.fillRect(0, 0, W, H);
  // phases : sortie .00–.30 · fermeture .30–.40 · descente .40–.62 · ouverture .62–.74 · entrée .74–1
  if (f < 0.3) {
    const k = A.count - sg(f, 0, 0.3) * (A.count - 1);
    draw(frame(A, k), 1, fxA);
    if (f > 0.26) draw(frame(ELEV, E), sg(f, 0.26, 0.3));
  } else if (f < 0.4) {
    draw(frame(ELEV, E - sg(f, 0.3, 0.4) * (E - 1)));
  } else if (f < 0.62) {
    const sh = reduce ? 0 : 1.2;
    draw(frame(ELEV, 1), 1, 0.5, Math.sin(t * 0.045) * sh, Math.sin(t * 0.07) * sh);
  } else if (f < 0.74) {
    draw(frame(ELEV, 1 + sg(f, 0.62, 0.74) * (E - 1)));
  } else if (B) {
    draw(frame(ELEV, E));
    draw(frame(B, 1 + sg(f, 0.74, 1) * (B.count - 1)), sg(f, 0.74, 0.79), fxB);
  } else {
    draw(frame(ELEV, E));
    glare(sg(f, 0.74, 0.9));
  }

  // panneaux de texte
  panels.forEach((el, i) => {
    const d = u - i;
    const o = d >= 0 ? 1 - sg(d, 0.05, 0.17) : sg(d, -0.1, -0.02);
    el.style.opacity = o;
    el.style.visibility = o < 0.01 ? 'hidden' : 'visible';
    el.style.transform = `translateY(${(1 - o) * 26}px)`;
  });
  // afficheur d'ascenseur
  lift.style.opacity = sg(f, 0.28, 0.38) * (1 - sg(f, 0.72, 0.82));
  const shown = f < 0.51 ? from : to;
  liftNum.textContent = shown.n;
  liftName.textContent = shown.title;
  // progression
  bar.style.transform = `scaleX(${smoothP})`;
  const k = Math.round(clamp(u, 0, N - 1));
  if (k !== last) {
    last = k;
    lab.textContent = floorLabel(STATIONS[k]);
    dots.forEach((b, i) => b.classList.toggle('on', i === k));
  }
  hint.style.opacity = scrollY > 40 ? 0 : 1;
  requestAnimationFrame(render);
}

/* ---------- démarrage ---------- */
const loader = $('#loader'), loaderBar = $('#loaderBar');
addEventListener('resize', resize);
resize();
if (document.fonts?.ready) document.fonts.ready.then(fitTitles);
(async () => {
  // d'abord ce qu'on voit à l'arrivée (bureau) et l'ascenseur, puis le reste en arrière-plan
  const first = seqs[rooms[0].slug];
  const essentials = [load(first, first.count)];
  for (let i = 1; i <= ELEV.count; i++) essentials.push(load(ELEV, i));
  let done = 0;
  essentials.forEach((p) => p.then(() => { done++; loaderBar.style.transform = `scaleX(${done / essentials.length})`; }));
  await Promise.all(essentials);
  loader.classList.add('done');
  requestAnimationFrame(render);
  for (const r of rooms) await loadAll(seqs[r.slug]);
  if (LOBBY) await loadAll(seqs.lobby);
})();
