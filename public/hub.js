/* Bulles des destinations : mémorise les bulles ouvertes, met à jour l'accueil et la fin de page, gère FR/EN.
   <body data-dest="australia" data-bubble="role|project|extras" data-lang-key="au-lang"> */
(() => {
  const b = document.body.dataset, KEY = 'ag-seen', ALL = ['role', 'project', 'extras'];
  let seen = {}; try { seen = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) {}
  if (b.bubble) { const s = new Set(seen[b.dest] || []); s.add(b.bubble); seen[b.dest] = [...s]; try { localStorage.setItem(KEY, JSON.stringify(seen)); } catch (e) {} }

  let lang = 'en';
  if (b.langKey) { try { lang = localStorage.getItem(b.langKey) || (b.langKey === 'au-lang' && (navigator.language || '').startsWith('fr') ? 'fr' : 'en'); } catch (e) {} }
  const L = {
    en: { open: 'Stop', here: ['Start here', 'Now click here', 'Last one, click here'], seen: 'Seen · open again', left: (n) => `${3 - n} of 3 done`, gd: ['Three stops. Start with number 1.', 'Stop 1 done. Your next stop is lit up.', 'One stop left.', 'You have seen everything here. Ready for the next flight?'] },
    fr: { open: 'Étape', here: ['Commencer ici', 'Maintenant, cliquez ici', 'La dernière, cliquez ici'], seen: 'Vue · rouvrir', left: (n) => `${3 - n} sur 3`, gd: ['Trois étapes. Commencez par la 1.', 'Une étape faite. La suivante est allumée.', 'Plus qu’une étape.', 'Vous avez tout vu ici. Prêt pour le prochain vol ?'] }
  };
  document.querySelectorAll('[data-fr]').forEach((e) => (e.dataset.en = e.innerHTML));
  function paint() {
    try { seen = JSON.parse(localStorage.getItem(KEY)) || seen; } catch (e) {}
    const mine = seen[b.dest] || [], left = ALL.filter((x) => !mine.includes(x)), t = L[lang];
    if (b.langKey) document.documentElement.lang = lang;
    document.querySelectorAll('[data-fr]').forEach((e) => (e.innerHTML = lang === 'fr' ? e.dataset.fr : e.dataset.en));
    document.querySelectorAll('.hb-lang button').forEach((x) => x.setAttribute('aria-pressed', x.dataset.lang === lang));
    document.querySelectorAll('.bub').forEach((x) => { const s = mine.includes(x.dataset.b); x.classList.toggle('seen', s); x.classList.toggle('next', x.dataset.b === left[0]); x.querySelector('.st').textContent = s ? t.seen : x.dataset.b === left[0] ? t.here[3 - left.length] : t.open + ' ' + (ALL.indexOf(x.dataset.b) + 1); x.querySelector('.no-b').textContent = s ? '✓' : ALL.indexOf(x.dataset.b) + 1; });
    const hb = document.querySelector('.hb'); if (hb) { hb.classList.toggle('done', !left.length);  hb.querySelector('.gd').textContent = t.gd[3 - left.length]; const at = left.length ? ALL.indexOf(left[0]) : 2; requestAnimationFrame(() => requestAnimationFrame(() => hb.querySelector('.rte').style.setProperty('--p', at / 2))); }
  }
  /* clic sur une bulle : elle s'agrandit sur son résumé ; lire le résumé suffit à la cocher */
  let from = null;
  const main = document.querySelector('.hb');
  const shut = () => { const o = document.querySelector('.sm.on'); if (!o) return; o.classList.remove('on'); main.inert = false; document.documentElement.style.overflow = ''; from?.focus({ preventScroll: true }); };
  document.querySelectorAll('.bub').forEach((x) => x.addEventListener('click', (e) => {
    if (e.ctrlKey || e.metaKey || e.shiftKey || e.button) return;
    const o = document.getElementById('sm-' + x.dataset.b); if (!o) return;
    e.preventDefault(); e.stopImmediatePropagation();
    const c = x.querySelector('.o').getBoundingClientRect();
    o.style.setProperty('--x', c.left + c.width / 2 + 'px'); o.style.setProperty('--y', c.top + c.height / 2 + 'px'); o.style.setProperty('--r0', c.width / 2 + 'px');
    o.scrollTop = 0; o.getBoundingClientRect(); o.classList.add('on'); from = x; main.inert = true; document.documentElement.style.overflow = 'hidden';
    o.querySelector('h2').focus({ preventScroll: true });
    const s = new Set(seen[b.dest] || []); s.add(x.dataset.b); seen[b.dest] = [...s]; try { localStorage.setItem(KEY, JSON.stringify(seen)); } catch (_) {}
    setTimeout(paint, 700);
  }));
  document.querySelectorAll('.sm-n').forEach((x) => x.addEventListener('click', () => { shut(); if (x.dataset.to) setTimeout(() => document.querySelector(`.bub[data-b=${x.dataset.to}]`).click(), 520); }));
  document.querySelectorAll('.sm-x').forEach((x) => x.addEventListener('click', shut));
  addEventListener('keydown', (e) => { if (e.key === 'Escape') shut(); });
  document.querySelectorAll('.hb-lang button,.lang button').forEach((x) => x.addEventListener('click', () => { lang = x.dataset.lang; try { localStorage.setItem(b.langKey, lang); } catch (e) {} paint(); }));
  addEventListener('pageshow', (e) => { if (e.persisted) { shut(); paint(); } });

  // Australie : petit globe, le vol Luxembourg → Cairns tourne en boucle
  const mini = document.getElementById('mini');
  if (mini && window.agIFE) addEventListener('load', () => fetch('maps.json').then((r) => r.json()).then((M) => agIFE(mini, M.world, { ms: 7000, loop: !document.body.classList.contains('still') })).catch(() => {}));

  paint();
})();
