/* Animations au défilement, dans l'esprit des pages produit d'apple.com.
   Attributs :
   data-words      → le paragraphe s'allume mot à mot en défilant
   data-tilt       → le visuel se redresse (perspective) en arrivant
   data-zoom       → l'image grandit de 0,86 à 1 en arrivant au centre
   data-parallax=n → léger décalage vertical (n = intensité, ex. 0.12)
   data-clip       → l'image se dévoile depuis un cadre resserré
   data-expand     → section collante : la carte s'agrandit jusqu'au plein écran
   data-stagger    → les enfants apparaissent l'un après l'autre
   Respecte prefers-reduced-motion et la classe body.still. */
(() => {
  const still = () => document.body.classList.contains('still') || matchMedia('(prefers-reduced-motion: reduce)').matches;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const css = document.createElement('style');
  css.textContent = `
  [data-words] .w{opacity:.18;transition:opacity .25s linear}
  [data-words] .w.on{opacity:1}
  [data-tilt]{transform-origin:50% 100%;will-change:transform}
  [data-zoom],[data-parallax]{will-change:transform}
  [data-clip]{will-change:clip-path}
  .xp{height:220vh;position:relative}
  .xp>.pin{position:sticky;top:0;height:100vh;display:flex;align-items:center;justify-content:center;overflow:hidden}
  .xp .card{position:relative;width:100%;height:100%;overflow:hidden;will-change:transform,border-radius}
  .xp .card img{width:100%;height:100%;object-fit:cover}
  .xp .cap{position:absolute;left:0;right:0;bottom:0;padding:40px clamp(20px,5vw,60px);color:#fff;background:linear-gradient(0deg,rgba(0,0,0,.7),transparent);opacity:0;transform:translateY(20px);transition:opacity .6s,transform .6s}
  .xp .cap.on{opacity:1;transform:none}
  .xp .cap h3{font-size:clamp(1.8rem,4vw,3.2rem);margin:0;font-weight:600;letter-spacing:-.03em}
  .xp .cap p{margin:8px 0 0;opacity:.85;max-width:60ch}
  [data-stagger]>*{opacity:0;transform:translateY(40px) scale(.97);transition:opacity .9s,transform .9s cubic-bezier(.2,.7,.2,1)}
  [data-stagger].in>*{opacity:1;transform:none}
  body.still [data-stagger]>*{opacity:1;transform:none}
  body.still [data-words] .w{opacity:1}
  @media (prefers-reduced-motion:reduce){[data-stagger]>*{opacity:1;transform:none}[data-words] .w{opacity:1}}`;
  document.head.appendChild(css);

  // mots
  document.querySelectorAll('[data-words]').forEach((el) => {
    const walk = (n) => [...n.childNodes].forEach((c) => {
      if (c.nodeType === 3) {
        const f = document.createDocumentFragment();
        c.textContent.split(/(\s+)/).forEach((t) => { if (!t) return; if (/^\s+$/.test(t)) f.append(t); else { const s = document.createElement('span'); s.className = 'w'; s.textContent = t; f.append(s); } });
        c.replaceWith(f);
      } else if (c.nodeType === 1) walk(c);
    });
    walk(el); el._w = [...el.querySelectorAll('.w')];
  });
  // décalage des enfants
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { threshold: 0.12 });
  document.querySelectorAll('[data-stagger]').forEach((g) => { [...g.children].forEach((c, i) => (c.style.transitionDelay = i * 110 + 'ms')); io.observe(g); });

  const words = [...document.querySelectorAll('[data-words]')], tilts = [...document.querySelectorAll('[data-tilt]')],
    zooms = [...document.querySelectorAll('[data-zoom]')], pars = [...document.querySelectorAll('[data-parallax]')],
    clips = [...document.querySelectorAll('[data-clip]')], xps = [...document.querySelectorAll('.xp')];
  let ticking = false;
  function frame() {
    ticking = false;
    const vh = innerHeight, S = still();
    for (const el of words) {
      const r = el.getBoundingClientRect(), p = S ? 1 : clamp((vh * 0.85 - r.top) / (r.height + vh * 0.35));
      const n = Math.round(p * el._w.length); el._w.forEach((w, i) => w.classList.toggle('on', i < n));
    }
    for (const el of tilts) {
      const r = el.getBoundingClientRect(), p = S ? 1 : clamp((vh - r.top) / (vh * 0.75));
      el.style.transform = `perspective(1400px) rotateX(${(1 - p) * 24}deg) scale(${0.9 + 0.1 * p}) translateY(${(1 - p) * 40}px)`;
    }
    for (const el of zooms) {
      const r = el.getBoundingClientRect(), p = S ? 1 : clamp((vh - r.top) / (vh * 0.9));
      el.style.transform = `scale(${0.86 + 0.14 * p})`;
    }
    for (const el of pars) {
      const r = el.getBoundingClientRect(), k = +el.dataset.parallax || 0.1;
      el.style.transform = S ? '' : `translateY(${((r.top + r.height / 2) - vh / 2) * -k}px)`;
    }
    for (const el of clips) {
      const r = el.getBoundingClientRect(), p = S ? 1 : clamp((vh - r.top) / (vh * 0.8));
      const i = (1 - p) * 14; el.style.clipPath = `inset(${i}% ${i}% ${i}% ${i}% round ${24 + (1 - p) * 40}px)`;
    }
    for (const x of xps) {
      const r = x.getBoundingClientRect(), span = r.height - vh, p = S ? 1 : clamp(-r.top / (span * 0.7));
      const card = x.querySelector('.card'), w = innerWidth;
      const s0 = Math.min(0.62, (w - 40) / w);
      card.style.transform = `scale(${s0 + (1 - s0) * p})`;
      card.style.borderRadius = `${(1 - p) * 36}px`;
      x.querySelector('.cap')?.classList.toggle('on', p > 0.85);
    }
  }
  const req = () => { if (!ticking) { ticking = true; requestAnimationFrame(frame); } };
  addEventListener('scroll', req, { passive: true }); addEventListener('resize', req);
  new MutationObserver(req).observe(document.body, { attributes: true, attributeFilter: ['class'] });
  frame();
})();
