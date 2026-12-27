/* Modules interactifs des études de cas : chacun ne démarre que si sa section est présente */
(()=>{const still=()=>document.body.classList.contains('still');
const io=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;io.unobserve(e.target);const el=e.target,end=+el.dataset.count,t0=performance.now();if(still()||isNaN(end))return;const s=t=>{const k=Math.min(1,(t-t0)/1400);el.textContent=Math.round(end*(1-Math.pow(1-k,4)));if(k<1)requestAnimationFrame(s)};requestAnimationFrame(s)}),{threshold:.6});
document.querySelectorAll('[data-count]').forEach(n=>io.observe(n));
/* galerie : glisser à la souris */
const r=document.getElementById('rail');if(!r)return;let down=false,sx=0,sl=0,moved=0;
r.addEventListener('pointerdown',e=>{if(e.pointerType!=='mouse')return;down=true;moved=0;sx=e.clientX;sl=r.scrollLeft;r.classList.add('drag')});
addEventListener('pointerup',()=>{down=false;r.classList.remove('drag')});
r.addEventListener('pointermove',e=>{if(!down)return;moved+=Math.abs(e.movementX);r.scrollLeft=sl-(e.clientX-sx)});
const lb=document.getElementById('lb');document.querySelectorAll('.shot .ph').forEach(f=>f.onclick=()=>{if(moved>6)return;const i=f.querySelector('img');lb.firstChild.src=i.src;lb.firstChild.alt=i.alt;lb.classList.add('on')});lb.onclick=()=>lb.classList.remove('on');
addEventListener('keydown',e=>{if(e.key==='Escape')lb.classList.remove('on')});})();
(()=>{if(!document.getElementById('seats'))return;const F=[{c:[['Business',8,'#d4af6a'],['Premium Economy',10,'#8aa0c8'],['Economy',26,'#46597e']],t:'Three classes: Business, Premium Economy, Economy.'},{c:[['Business',10,'#d4af6a'],['Premium Economy',12,'#8aa0c8'],['Economy',14,'#46597e']],t:'Ultra-long-range version, three classes.'},{c:[['Business',8,'#d4af6a'],['Premium Economy',8,'#8aa0c8'],['Economy',24,'#46597e']],t:'Three classes on the 787.'},{c:[['Business',8,'#d4af6a'],['Economy',30,'#46597e']],t:'Two classes on the A321.'}];
const g=document.getElementById('seats'),cl=document.getElementById('cls');
function fleet(i){const f=F[i],n=f.c.reduce((a,c)=>a+c[1],0);let x=100,h='';const w=410/n;f.c.forEach(([_,k,col])=>{for(let j=0;j<k;j++){h+='<rect x="'+(x+1)+'" y="56" width="'+(w-2)+'" height="12" rx="2" fill="'+col+'"/><rect x="'+(x+1)+'" y="72" width="'+(w-2)+'" height="12" rx="2" fill="'+col+'"/>';x+=w}});g.innerHTML=h;
cl.innerHTML=f.c.map(c=>'<span style="color:'+c[2]+'">■</span> '+c[0]).join('   ')+'<br><b>'+f.t+'</b> Seat map illustrative (portfolio animation).'}
const T=[['Silver','linear-gradient(135deg,#e6e9ee,#8d939c)','#111'],['Gold','linear-gradient(135deg,#f3dc9b,#b88a3a)','#1a1205'],['Midnight','linear-gradient(135deg,#1b2a55,#070b18)','#e8dcc0'],['Onyx','linear-gradient(135deg,#2a2a2a,#000)','#d4af6a']];
const card=document.getElementById('card'),tier=document.getElementById('tier');
document.querySelectorAll('.tabs').forEach(tb=>{const bs=[...tb.children];bs.forEach(b=>b.onclick=()=>{bs.forEach(x=>x.setAttribute('aria-selected',x===b));const i=+b.dataset.i;
if(tb.dataset.g==='fleet')fleet(i);else{card.style.setProperty('--cg',T[i][1]);card.style.color=T[i][2];tier.textContent=T[i][0]}})});fleet(0);
const mi=document.getElementById('mi'),f=n=>n.toLocaleString('en-US');const cv=()=>{const m=+mi.value;miv.textContent=f(m);pt.textContent=f(m);mb.textContent=f(Math.floor(m/2))};mi.oninput=cv;cv();})();
(()=>{if(!document.getElementById('outfit'))return;const ps=[...document.querySelectorAll('.piece')],o=document.getElementById('outfit');
const up=()=>{const s=ps.filter(p=>p.getAttribute('aria-pressed')==='true').map(p=>p.dataset.n);o.textContent=s.length?s.join(' + '):'Pick at least one piece from your wardrobe.'};
ps.forEach(p=>p.onclick=()=>{p.setAttribute('aria-pressed',p.getAttribute('aria-pressed')!=='true');up()});up();
const n=document.getElementById('nudge'),z=document.getElementById('snooze');
n.querySelector('.no').onclick=()=>{n.classList.add('gone');z.hidden=false};
n.querySelector('.yes').onclick=()=>{n.innerHTML='<b>Listing ready</b><span>Condition, suggested price and text generated → published by you on Vinted or Vestiaire Collective.</span>'};
const ts=[...document.querySelectorAll('.tiers button')];ts.forEach(t=>t.onclick=()=>ts.forEach(x=>x.setAttribute('aria-selected',x===t)));})();
document.querySelectorAll('.val').forEach(v=>v.onclick=()=>v.setAttribute('aria-expanded',v.getAttribute('aria-expanded')!=='true'));
