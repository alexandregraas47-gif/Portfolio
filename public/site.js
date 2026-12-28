/* Socle commun : barre, progression, curseur, rideau de transition, lettres qui montent,
   apparitions, boutons magnétiques, bandeau qui suit la vitesse de défilement.
   La page indique sa racine avec <body data-root="./"> ou "../". */
(() => {
  const root = document.body.dataset.root || './';
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const K = 'ag-still';
  let still = reduce; try { still = still || localStorage.getItem(K) === '1'; } catch (e) {}
  document.body.classList.toggle('still', still);

  // barre + progression + grain + curseur + rideau
  const bar = document.createElement('header'); bar.className = 'ag-bar';
  bar.innerHTML = `<a class="ag-mono" href="${root}index.html" data-cur="Home">AG<i>Alexandre Graas</i></a>
  <nav class="ag-nav"><a href="${root}index.html#work">Work</a><a class="opt" href="${root}index.html#about">About</a><a href="${root}index.html#contact">Contact</a><button class="ag-still opt" type="button">${still ? 'Motion on' : 'Less motion'}</button></nav>`;
  const prog = document.createElement('div'); prog.className = 'ag-prog';
  const grain = document.createElement('div'); grain.className = 'ag-grain';
  const cur = document.createElement('div'); cur.className = 'ag-cur'; cur.innerHTML = '<span></span>';
  const cu = document.createElement('div'); cu.className = 'ag-curtain'; cu.innerHTML = '<em>AG</em>';
  document.body.prepend(bar, prog, grain, cur, cu);
  bar.querySelector('.ag-still').onclick = (e) => { still = !still; document.body.classList.toggle('still', still); e.target.textContent = still ? 'Motion on' : 'Less motion'; try { localStorage.setItem(K, still ? '1' : ''); } catch (er) {} };
  // on arrive de la passerelle : le décor est déjà là, pas de rideau
  let arr = false; try { arr = sessionStorage.getItem('ag-arr') === '1'; sessionStorage.removeItem('ag-arr'); } catch (e) {}
  if (arr) { cu.style.transition = 'none'; cu.classList.add('out'); document.body.classList.add('arr'); setTimeout(() => (cu.style.transition = ''), 100); }
  else requestAnimationFrame(() => requestAnimationFrame(() => cu.classList.add('out')));
  addEventListener('pageshow', (e) => { if (e.persisted) cu.classList.add('out'); });
  // rideau à la sortie vers une page du site
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a'); if (!a || still || e.metaKey || e.ctrlKey || a.target === '_blank') return;
    const href = a.getAttribute('href') || ''; if (!href || href.startsWith('#') || href.startsWith('http') || href.includes('#')) return;
    e.preventDefault(); cu.classList.remove('out'); cu.classList.add('in'); setTimeout(() => (location.href = a.href), 520);
  });

  // lettres qui montent
  document.querySelectorAll('[data-split]').forEach((el) => {
    el.classList.add('ag-split'); let k = 0;
    const lines = el.innerHTML.split(/<br\s*\/?>/i);
    el.innerHTML = lines.map((ln) => {
      const tmp = document.createElement('span'); tmp.innerHTML = ln;
      const out = [];
      tmp.childNodes.forEach((n) => {
        const txt = n.textContent, wrap = n.nodeType === 1 ? n.cloneNode(false) : null;
        const chars = txt.split(/(\s+)/).map((w) => /^\s*$/.test(w) ? w : `<span class="wd">${[...w].map((c) => `<span class="ch" style="transition-delay:${(k++) * 32}ms">${c}</span>`).join('')}</span>`).join('');
        if (wrap) { wrap.innerHTML = chars; out.push(wrap.outerHTML); } else out.push(chars);
      });
      return `<span class="ln">${out.join('')}</span>`;
    }).join('<br>');
  });
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('on'); io.unobserve(e.target); } }), { threshold: 0.15 });
  setTimeout(() => document.querySelectorAll('[data-split],.ag-up').forEach((el) => io.observe(el)), 250);

  // curseur + boutons magnétiques
  if (matchMedia('(hover:hover)').matches) {
    let x = innerWidth / 2, y = innerHeight / 2, cx = x, cy = y;
    addEventListener('mousemove', (e) => { x = e.clientX; y = e.clientY; cur.style.opacity = 1; });
    const loop = () => { cx += (x - cx) * 0.2; cy += (y - cy) * 0.2; cur.style.transform = `translate(${cx}px,${cy}px)`; requestAnimationFrame(loop); }; loop();
    document.addEventListener('mouseover', (e) => { const t = e.target.closest('[data-cur]'); cur.classList.toggle('big', !!t); cur.firstChild.textContent = t ? t.dataset.cur : ''; });
    document.querySelectorAll('.ag-btn,[data-mag]').forEach((b) => {
      b.addEventListener('mousemove', (e) => { if (still) return; const r = b.getBoundingClientRect(); b.style.transform = `translate(${(e.clientX - r.left - r.width / 2) * 0.25}px,${(e.clientY - r.top - r.height / 2) * 0.3}px)`; });
      b.addEventListener('mouseleave', () => (b.style.transform = ''));
    });
  }

  // progression + bandeaux qui accélèrent avec le défilement
  const marqs = [...document.querySelectorAll('.ag-marq .tr')]; let off = 0, last = scrollY, v = 0;
  const tick = () => {
    const h = document.documentElement.scrollHeight - innerHeight; prog.style.transform = `scaleX(${h > 0 ? scrollY / h : 0})`;
    const d = scrollY - last; last = scrollY; v += (d - v) * 0.1;
    if (!still) { off -= 0.6 + Math.abs(v) * 0.35; marqs.forEach((m, i) => { const w = m.scrollWidth / 2; const o = ((off % w) - w) % w; m.style.transform = `translateX(${i % 2 ? -w - o : o}px)`; }); }
    requestAnimationFrame(tick);
  }; tick();
})();
