#!/usr/bin/env node
/**
 * Pages « étude de cas » des étages sans page dédiée (GlobalCareer et ORION ont la leur).
 *   node scripts/build-cases.mjs   →  public/<slug>/index.html
 * Images : public/<slug>/img/*.webp (issues de wix-kit/images).
 */
import { writeFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const esc = (v) => String(v ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const md = (s) => esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>');

/* Types de visuels (badges) */
const BADGE = {
  render: '3D render · portfolio room',
  real: 'Real screenshot',
  ai: 'AI-generated visual',
  photo: 'Real photo',
  poster: 'Original poster',
  game: 'In-engine capture',
  data: 'Real survey data',
  anim: 'Portfolio animation',
};

const CASES = [
  /* ------------------------------------------------------------------ FASHION LAB */
  {
    slug: 'fashion-lab', floor: '06', title: 'Fashion Lab', font: "'Playfair Display'",
    theme: { bg: '#f6f1ea', bg2: '#efe7dc', panel: '#ffffff', text: '#1d1714', muted: '#6d625a', line: '#1d171422', accent: '#c8102e', accent2: '#8c0b20', on: '#ffffff' },
    eyebrow: 'Team project · Business Models & Entrepreneurship · 2026',
    tagline: 'Your wardrobe has talent.',
    status: 'Working prototype · Wix Headless · EN / DE / FR',
    hero: ['fashion-lab-salle', 'render'],
    context: 'Fashion Lab is an app concept: you photograph the clothes you own, get daily outfit ideas, chat with an AI stylist, buy or resell pieces and earn loyalty points. Our goal was to prove the concept with a usable prototype, published as a website on Wix Headless in English, German and French, and to test a freemium business model.',
    role: 'Creative direction, product strategy and AI-assisted development leadership within the team: defining features, testing each version on iPhone, iPad and desktop, and sending precise feedback, often with screenshots.',
    highlights: [
      ['Wardrobe first', 'A journey built around photographing your real clothes: outfit ideas start from the pieces you own, before any shop suggestion.'],
      ['Built-in resale', 'For every order, a resale button to Vinted or Vestiaire Collective. On the home page, a notification suggests reselling a rarely worn piece, with a generated condition, suggested price and listing text.'],
      ['A conversational AI stylist', 'A real chat that answers in the user’s language and builds outfits from the wardrobe and the shop, with a fallback mode.'],
      ['A business model with our own rules', 'A free plan and an Atelier subscription (proposed at €9.99 per month), built from our “Free vs Atelier” spreadsheet, plus a four-tier loyalty Club.'],
      ['Designed for every screen', 'Separate layouts for iPhone, iPad portrait, iPad landscape and desktop, refined through testing on real devices.'],
    ],
    interactive: 'fashion',
    gallery: [
      ['fashion-lab-site', 'real', 'The home page: orders in progress, the wardrobe and the idea of the day.'],
      ['fashion-lab-app-1', 'real', 'Presentation slide: the platform on mobile.'],
      ['fashion-lab-app-2', 'real', 'The “not worn in a while” resale nudge, in dark mode.'],
      ['fashion-lab-sondage', 'data', 'Our student survey (Google Forms, 28 respondents, October 2026). Small sample, indicative results.'],
    ],
    tools: ['Wix Headless', 'Claude (code)', 'JavaScript', 'Device testing: iPhone · iPad · desktop'],
    skills: ['Product strategy', 'Business model', 'UX testing', 'AI-assisted development'],
    learned: 'One request at a time, tested on a real device: that short loop was our best method. Every product decision — the name, the loyalty programme, the wardrobe-first approach, resale, the subscription rules — came from the team; AI made them real. I learned to use AI as a development partner without handing it the strategy.',
    note: 'Concept demo: no real payment, prices and plan limits still to be validated, Couture events are examples. Listings on Vinted and Vestiaire Collective are published by the user, with their own account. Vinted and Vestiaire Collective are not partners of the project.',
  },

  /* ------------------------------------------------------------------ CHILD'N'FUN */
  {
    slug: 'child-n-fun', floor: '05', title: "Child'N'Fun", font: "'Fredoka'",
    theme: { bg: '#fbfaf6', bg2: '#eef6f5', panel: '#ffffff', text: '#17322f', muted: '#5d7370', line: '#17322f1f', accent: '#2a9d8f', accent2: '#e76f51', on: '#ffffff' },
    eyebrow: 'Student association · ICN Business School · 2023–2024',
    tagline: 'Making disability visible, and inclusion concrete.',
    status: 'Board term 2023–2024 · Team of 8',
    hero: ['childnfun-salle', 'render'],
    context: "Child'N'Fun is the ICN Business School association that supports children with disabilities and puts disability in the spotlight: adapted activities, direct contact, and awareness-raising at school, on social media and in conferences. During my term, the goal was to create real moments with the children and to make the association better known.",
    role: 'Board member: organising events, building partnerships with medico-social structures, communication (social media, e-mails, posters) and taking part in the end-of-term review.',
    highlights: [
      ['Workshops at the IME Raymond Carel', 'With the Mekong association: a morning of painting, gardening and board games in Vandœuvre. Positive feedback from the director and the educators, and the partnership was approved to continue.'],
      ['An awareness video conference', '1 h 30 with testimonies from Nicolas Zimmer and Nathalie Reis (director of the CAPS). Few participants, but a format now in place for the future, in person or hybrid.'],
      ['An escape game with the arts society', 'Prepared and promoted with the BDA (video, poster), then cancelled for organisational reasons. It still made the association better known.'],
      ['Charity sales', "At ICN’s Village des Solidarités and during the school’s open days."],
    ],
    interactive: 'cnf',
    gallery: [
      ['childnfun-logo', 'poster', "The association’s identity: the Child’N’Fun panda."],
      ['childnfun-equipe-ime', 'photo', 'The team on its first visit to the IME, with the Mekong association.'],
      ['childnfun-affiche-conference', 'poster', 'Poster for the awareness conference.'],
      ['childnfun-affiche-escape-game', 'poster', 'Promotion for the escape game with the BDA (event later cancelled).'],
      ['childnfun-vente-solidaire', 'photo', 'A charity sale stand at ICN.'],
    ],
    tools: ['Canva', 'Social media', 'E-mail campaigns', 'Event planning'],
    skills: ['Inclusion', 'Project management', 'Partnerships', 'Communication'],
    learned: 'Team project management, partnerships with medico-social structures, awareness communication — and knowing how to draw an honest assessment. The term met many obstacles; the association has to reinvent itself to last: regular visits to the IME, new partnerships, an in-person conference, more visibility.',
    team: ['Alexandre Graas', 'Noah Dal Borgo', 'Fatima Ez Zahraa Rakib', 'Rania Elksiouar', 'Cyril Taofifinua', 'Lyvan Tay', 'Jordy Mambert', 'Mathis Varinich'],
    note: 'To protect their privacy, no photo of the children is shown on this page.',
  },

  /* ------------------------------------------------------------------ KSI × MERIDIAN */
  {
    slug: 'ksi-meridian', floor: '04', title: 'KSI × Meridian', font: "'Playfair Display'",
    theme: { bg: '#070b18', bg2: '#0c1326', panel: '#111a33', text: '#f1ede4', muted: '#a8acb9', line: '#ffffff1c', accent: '#d4af6a', accent2: '#2f7d5b', on: '#0a0e1d' },
    eyebrow: 'Business school competition · Fictional brands · 2026',
    tagline: 'Luxury at altitude, grounded in reality.',
    status: 'Two working demo websites · 9 languages',
    hero: ['ksi-meridian-salle', 'render'],
    context: 'For a business school competition, I created KSI Airlines, a fictional airline positioned at the very top of the market, and Meridian Hospitality Group, its hotel group on the ground. My guiding principle was credibility: no “private jet” fantasy, but real airliner cabins, comparable to those of the major competitors. The goal was to build complete brands, from the fleet to the loyalty programme, and make them tangible through fully working demonstration websites.',
    role: 'Creative direction, brand strategy and architecture, and AI-assisted product leadership: I defined the positioning, the offer architecture, the visual identities and every product decision. The code was written with Claude and the images were generated by AI, under my direction.',
    highlights: [
      ['A consistent, documented fleet', 'A350-900, A350-900 ULR and 787 in three classes, A321 in two. Each aircraft has its own images and a seat map faithful to its interior.'],
      ['A network designed like a real airline’s', 'One hub per continent, realistic destinations for each aircraft type, and an interactive world map. KSI is a fictional SkyTeam member, with partner lounges.'],
      ['A complete experience', 'Booking with price estimates (Saver and Flex fares), lounge pages, “KSI Sky” in-flight entertainment with 2D and 3D flight maps, and Kai, an in-house assistant.'],
      ['Meridian: five houses, one art of hospitality', '5 brands and 45 hotels, each with its own colour and promise, and a loyalty account shared with the airline.'],
      ['A global brand', 'Both sites in 9 languages, including Arabic (right-to-left) and Chinese; imagined partnerships with FC Barcelona and Charles Leclerc as brand ambassador.'],
    ],
    interactive: 'ksi',
    gallery: [
      ['ksi-site', 'real', 'KSI Airlines home page: “Beyond First Class”.'],
      ['meridian-site', 'real', 'Meridian Hospitality Group home page.'],
      ['ksi-visuel-avion', 'ai', 'KSI aircraft visual.'],
      ['ksi-visuel-cabine', 'ai', 'Business class cabin, modelled on real airliner interiors.'],
      ['meridian-visuel', 'ai', 'A Meridian Palace lobby.'],
      ['ksi-visuel-residence', 'ai', 'Premium cabin visual.'],
      ['ksi-partenariat-barca', 'ai', 'Imagined FC Barcelona partnership jersey.'],
    ],
    links: [['Visit KSI Airlines', 'https://headless-bpzjnqknsqt-alexandregraas47-1410.wix-site-host.com'], ['Visit Meridian', 'https://headless-zxsgqqtegvi-alexandregraas47-1410.wix-site-host.com']],
    tools: ['Wix Headless (hosting)', 'Claude (code)', 'AI image generation'],
    skills: ['Brand strategy', 'Brand architecture', 'Loyalty design', 'AI product leadership'],
    learned: 'Building a credible brand takes as much rigour as imagination: every promise — a cabin, a route, a loyalty tier — had to hold up against the reality of the industry. Managing a brand portfolio forces you to think in systems: each brand must stand apart, yet all must speak the same language.',
    note: 'Entirely fictional brands: KSI Airlines and Meridian Hospitality Group do not exist, and no real booking or payment is possible. The partnerships and ambassadors are imagined for the concept, with no connection to the people and organisations mentioned.',
  },

  /* ------------------------------------------------------------------ W223 */
  {
    slug: 'w223', floor: '01', title: 'S-Class W223 Brabus', font: "'Space Grotesk'",
    theme: { bg: '#050506', bg2: '#0c0c0f', panel: '#141418', text: '#f2f0ec', muted: '#9a978f', line: '#ffffff1a', accent: '#ffb347', accent2: '#ff6a3d', on: '#120a00' },
    eyebrow: 'Personal project · Automotive simulation · Unreal Engine 5',
    tagline: 'A luxury limousine, simulated down to its headlights.',
    status: 'Work in progress · Tested in-game after every change',
    hero: ['w223-salle', 'render'],
    context: 'A driving simulator built in Unreal Engine 5 around a Mercedes S-Class W223 Brabus, on a German autobahn, by day and by night. The aim: reproduce what makes a flagship luxury car feel special — light, ambience, driver assistance — and verify every feature in-game rather than on paper.',
    role: 'Requirements, art direction, leading AI-assisted development (Python scripts in the editor, generated Blueprints) and in-game testing, with a “verified / not verified” status kept up to date.',
    highlights: [
      ['Matrix headlights', 'High beams that carve out several vehicles at once — verified at night on a car around 60 m ahead.'],
      ['Day / night and ambient lighting', 'A day/night switch and multi-colour interior ambient lighting.'],
      ['A car that moves like the real one', 'Animated doors, bonnet, boot, seats, windows and roof; rear and driver views.'],
      ['Driver assistance, in progress', 'Distronic distance control, blind-spot monitoring and emergency braking — still being improved (emergency braking remains imprecise).'],
    ],
    interactive: 'w223',
    gallery: [
      ['w223-autobahn', 'game', 'On the autobahn, rear view.'],
      ['w223-phares', 'game', 'Night driving with the headlights.'],
      ['w223-interieur', 'game', 'Driver view by day.'],
      ['w223-ambiance', 'game', 'Interior ambient lighting at night.'],
      ['w223-distronic', 'game', 'Distronic distance control.'],
      ['w223-anglemort', 'game', 'Blind-spot monitoring.'],
      ['w223-portes', 'game', 'Animated doors.'],
    ],
    tools: ['Unreal Engine 5', 'Blueprints', 'Python (editor scripting)', 'AI-assisted development'],
    skills: ['Automotive experience', 'Interaction design', 'Testing & QA', 'Project leadership with AI'],
    learned: 'A feature only exists once it has been seen working in-game. Keeping an honest “verified / not verified” list turned a passion project into a real product discipline — and taught me to direct AI-assisted development with precise, testable requests.',
    note: 'Personal project with no affiliation with Mercedes-Benz or Brabus. The 3D car model comes from a third party and was not created by me.',
  },
];

/* ------------------------------------------------------------------ blocs interactifs */
const INTER = {
  fashion: {
    html: `
<section class="alt" id="try"><div class="wrap">
  <p class="eyebrow">Try the concept</p><h2>From your closet to an outfit.</h2>
  <p class="lead">Pick the pieces you own: Fashion Lab starts from them. <span class="badge b-anim">Portfolio animation</span></p>
  <div class="fl">
    <div class="closet" role="group" aria-label="Your wardrobe">
      ${[['Black leather tote', '👜'], ['White shirt', '👔'], ['Straight jeans', '👖'], ['Camel coat', '🧥'], ['White sneakers', '👟'], ['Burgundy evening gown', '👗']].map(([n, e], i) => `<button class="piece" aria-pressed="${i < 3}" data-n="${n}"><span>${e}</span>${n}</button>`).join('')}
    </div>
    <div class="phone"><div class="scr">
      <p class="ph-h">Idea of the day</p><p class="ph-o" id="outfit"></p>
      <div class="nudge" id="nudge"><b>Not worn in a while</b><span>Burgundy evening gown · resell it?</span>
        <div><button class="yes">Yes, sell it</button><button class="no">No, I keep it</button></div></div>
      <p class="ph-s" id="snooze" hidden>Reminder snoozed for 30 days.</p>
    </div></div>
  </div>
  <div class="plans">
    <div class="plan"><h3>Free</h3><p>Wardrobe, idea of the day, AI stylist, resale buttons.</p></div>
    <div class="plan hi"><h3>Atelier <small>proposed at €9.99 / month</small></h3><p>The premium plan, with its limits defined in our “Free vs Atelier” spreadsheet (still to be validated).</p></div>
  </div>
  <h3 class="mt">The Club · four tiers of Lab Points</h3>
  <div class="tiers" role="tablist">${['Cotton', 'Silk', 'Velvet', 'Couture'].map((t, i) => `<button role="tab" aria-selected="${i === 0}" style="--t:${['#e9e3d8', '#d9c7b8', '#7b2236', '#111'][i]}">${t}</button>`).join('')}</div>
</div></section>`,
    css: `.fl{display:grid;grid-template-columns:1.2fr .8fr;gap:28px;margin-top:30px;align-items:center}
.closet{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.piece{border:1px solid var(--line);background:var(--panel);border-radius:18px;padding:16px 10px;font:500 14px Inter;color:var(--text);cursor:pointer;display:flex;flex-direction:column;gap:8px;align-items:center;transition:.25s}
.piece span{font-size:30px}.piece[aria-pressed=true]{border-color:var(--accent);box-shadow:0 0 0 2px var(--accent) inset;transform:translateY(-3px)}
.phone{justify-self:center;width:260px;aspect-ratio:9/18;border-radius:38px;background:#111;padding:12px;box-shadow:0 30px 60px #0003}
.scr{background:#fff;border-radius:28px;height:100%;padding:22px 16px;display:flex;flex-direction:column;gap:12px;overflow:hidden}
.ph-h{font:600 11px Inter;letter-spacing:.2em;text-transform:uppercase;color:var(--accent);margin:0}
.ph-o{font:500 20px/1.3 var(--disp);margin:0;min-height:5em;color:#1d1714}
.nudge{border:1px solid #c8102e55;border-radius:14px;padding:12px;font-size:13px;display:flex;flex-direction:column;gap:6px;color:#1d1714;transition:.4s}
.nudge div{display:flex;gap:6px}.nudge button{flex:1;border:0;border-radius:99px;padding:7px;font:600 11px Inter;cursor:pointer}
.nudge .yes{background:var(--accent);color:#fff}.nudge .no{background:#eee}
.nudge.gone{opacity:0;transform:translateY(10px);pointer-events:none}.ph-s{font-size:13px;color:#6d625a;margin:0}
.plans{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:40px}
.plan{border:1px solid var(--line);border-radius:var(--r);padding:22px;background:var(--panel)}.plan.hi{border-color:var(--accent)}
.plan small{font:500 13px Inter;color:var(--muted);margin-left:6px}
.tiers{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}
.tiers button{border:0;border-radius:14px;padding:26px 22px 12px;min-width:120px;text-align:left;font:600 15px Inter;cursor:pointer;background:var(--t);color:#fff;opacity:.55;transition:.25s}
.tiers button:nth-child(-n+2){color:#1d1714}.tiers button[aria-selected=true]{opacity:1;transform:translateY(-4px);box-shadow:0 14px 30px #0002}
@media(max-width:760px){.fl,.plans{grid-template-columns:1fr}}`,
    js: `(()=>{const ps=[...document.querySelectorAll('.piece')],o=document.getElementById('outfit');
const up=()=>{const s=ps.filter(p=>p.getAttribute('aria-pressed')==='true').map(p=>p.dataset.n);o.textContent=s.length?s.join(' + '):'Pick at least one piece from your wardrobe.'};
ps.forEach(p=>p.onclick=()=>{p.setAttribute('aria-pressed',p.getAttribute('aria-pressed')!=='true');up()});up();
const n=document.getElementById('nudge'),z=document.getElementById('snooze');
n.querySelector('.no').onclick=()=>{n.classList.add('gone');z.hidden=false};
n.querySelector('.yes').onclick=()=>{n.innerHTML='<b>Listing ready</b><span>Condition, suggested price and text generated → published by you on Vinted or Vestiaire Collective.</span>'};
const ts=[...document.querySelectorAll('.tiers button')];ts.forEach(t=>t.onclick=()=>ts.forEach(x=>x.setAttribute('aria-selected',x===t)));})();`,
  },

  cnf: {
    html: `
<section class="alt" id="values"><div class="wrap">
  <p class="eyebrow">What we stand for</p><h2>Four values, one panda.</h2>
  <div class="vals">${[['Inclusion', 'Children with disabilities belong in every activity, not beside it.'], ['Empathy', 'Listening first: to the children, their families and their educators.'], ['Equal opportunity', 'Giving access to experiences others take for granted.'], ['Autonomy', 'Activities that let each child do, choose and try by themselves.']].map(([t, d], i) => `<button class="val" aria-expanded="false" style="--d:${i * 90}ms"><b>${t}</b><span>${d}</span></button>`).join('')}</div>
</div></section>
<section id="term"><div class="wrap">
  <p class="eyebrow">The term, step by step</p><h2>What happened — honestly.</h2>
  <ol class="tl">
    <li class="ok"><i>Kick-off</i><b>Kick-off meeting</b><span>Tasks shared out, deadlines set.</span></li>
    <li class="ok"><i>Done</i><b>Workshops at the IME</b><span>Painting, gardening, board games — partnership approved to continue.</span></li>
    <li class="mid"><i>Done · low turnout</i><b>Awareness video conference</b><span>1 h 30, two testimonies. A format to repeat in person.</span></li>
    <li class="ko"><i>Cancelled</i><b>Escape game with the BDA</b><span>Promoted with a video and a poster, then cancelled for organisational reasons.</span></li>
    <li class="ok"><i>Done</i><b>Charity sales</b><span>Village des Solidarités and open days.</span></li>
    <li class="nx"><i>Next</i><b>Retrospective</b><span>Regular IME visits, new partners, an in-person conference, more visibility.</span></li>
  </ol>
</div></section>`,
    css: `.vals{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:30px}
.val{border:0;border-radius:24px;padding:26px 20px;min-height:190px;text-align:left;background:var(--panel);color:var(--text);cursor:pointer;display:flex;flex-direction:column;gap:12px;box-shadow:0 10px 30px #17322f12;transition:.3s;font:inherit}
.val b{font:600 1.4rem var(--disp);color:var(--accent)}.val span{color:var(--muted);font-size:15px}
.val:hover{transform:translateY(-4px)}.val[aria-expanded=true]{background:var(--accent)}.val[aria-expanded=true] b,.val[aria-expanded=true] span{color:#fff}
.tl{list-style:none;padding:0;margin:40px 0 0;position:relative}
.tl:before{content:"";position:absolute;left:11px;top:6px;bottom:6px;width:2px;background:var(--line)}
.tl li{position:relative;padding:0 0 30px 46px;display:flex;flex-direction:column;gap:4px}
.tl li:before{content:"";position:absolute;left:3px;top:4px;width:18px;height:18px;border-radius:50%;background:var(--c);box-shadow:0 0 0 5px var(--bg)}
.tl i{font:600 11px Inter;letter-spacing:.16em;text-transform:uppercase;color:var(--c);font-style:normal}.tl b{font:600 1.2rem var(--disp)}.tl span{color:var(--muted)}
.tl .ok{--c:var(--accent)}.tl .mid{--c:#e9a23b}.tl .ko{--c:var(--accent2)}.tl .nx{--c:#8aa}
@media(max-width:860px){.vals{grid-template-columns:1fr 1fr}}`,
    js: `document.querySelectorAll('.val').forEach(v=>v.onclick=()=>v.setAttribute('aria-expanded',v.getAttribute('aria-expanded')!=='true'));`,
  },

  ksi: {
    html: `
<section class="alt" id="fleet"><div class="wrap">
  <p class="eyebrow">KSI Airlines · the fleet</p><h2>Real cabins, real aircraft.</h2>
  <div class="tabs" role="tablist" data-g="fleet">${['A350-900', 'A350-900 ULR', '787', 'A321'].map((t, i) => `<button role="tab" aria-selected="${i === 0}" data-i="${i}">${t}</button>`).join('')}</div>
  <div class="fleet"><svg viewBox="0 0 600 140" aria-hidden="true"><path class="fus" d="M30 70 Q40 48 90 46 L520 46 Q575 50 590 70 Q575 90 520 94 L90 94 Q40 92 30 70Z"/><g id="seats"></g></svg>
    <p class="cls" id="cls"></p></div>
  <p class="eyebrow mt">KSI Horizon · loyalty</p>
  <div class="hz"><div class="card" id="card"><span>KSI HORIZON</span><b id="tier">Silver</b><small>Fictional membership card</small></div>
    <div class="tabs" role="tablist" data-g="tier">${['Silver', 'Gold', 'Midnight', 'Onyx'].map((t, i) => `<button role="tab" aria-selected="${i === 0}" data-i="${i}">${t}</button>`).join('')}</div></div>
</div></section>
<section id="meridian"><div class="wrap">
  <p class="eyebrow" style="color:#5fb58c">Meridian Hospitality Group</p><h2>Five houses, one art of hospitality.</h2>
  <div class="houses">${[['Meridian Palace', '#2f7d5b', '25 urban palaces in every KSI hub', 'Paris · New York · Tokyo · Dubai · London · Sydney…'], ['Meridian Summit', '#7f9bb3', '6 mountain retreats', 'Courchevel · St. Moritz · Aspen · Zermatt · Verbier · Whistler'], ['Meridian Atoll', '#3fa7b5', '6 island resorts', 'Baa Atoll · Mahé · Mauritius · Saint-Barthélemy · Bora Bora · Zanzibar'], ['Solenne', '#7a1f33', '5 premium collection hotels', 'Cap-Ferrat · Amalfi · Mykonos · Marbella · Geneva'], ['Aurelia', '#c0673f', '3 lifestyle boutique hotels', 'Barcelona · Berlin · Lisbon']].map(([n, c, a, b]) => `<details style="--h:${c}"><summary><i></i>${n}<small>${a}</small></summary><p>${b}</p></details>`).join('')}</div>
  <div class="conv"><p><b>Meridian Circle ⇄ KSI Horizon</b> · one shared account. 1 mile = 1 point · 2 points = 1 mile.</p>
    <label>Miles <input type="range" id="mi" min="0" max="100000" step="1000" value="20000"></label>
    <p class="out"><span id="miv"></span> miles → <b id="pt"></b> Meridian points → back to <b id="mb"></b> miles</p></div>
</div></section>`,
    css: `.tabs{display:flex;gap:8px;flex-wrap:wrap;margin:24px 0}
.tabs button{border:1px solid var(--line);background:transparent;color:var(--text);border-radius:99px;padding:9px 16px;font:500 14px Inter;cursor:pointer}
.tabs button[aria-selected=true]{background:var(--accent);color:var(--on);border-color:var(--accent)}
.fleet svg{width:100%;max-width:820px}.fus{fill:#ffffff0d;stroke:#ffffff40}
.fleet rect{transition:fill .4s}.cls{color:var(--muted);margin-top:10px}.cls b{color:var(--text)}
.hz{display:grid;grid-template-columns:320px 1fr;gap:28px;align-items:center}
.card{aspect-ratio:1.6;border-radius:18px;padding:20px;display:flex;flex-direction:column;justify-content:space-between;background:var(--cg,linear-gradient(135deg,#d9dde3,#8d939c));color:#111;box-shadow:0 20px 50px #0007;transition:background .5s,color .5s}
.card span{font:600 11px Inter;letter-spacing:.3em}.card b{font:600 2rem var(--disp)}.card small{opacity:.7;font-size:11px}
.houses{display:grid;gap:10px;margin-top:28px}
.houses details{border:1px solid var(--line);border-radius:16px;padding:16px 20px;background:var(--panel)}
.houses summary{cursor:pointer;font:600 1.15rem var(--disp);display:flex;align-items:center;gap:14px;flex-wrap:wrap;list-style:none}
.houses summary i{width:14px;height:14px;border-radius:50%;background:var(--h)}.houses summary small{font:400 14px Inter;color:var(--muted)}
.houses details[open]{border-color:var(--h)}.houses p{margin:12px 0 0 28px}
.conv{margin-top:36px;border:1px solid var(--line);border-radius:var(--r);padding:24px;background:linear-gradient(120deg,#d4af6a14,#2f7d5b1a)}
.conv input{width:100%;accent-color:var(--accent)}.out{font-size:1.1rem}
@media(max-width:760px){.hz{grid-template-columns:1fr}}`,
    js: `(()=>{const F=[{c:[['Business',8,'#d4af6a'],['Premium Economy',10,'#8aa0c8'],['Economy',26,'#46597e']],t:'Three classes: Business, Premium Economy, Economy.'},{c:[['Business',10,'#d4af6a'],['Premium Economy',12,'#8aa0c8'],['Economy',14,'#46597e']],t:'Ultra-long-range version, three classes.'},{c:[['Business',8,'#d4af6a'],['Premium Economy',8,'#8aa0c8'],['Economy',24,'#46597e']],t:'Three classes on the 787.'},{c:[['Business',8,'#d4af6a'],['Economy',30,'#46597e']],t:'Two classes on the A321.'}];
const g=document.getElementById('seats'),cl=document.getElementById('cls');
function fleet(i){const f=F[i],n=f.c.reduce((a,c)=>a+c[1],0);let x=100,h='';const w=410/n;f.c.forEach(([_,k,col])=>{for(let j=0;j<k;j++){h+='<rect x="'+(x+1)+'" y="56" width="'+(w-2)+'" height="12" rx="2" fill="'+col+'"/><rect x="'+(x+1)+'" y="72" width="'+(w-2)+'" height="12" rx="2" fill="'+col+'"/>';x+=w}});g.innerHTML=h;
cl.innerHTML=f.c.map(c=>'<span style="color:'+c[2]+'">■</span> '+c[0]).join('   ')+'<br><b>'+f.t+'</b> Seat map illustrative (portfolio animation).'}
const T=[['Silver','linear-gradient(135deg,#e6e9ee,#8d939c)','#111'],['Gold','linear-gradient(135deg,#f3dc9b,#b88a3a)','#1a1205'],['Midnight','linear-gradient(135deg,#1b2a55,#070b18)','#e8dcc0'],['Onyx','linear-gradient(135deg,#2a2a2a,#000)','#d4af6a']];
const card=document.getElementById('card'),tier=document.getElementById('tier');
document.querySelectorAll('.tabs').forEach(tb=>{const bs=[...tb.children];bs.forEach(b=>b.onclick=()=>{bs.forEach(x=>x.setAttribute('aria-selected',x===b));const i=+b.dataset.i;
if(tb.dataset.g==='fleet')fleet(i);else{card.style.setProperty('--cg',T[i][1]);card.style.color=T[i][2];tier.textContent=T[i][0]}})});fleet(0);
const mi=document.getElementById('mi'),f=n=>n.toLocaleString('en-US');const cv=()=>{const m=+mi.value;miv.textContent=f(m);pt.textContent=f(m);mb.textContent=f(Math.floor(m/2))};mi.oninput=cv;cv();})();`,
  },

  w223: {
    html: `
<section class="alt" id="lights"><div class="wrap">
  <p class="eyebrow">How Matrix headlights work</p><h2>Light everything — except the other drivers.</h2>
  <p class="lead">Drag the oncoming car: the high beam switches off only the segments that would dazzle it. <span class="badge b-anim">Portfolio animation</span></p>
  <div class="mx"><svg viewBox="0 0 800 300" id="mx" role="img" aria-label="Illustration of Matrix headlight segments">
    <defs><linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fff6d8" stop-opacity=".85"/><stop offset="1" stop-color="#fff6d8" stop-opacity=".15"/></linearGradient></defs>
    <rect width="800" height="300" fill="#050507"/><path d="M0 300 L330 120 L470 120 L800 300Z" fill="#111116"/><path d="M398 120 L392 300 M402 120 L408 300" stroke="#ffffff22" stroke-dasharray="14 18"/>
    <g id="segs"></g><g id="car" style="cursor:grab"><rect x="-26" y="-12" width="52" height="22" rx="6" fill="#26262c"/><circle cx="-15" cy="-2" r="4" fill="#fff"/><circle cx="15" cy="-2" r="4" fill="#fff"/></g>
  </svg></div>
</div></section>
<section id="status"><div class="wrap">
  <p class="eyebrow">Status board</p><h2>Verified in-game, or not claimed.</h2>
  <div class="sb">
    <div><h3><i class="v"></i>Verified in-game</h3><ul><li>Matrix headlights (night, ~60 m)</li><li>Day / night switch</li><li>Multi-colour ambient lighting</li><li>Doors, bonnet, boot, seats, windows, roof</li><li>Rear and driver views</li></ul></div>
    <div><h3><i class="p"></i>In progress</h3><ul><li>Distronic distance control</li><li>Blind-spot monitoring</li><li>Emergency braking (still imprecise)</li></ul></div>
    <div><h3><i class="n"></i>Planned</h3><ul><li>Physical movement of the headlight modules</li><li>German-style rest areas and exits</li><li>Lane keeping</li><li>More credible sound and acceleration</li><li>Packaged Windows build</li></ul></div>
  </div>
</div></section>`,
    css: `.mx svg{width:100%;border-radius:var(--r);border:1px solid var(--line);margin-top:24px;touch-action:none}
.sb{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:30px}
.sb>div{border:1px solid var(--line);border-radius:var(--r);padding:22px;background:var(--panel)}
.sb h3{display:flex;gap:10px;align-items:center;margin-bottom:10px}.sb i{width:10px;height:10px;border-radius:50%}
.sb .v{background:#5fd4a0}.sb .p{background:var(--accent)}.sb .n{background:#777}.sb ul{margin:0;padding-left:18px;color:var(--muted)}.sb li{margin:6px 0}
@media(max-width:860px){.sb{grid-template-columns:1fr}}`,
    js: `(()=>{const svg=document.getElementById('mx'),segs=document.getElementById('segs'),car=document.getElementById('car');const N=16,HY=120,L=110,R=690;let cx=520,cy=190;
function draw(){const hx=400+(cx-400)*(300-HY)/(300-cy),a=(hx-L)/(R-L),w=.06+.05*(300-cy)/180;let h='';
for(let i=0;i<N;i++){const a0=i/N,a1=(i+1)/N,off=a1>a-w&&a0<a+w;h+='<path d="M392 300 L408 300 L'+(L+a1*(R-L))+' '+HY+' L'+(L+a0*(R-L))+' '+HY+'Z" fill="url(#beam)" opacity="'+(off?0:0.5)+'" style="transition:opacity .2s"/>'}
segs.innerHTML=h;car.setAttribute('transform','translate('+cx+' '+cy+') scale('+(.45+(cy-HY)/180*.9)+')')}
const pt=e=>{const r=svg.getBoundingClientRect();return[(e.clientX-r.left)/r.width*800,(e.clientY-r.top)/r.height*300]};let drag=false;
const clampX=(x,y)=>{const hw=70+(y-HY)/180*330;return Math.max(400-hw*.95,Math.min(400+hw*.95,x))};
car.addEventListener('pointerdown',e=>{drag=true;car.setPointerCapture(e.pointerId)});car.addEventListener('pointerup',()=>drag=false);
car.addEventListener('pointermove',e=>{if(!drag)return;const[x,y]=pt(e);cy=Math.max(135,Math.min(250,y));cx=clampX(x,cy);draw()});
let t=0;const auto=()=>{if(!drag&&!document.body.classList.contains('still')){t+=.006;cy=190+Math.sin(t*.7)*45;cx=clampX(400+Math.sin(t)*400,cy);draw()}requestAnimationFrame(auto)};draw();auto();})();`,
  },
};

/* ------------------------------------------------------------------ gabarit */
/* Mise en page inspirée des pages produit d'apple.com (ex. iPhone Pro) :
   barre locale collante, mot géant en dégradé + visuel produit qui grandit au défilement,
   grands titres courts, chiffres clés animés, carrousels horizontaux, titre en dégradé, « Keep exploring ». */
const EXTRA = {
  'fashion-lab': { word: "Fashion Lab", hero: ['fashion-lab-site', 'real', 'laptop'], head: 'Wardrobe first.', stats: [['3', 'languages', 'EN · DE · FR'], ['4', 'screen layouts', 'iPhone, iPad ×2, desktop'], ['4', 'Club tiers', 'Cotton to Couture'], ['28', 'survey respondents', 'October 2026']], learnHead: 'One request at a time.', grad: ['#c8102e', '#ff7a59'] },
  'child-n-fun': { word: "Child'N'Fun", hero: ['childnfun-logo', 'poster', 'card'], head: 'Inclusion, made concrete.', stats: [['8', 'team members', 'one board'], ['4', 'values', 'one panda'], ['4', 'actions', 'in one term'], ['1 h 30', 'awareness conference', 'two testimonies']], learnHead: 'An honest assessment.', grad: ['#2a9d8f', '#e76f51'] },
  'ksi-meridian': { word: "KSI", hero: ['ksi-site', 'real', 'laptop'], head: 'Credible, by design.', stats: [['4', 'aircraft types', 'A350, A350 ULR, 787, A321'], ['5', 'hotel brands', 'one group'], ['45', 'hotels', 'on every continent'], ['9', 'languages', 'incl. Arabic and Chinese']], learnHead: 'Rigour as much as imagination.', grad: ['#f3dc9b', '#d4af6a'] },
  'w223': { word: "W223", hero: ['w223-interieur', 'game', 'wide'], head: 'Seen working, or not claimed.', stats: [['~60 m', 'Matrix beam', 'verified at night'], ['6', 'animated parts', 'doors to roof'], ['3', 'driver assists', 'in progress'], ['2', 'views', 'rear and driver']], learnHead: 'Verified in-game.', grad: ['#ffb347', '#ff3d6e'] },
};
const ORDER = [['ksi-meridian', 'KSI × Meridian', 'ksi-meridian/img/ksi-site.webp'], ['fashion-lab', 'Fashion Lab', 'fashion-lab/img/fashion-lab-site.webp'], ['globalcareer', 'GlobalCareer', 'globalcareer/img/ui_home.webp'], ['orion', 'ORION', 'orion/img/04_concept_direction_artistique.webp'], ['child-n-fun', "Child'N'Fun", 'child-n-fun/img/childnfun-logo.webp'], ['w223', 'S-Class W223', 'w223/img/w223-autobahn.webp']];

function page(c) {
  const t = c.theme, x = INTER[c.interactive], e = EXTRA[c.slug];
  const img = (n) => `img/${n}.webp`;
  const fontQ = { "'Playfair Display'": 'Playfair+Display:wght@500;600', "'Fredoka'": 'Fredoka:wght@500;600', "'Space Grotesk'": 'Space+Grotesk:wght@500;600' }[c.font];
  const light = parseInt(t.bg.slice(1, 3), 16) > 128;
  const heroVis = e.hero[2] === 'laptop'
    ? `<div class="laptop"><div class="scr"><img src="${img(e.hero[0])}" alt="${esc(c.title)}"></div><div class="base"></div></div>`
    : e.hero[2] === 'card' ? `<div class="card-vis"><img src="${img(e.hero[0])}" alt="${esc(c.title)}"></div>`
    : `<div class="wide"><img src="${img(e.hero[0])}" alt="${esc(c.title)}"></div>`;
  const others = ORDER.filter(([s]) => s !== c.slug);
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(c.title)} · Alexandre Graas — case study</title>
<meta name="description" content="${esc(c.title)} — ${esc(c.tagline)} A case study from Alexandre Graas's portfolio.">
<meta name="color-scheme" content="${light ? 'light' : 'dark'}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=${fontQ}&display=swap">
<style>
:root{--bg:${t.bg};--bg2:${t.bg2};--panel:${t.panel};--text:${t.text};--muted:${t.muted};--line:${t.line};--accent:${t.accent};--accent2:${t.accent2};--on:${t.on};--g1:${e.grad[0]};--g2:${e.grad[1]};--disp:${c.font},-apple-system,Inter,sans-serif;--r:28px;--max:1060px;--blue:#0071e3}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);font:400 17px/1.5 -apple-system,BlinkMacSystemFont,"SF Pro Text",Inter,sans-serif;-webkit-font-smoothing:antialiased;letter-spacing:-.01em;overflow-x:hidden}
img{max-width:100%;display:block}a{color:inherit}
.wrap{max-width:var(--max);margin:0 auto;padding:0 22px}
h1,h2,h3{margin:0;font-family:-apple-system,BlinkMacSystemFont,"SF Pro Display",Inter,sans-serif;font-weight:600;letter-spacing:-.03em}
.eyebrow{font-size:clamp(17px,1.6vw,21px);font-weight:600;color:var(--muted);margin:0 0 8px;letter-spacing:-.01em}
.headline{font-size:clamp(2.6rem,7vw,5rem);line-height:1.05}
.center{text-align:center}
.body{font-size:clamp(1.05rem,1.6vw,1.3rem);line-height:1.45;color:var(--muted);max-width:700px;margin:26px auto 0;font-weight:500}
.body b{color:var(--text);font-weight:600}
section{padding:clamp(90px,14vh,160px) 0;position:relative}
.alt{background:var(--bg2)}
.grad{background:linear-gradient(90deg,var(--g1),var(--g2));-webkit-background-clip:text;background-clip:text;color:transparent}

/* barre locale collante, façon « iPhone 18 Pro · Buy » */
.local{position:fixed;top:12px;left:50%;transform:translateX(-50%);z-index:40;width:min(980px,calc(100% - 24px));height:52px;border-radius:18px;display:flex;align-items:center;justify-content:space-between;padding:0 10px 0 22px;background:color-mix(in srgb,var(--bg) 72%,transparent);backdrop-filter:saturate(1.8) blur(20px);-webkit-backdrop-filter:saturate(1.8) blur(20px);border:1px solid var(--line)}
.local b{font-weight:600;font-size:17px}
.local nav{display:flex;gap:8px;align-items:center;font-size:12px}
.local .lk{color:var(--muted);text-decoration:none;padding:6px 10px}
.local .lk:hover{color:var(--text)}
.pill{display:inline-block;border-radius:99px;padding:7px 14px;font-size:12px;font-weight:500;text-decoration:none;background:var(--blue);color:#fff;border:0;cursor:pointer}
.pill.big{font-size:17px;padding:12px 22px}
.pill.ghost{background:transparent;color:var(--blue);border:1px solid var(--blue)}
@media(max-width:700px){.local .lk{display:none}}

/* accueil : mot géant + visuel produit qui grandit au défilement */
.hero{min-height:100svh;padding:110px 0 0;overflow:hidden;display:flex;flex-direction:column}
.word{font-family:var(--disp);font-weight:600;white-space:nowrap;line-height:.9;text-align:center;letter-spacing:-.04em;margin:4vh 0 0;
  background:linear-gradient(180deg,${light ? '#1d1d1f 20%, #6e6e73' : '#fff 15%, #8a8a90 70%, #3a3a3e'});-webkit-background-clip:text;background-clip:text;color:transparent;
  opacity:0;transform:scale(1.08);animation:in 1.4s .2s cubic-bezier(.2,.7,.2,1) forwards}
@keyframes in{to{opacity:1;transform:none}}
.stage{position:relative;margin-top:-1.5vw;display:flex;justify-content:center;transform-origin:50% 10%;will-change:transform}
.laptop{width:min(900px,90vw)}
.laptop .scr{background:#0d0d0f;border-radius:20px 20px 0 0;padding:2% 2% 0;box-shadow:0 0 0 1px #333 inset,0 40px 90px rgba(0,0,0,.35)}
.laptop .scr img{border-radius:6px 6px 0 0;width:100%;aspect-ratio:16/10;object-fit:cover;object-position:top}
.laptop .base{height:18px;background:linear-gradient(#dcdce0,#a4a4aa);border-radius:0 0 16px 16px;margin:0 -6%}
.card-vis{width:min(560px,84vw);background:#fff;border-radius:32px;padding:20px;box-shadow:0 40px 90px rgba(0,0,0,.15)}
.wide{width:min(1000px,92vw);border-radius:28px;overflow:hidden;box-shadow:0 40px 90px rgba(0,0,0,.45)}
.wide img{width:100%;aspect-ratio:2/1;object-fit:cover}
.herofoot{display:flex;justify-content:space-between;align-items:flex-end;gap:20px;flex-wrap:wrap;padding:36px 0 48px}
.herofoot .k{font-size:17px;font-weight:600;color:var(--muted)}
.herofoot h1{font-size:clamp(2.2rem,4.6vw,3.6rem);line-height:1.05}
.price{display:flex;align-items:center;gap:14px;border-radius:99px;padding:8px 8px 8px 18px;background:var(--panel);border:1px solid var(--line);font-size:13px;color:var(--muted)}
.badge{display:inline-block;font:600 10.5px/1 Inter,sans-serif;letter-spacing:.06em;text-transform:uppercase;padding:6px 9px;border-radius:99px;background:rgba(0,0,0,.62);color:#fff;white-space:nowrap}
.b-anim{background:var(--accent);color:var(--on)}

/* chiffres clés */
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:0;margin-top:70px;border-top:1px solid var(--line)}
.stats div{padding:28px 18px 0;border-left:1px solid var(--line)}.stats div:first-child{border-left:0}
.stats .n{white-space:nowrap;font-family:-apple-system,"SF Pro Display",Inter,sans-serif;font-size:clamp(2.2rem,4.4vw,3.6rem);font-weight:600;letter-spacing:-.03em;line-height:1}
.stats .l{font-weight:600;margin-top:10px}.stats .s{color:var(--muted);font-size:14px}
@media(max-width:760px){.stats{grid-template-columns:1fr 1fr}.stats div:nth-child(3){border-left:0}}

/* carrousels horizontaux */
.rail{display:flex;gap:20px;overflow-x:auto;scroll-snap-type:x mandatory;padding:46px max(22px,calc((100vw - var(--max))/2 + 22px)) 10px;scrollbar-width:none}
.rail::-webkit-scrollbar{display:none}
.rail>*{scroll-snap-align:center;flex:0 0 auto}
.hcard{width:min(372px,80vw);min-height:440px;border-radius:var(--r);background:var(--panel);padding:34px 30px;display:flex;flex-direction:column;gap:14px;border:1px solid var(--line)}
.hcard i{font-style:normal;font-weight:600;font-size:14px;color:var(--accent)}
.hcard h3{font-size:1.75rem;line-height:1.1}
.hcard p{color:var(--muted);margin:0;font-size:17px}
.hcard p b{color:var(--text)}
.shot{width:min(680px,84vw);margin:0}
.shot .ph{border-radius:var(--r);overflow:hidden;background:#111;position:relative;aspect-ratio:16/10;cursor:zoom-in}
.shot img{width:100%;height:100%;object-fit:cover;transition:transform .8s}
.shot:hover img{transform:scale(1.03)}
.shot .badge{position:absolute;left:16px;top:16px}
.shot figcaption{color:var(--muted);font-size:15px;margin-top:14px;max-width:56ch}
.shot figcaption b{color:var(--text)}
.arrows{display:flex;justify-content:flex-end;gap:12px;max-width:var(--max);margin:16px auto 0;padding:0 22px}
.arrows button{width:36px;height:36px;border-radius:50%;border:0;background:var(--panel);color:var(--text);font-size:18px;cursor:pointer;outline:1px solid var(--line)}

/* rôle : carte arrondie */
.big-card{border-radius:var(--r);background:var(--panel);padding:clamp(30px,5vw,60px);display:grid;grid-template-columns:1.2fr 1fr;gap:40px;align-items:center;border:1px solid var(--line)}
.big-card h3{font-size:clamp(1.8rem,3vw,2.4rem);line-height:1.1}
.big-card p{color:var(--muted);font-size:1.1rem;margin:14px 0 0}
.big-card .team{font-size:15px}
@media(max-width:760px){.big-card{grid-template-columns:1fr}}

/* outils : colonnes d'icônes */
.cols{display:grid;grid-template-columns:repeat(4,1fr);gap:30px;margin-top:60px}
.cols div{text-align:center}.cols span{display:grid;place-items:center;width:52px;height:52px;margin:0 auto 14px;border-radius:14px;background:var(--panel);border:1px solid var(--line);font-size:22px}
.cols b{display:block}.cols small{color:var(--muted);font-size:14px}
@media(max-width:760px){.cols{grid-template-columns:1fr 1fr}}
.chips{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;padding:0;margin:40px 0 0;list-style:none}
.chips li{border-radius:99px;padding:8px 16px;background:var(--panel);border:1px solid var(--line);font-size:15px}

.note{max-width:760px;margin:60px auto 0;color:var(--muted);font-size:13px;text-align:center}
.links{display:flex;gap:14px;flex-wrap:wrap;justify-content:center;margin-top:30px}

/* keep exploring */
.more{background:var(--bg2)}
.more .rail{padding-top:30px}
.mcard{width:260px;text-decoration:none}
.mcard .ph{border-radius:20px;overflow:hidden;aspect-ratio:4/3;background:#fff}
.mcard img{width:100%;height:100%;object-fit:cover;transition:transform .6s}.mcard:hover img{transform:scale(1.04)}
.mcard b{display:block;margin-top:12px;font-size:17px}.mcard small{color:var(--blue);font-size:14px}
footer{padding:26px 22px 60px;color:var(--muted);font-size:12px;text-align:center;background:var(--bg2);border-top:1px solid var(--line)}

/* apparitions au défilement */
.rv{opacity:0;transform:translateY(40px);transition:opacity 1.1s,transform 1.1s cubic-bezier(.2,.7,.2,1)}.rv.in{opacity:1;transform:none}
.lb{position:fixed;inset:0;z-index:60;background:#000e;display:none;align-items:center;justify-content:center;padding:20px;cursor:zoom-out}
.lb.on{display:flex}.lb img{max-height:90vh;border-radius:14px}
body.still *{animation:none!important;transition:none!important}body.still .word{opacity:1;transform:none}
@media(prefers-reduced-motion:reduce){.rv{opacity:1;transform:none}.word{animation:none;opacity:1;transform:none}}
/* modules interactifs (repris) */
.lead{font-size:clamp(1.05rem,1.6vw,1.25rem);color:var(--muted);max-width:64ch}
.mt{margin-top:44px}
${x.css}
#try h2,#values h2,#term h2,#fleet h2,#meridian h2,#lights h2,#status h2{font-size:clamp(2.4rem,6vw,4.4rem);line-height:1.05;margin:6px 0 14px}
#try .eyebrow,#values .eyebrow,#term .eyebrow,#fleet .eyebrow,#meridian .eyebrow,#lights .eyebrow,#status .eyebrow{text-transform:none;letter-spacing:-.01em;font-size:clamp(17px,1.6vw,21px);color:var(--muted)}
</style>
</head>
<body>
<header class="local"><b>${esc(c.title)}</b><nav>
<a class="lk" href="#overview">Overview</a><a class="lk" href="#highlights">Highlights</a><a class="lk" href="#gallery">Gallery</a>
<button class="lk" id="motion" style="background:none;border:0;cursor:pointer;font:inherit" aria-pressed="false">Reduce motion</button>
<a class="pill" href="../index.html">← Portfolio</a></nav></header>

<section class="hero" id="top">
<h2 class="word" style="font-size:clamp(3rem,${Math.min(16, 150 / e.word.length).toFixed(1)}vw,13rem)">${esc(e.word)}</h2>
<div class="stage" id="stage"><div data-tilt>${heroVis}</div></div>
<div class="wrap herofoot rv"><div><div class="k">${esc(c.eyebrow)}</div><h1>${esc(c.tagline)}</h1></div>
<div class="price"><span>${esc(c.status)}</span><span class="badge">${BADGE[e.hero[1]]}</span></div></div>
</section>

<section id="overview"><div class="wrap center">
<p class="eyebrow rv">Context</p><h2 class="headline rv">${esc(e.head)}</h2>
<p class="body" data-words>${md(c.context)}</p>
<div class="stats" data-stagger>${e.stats.map(([n, l, s]) => `<div><div class="n" data-n="${esc(n)}">${esc(n)}</div><div class="l">${esc(l)}</div><div class="s">${esc(s)}</div></div>`).join('')}</div>
</div></section>

<div class="xp"><div class="pin"><div class="card"><img src="${img(c.hero[0])}" alt="3D render of the ${esc(c.title)} room in Alex's Tower"><div class="cap"><span class="badge">${BADGE[c.hero[1]]}</span><h3>Floor ${esc(c.floor)} of Alex's Tower.</h3><p>The project's room in the interactive 3D portfolio. <a href="../tower/index.html" style="color:#fff;text-decoration:underline">Enter the tower ↗</a></p></div></div></div></div>
<section class="alt" id="highlights" style="padding-bottom:70px"><div class="wrap"><p class="eyebrow rv">Highlights</p><h2 class="headline rv">What we built.</h2></div>
<div class="rail" id="r1" data-stagger>${c.highlights.map(([h, p], i) => `<article class="hcard"><i>0${i + 1}</i><h3>${esc(h)}</h3><p>${md(p)}</p></article>`).join('')}</div>
<div class="arrows"><button data-r="r1" data-d="-1" aria-label="Previous">‹</button><button data-r="r1" data-d="1" aria-label="Next">›</button></div></section>

<section><div class="wrap"><div class="big-card" data-zoom><div><p class="eyebrow">My role</p><h3>${esc(c.title)}, from brief to build.</h3><p>${md(c.role)}</p>${c.team ? `<p class="team"><b>Team:</b> ${c.team.map(esc).join(', ')}</p>` : ''}</div>
<div class="center"><span class="headline grad" style="font-size:clamp(3rem,8vw,6rem)">${esc(c.floor)}</span><p style="margin-top:6px">Floor ${esc(c.floor)} of <a href="../tower/index.html">Alex's Tower</a></p></div></div></div></section>
${x.html}
<section id="gallery" style="padding-bottom:70px"><div class="wrap"><p class="eyebrow rv">Gallery</p><h2 class="headline rv">Seen up close.</h2>
<p class="body rv" style="margin-left:0">Every visual is labelled: real screenshots and photos, AI-generated visuals, in-engine captures and portfolio animations are kept apart.</p></div>
<div class="rail" id="r2" data-stagger>${c.gallery.map(([n, b, cap]) => `<figure class="shot"><div class="ph"><img loading="lazy" src="${img(n)}" alt="${esc(cap)}"><span class="badge">${BADGE[b]}</span></div><figcaption>${esc(cap)}</figcaption></figure>`).join('')}</div>
<div class="arrows"><button data-r="r2" data-d="-1" aria-label="Previous">‹</button><button data-r="r2" data-d="1" aria-label="Next">›</button></div>
${c.links ? `<div class="links">${c.links.map(([l, u]) => `<a class="pill big" href="${esc(u)}" target="_blank" rel="noopener">${esc(l)} ↗</a>`).join('')}</div>` : ''}
</section>

<section class="alt"><div class="wrap center"><p class="eyebrow rv">What I learned</p>
<h2 class="headline rv"><span class="grad">${esc(e.learnHead)}</span></h2><p class="body" data-words>${md(c.learned)}</p>
<div class="cols" data-stagger>${c.tools.map((s, i) => `<div><span>${['✦', '◎', '⌘', '◇', '▲'][i % 5]}</span><b>${esc(s)}</b><small>Tool</small></div>`).join('')}</div>
<ul class="chips rv">${c.skills.map((s) => `<li>${esc(s)}</li>`).join('')}</ul>
<p class="note rv">${md(c.note)}</p></div></section>

<section class="more"><div class="wrap"><h2 class="headline rv" style="font-size:clamp(2rem,4vw,3rem)">Keep exploring.</h2></div>
<div class="rail">${others.map(([s, n, im]) => `<a class="mcard" href="../${s}/index.html"><div class="ph"><img loading="lazy" src="../${im}" alt="${esc(n)}"></div><b>${esc(n)}</b><small>View the case study ›</small></a>`).join('')}</div></section>
<footer>${esc(c.title)} · a project by Alexandre Graas · Brand &amp; Marketing Management, ICN Business School (Berlin) · <a href="../index.html">Portfolio</a></footer>
<div class="lb" id="lb"><img alt=""></div>
<script>
(()=>{const still=()=>document.body.classList.contains('still');
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.15});
document.querySelectorAll('.rv').forEach((el,i)=>{el.style.transitionDelay=(i%3)*90+'ms';io.observe(el)});
/* le visuel produit grandit puis se pose, comme sur les pages iPhone */
const st=document.getElementById('stage');const sc=()=>{if(still()){st.style.transform='none';return}const p=Math.min(1,scrollY/(innerHeight*.8));st.style.transform='scale('+(0.86+0.14*p)+') translateY('+(-p*30)+'px)'};addEventListener('scroll',sc,{passive:true});sc();
/* chiffres qui comptent */
const co=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;co.unobserve(e.target);const el=e.target,raw=el.dataset.n,m=raw.match(/^(\\D*)(\\d+)(.*)$/);if(!m||still())return;const end=+m[2],t0=performance.now();
const f=t=>{const k=Math.min(1,(t-t0)/1200),v=Math.round(end*(1-Math.pow(1-k,3)));el.textContent=m[1]+v+m[3];if(k<1)requestAnimationFrame(f)};requestAnimationFrame(f)}),{threshold:.6});
document.querySelectorAll('.stats .n').forEach(n=>co.observe(n));
document.querySelectorAll('.arrows button').forEach(b=>b.onclick=()=>{const r=document.getElementById(b.dataset.r);r.scrollBy({left:+b.dataset.d*r.clientWidth*.6,behavior:'smooth'})});
const m=document.getElementById('motion'),K='case-still';const set=v=>{document.body.classList.toggle('still',v);m.setAttribute('aria-pressed',v);m.textContent=v?'Motion on':'Reduce motion';try{localStorage.setItem(K,v?'1':'')}catch(e){}sc()};
let s=matchMedia('(prefers-reduced-motion: reduce)').matches;try{s=s||localStorage.getItem(K)==='1'}catch(e){}set(s);m.onclick=()=>set(!still());
const lb=document.getElementById('lb');document.querySelectorAll('.shot .ph').forEach(f=>f.onclick=()=>{const i=f.querySelector('img');lb.firstChild.src=i.src;lb.firstChild.alt=i.alt;lb.classList.add('on')});lb.onclick=()=>lb.classList.remove('on');
addEventListener('keydown',e=>{if(e.key==='Escape')lb.classList.remove('on')});})();
${x.js}
</script>
<script src="../anim.js"></script>
</body>
</html>
`;
}

for (const c of CASES) {
  await writeFile(path.join(root, 'public', c.slug, 'index.html'), page(c));
  console.log(`  ✓ public/${c.slug}/index.html`);
}
