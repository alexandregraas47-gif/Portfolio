/* Bulles des destinations : mémorise les bulles ouvertes, met à jour l'accueil et la fin de page, gère FR/EN.
   <body data-dest="australia" data-bubble="role|project|extras" data-lang-key="au-lang"> */
(() => {
  const b = document.body.dataset, KEY = 'ag-seen', ALL = ['role', 'project', 'extras'];
  let seen = {}; try { seen = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) {}
  if (b.bubble) { const s = new Set(seen[b.dest] || []); s.add(b.bubble); seen[b.dest] = [...s]; try { localStorage.setItem(KEY, JSON.stringify(seen)); } catch (e) {} }

  let lang = 'en';
  if (b.langKey) { try { lang = localStorage.getItem(b.langKey) || (b.langKey === 'au-lang' && (navigator.language || '').startsWith('fr') ? 'fr' : 'en'); } catch (e) {} }
  const L = {
    en: { open: 'Open', seen: 'Opened · read again', left: (n) => n === 3 ? 'Three bubbles to open' : n ? `${3 - n} of 3 opened` : 'All three opened', end: (n) => n > 1 ? 'Two more bubbles to open.' : n ? 'One last bubble to open.' : 'All three bubbles opened.', go: (n) => n ? '← Go back and open the next one' : '← Back to the destination' },
    fr: { open: 'Ouvrir', seen: 'Ouverte · relire', left: (n) => n === 3 ? 'Trois bulles à ouvrir' : n ? `${3 - n} sur 3 ouverte${n === 1 ? 's' : ''}` : 'Les trois sont ouvertes', end: (n) => n > 1 ? 'Encore deux bulles à ouvrir.' : n ? 'Une dernière bulle à ouvrir.' : 'Les trois bulles sont ouvertes.', go: (n) => n ? '← Revenir ouvrir la suivante' : '← Retour à la destination' }
  };
  document.querySelectorAll('[data-fr]').forEach((e) => (e.dataset.en = e.innerHTML));
  function paint() {
    try { seen = JSON.parse(localStorage.getItem(KEY)) || seen; } catch (e) {}
    const mine = seen[b.dest] || [], left = ALL.filter((x) => !mine.includes(x)), t = L[lang];
    if (b.langKey) document.documentElement.lang = lang;
    document.querySelectorAll('[data-fr]').forEach((e) => (e.innerHTML = lang === 'fr' ? e.dataset.fr : e.dataset.en));
    document.querySelectorAll('.hb-lang button').forEach((x) => x.setAttribute('aria-pressed', x.dataset.lang === lang));
    document.querySelectorAll('.bub').forEach((x) => { const s = mine.includes(x.dataset.b); x.classList.toggle('seen', s); x.classList.toggle('next', x.dataset.b === left[0]); x.querySelector('.st').textContent = s ? t.seen : t.open; });
    document.querySelectorAll('.ce-d li').forEach((x) => { const s = mine.includes(x.dataset.b); x.classList.toggle('seen', s); x.querySelector('i').textContent = s ? '✓' : ALL.indexOf(x.dataset.b) + 1; });
    const hb = document.querySelector('.hb'); if (hb) { hb.classList.toggle('done', !left.length); hb.querySelector('.cnt').textContent = t.left(left.length); }
    const ce = document.querySelector('.ce'); if (ce) { ce.querySelector('h2').textContent = t.end(left.length); ce.querySelector('.ag-btn').textContent = t.go(left.length); }
  }
  document.querySelectorAll('.hb-lang button,.lang button').forEach((x) => x.addEventListener('click', () => { lang = x.dataset.lang; try { localStorage.setItem(b.langKey, lang); } catch (e) {} paint(); }));
  addEventListener('pageshow', (e) => { if (e.persisted) paint(); });
  const ce = document.querySelector('.ce'), bk = document.querySelector('.cs-back');
  if (ce && bk) new IntersectionObserver((es) => bk.classList.toggle('off', es[0].isIntersecting), { threshold: 0.2 }).observe(ce);
  paint();
})();
