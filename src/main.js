import * as THREE from 'three';
import '@fontsource-variable/archivo/wdth.css';
import '@fontsource/instrument-serif/latin-400-italic.css';
import './style.css';
import CONTENT from './content.json';
import { qualityTier, loadHDR, makeMaterials, makeComposer } from './realism.js';
import { makePhoto } from './photo.js';

(function(){
  var $=function(s,c){return (c||document).querySelector(s)};
  var clamp=function(v,a,b){return Math.min(b,Math.max(a,v))};
  var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  var px=0,py=0,hasPointer=false;
  addEventListener('pointermove',function(e){px=(e.clientX/innerWidth)*2-1;py=-((e.clientY/innerHeight)*2-1);hasPointer=true},{passive:true});

  /* ---------- contenu : src/content.json ---------- */
  var SITE=CONTENT.site||{},BASE=import.meta.env.BASE_URL;
  var STEPS=[{type:'intro',label:CONTENT.office.title,title:CONTENT.office.title,tag:CONTENT.office.tag}]
    .concat(CONTENT.projects.map(function(p){return Object.assign({},p,{bg:parseInt(String(p.bg).replace('#',''),16)})}))
    .concat([{type:'end',label:'Contact',title:CONTENT.contact.title,tag:CONTENT.contact.tag}]);
  var esc=function(v){return String(v==null?'':v).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
  /* Images d'un projet. Un nom simple ("affiche") renvoie aux fichiers produits par `npm run images`
     dans public/img/<slug>/ ; une URL complète (https://…, /…) est utilisée telle quelle. */
  function imgUrl(s,name,size){
    if(/^(https?:|data:|\/)/.test(name))return name;
    return BASE+'img/'+s.slug+'/'+String(name).replace(/\.[a-z0-9]+$/i,'')+'-'+size+'.webp';
  }
  function images(s,size){return (s.images||[]).filter(Boolean).map(function(n){return imgUrl(s,n,size)})}
  var N=STEPS.length,GAP=30;
  // Numéro d'étage = numéro du projet (comme dans le brief) : 00 bureau, 01…10, RDC.
  // Avant, l'ascenseur comptait les étages de l'immeuble (11…1) : « 10 » en arrivant chez DUO (01).
  function floorLabel(k){return k===N-1?'RDC':(STEPS[k].n||'00')}
  var EXPOSURE=1.0; // luminosité générale (tone mapping)
  var LIGHT={hemi:.7,sun:1.7,spot:22,env:.55,sky:.55,car:3,panel:6},ENV=.45; // intensités (unités physiques) // intensités (prototype : .95 / .9 / 1.1, trop fort : les teintes claires saturaient)

  /* ---------- HUD text panels ---------- */
  var hud=$('#hud'),els=[],dotsEl=$('#dots');
  STEPS.forEach(function(s,k){
    var sec=document.createElement('section');sec.className='st';
    var right=(k%2===1);s.objRight=right;
    if(s.type==='intro'){
      sec.classList.add('intro');
      sec.innerHTML='<div class="box"><span class="tag" style="color:var(--pink)">Alexandre Graas · ICN Business School · Nancy → Berlin</span><h1 class="big">Alex</h1><h2 class="big"><span class="serif" style="color:var(--pink)">Brand</span> &amp; marketing</h2></div>';
    }else if(s.type==='end'){
      sec.classList.add('end');
      var links=(SITE.email?'<a href="mailto:'+esc(SITE.email)+'">'+esc(SITE.email)+'</a>':'<span>[email à ajouter]</span>')
        +(SITE.linkedin?'<a href="'+esc(SITE.linkedin)+'" target="_blank" rel="noopener">LinkedIn ↗</a>':'<span>[LinkedIn à ajouter]</span>')
        +(SITE.pdf?'<a href="'+esc(BASE+SITE.pdf)+'" download>Portfolio PDF ↓</a>':'');
      sec.innerHTML='<div class="box"><span class="tag" style="color:var(--pink)">Une idée, un projet ?</span><h2 class="big">Parlons-en.</h2><div class="links">'+links+'</div><button class="pill" id="top" type="button">Revenir au début ↑</button></div>';
    }else{
      sec.classList.add(right?'l':'r');
      var extra=(s.role?'<p class="role"><b>Mon rôle :</b> '+esc(s.role)+'</p>':'')
        +(s.team&&s.team.length?'<p class="team"><span class="serif">avec</span> '+s.team.map(esc).join(', ')+'</p>':'');
      sec.innerHTML='<div class="box"><span class="num big" aria-hidden="true">'+esc(s.n)+'</span><span class="tag">'+esc(s.tag)+'</span><h2 class="big">'+esc(s.title)+'</h2><p>'+esc(s.text)+'</p>'+extra+'<ul class="chips">'+(s.chips||[]).map(function(c){return '<li>'+esc(c)+'</li>'}).join('')+'</ul></div>';
    }
    hud.insertBefore(sec,$('#hint'));els.push(sec);
    var b=document.createElement('button');b.type='button';b.setAttribute('aria-label','Aller à : '+(s.title||s.label));
    b.addEventListener('click',function(){scrollTo({top:k*STEP,behavior:reduce?'auto':'smooth'})});
    dotsEl.appendChild(b);
  });
  var dotBtns=Array.prototype.slice.call(dotsEl.children);
  /* Titres trop longs pour leur panneau (PRINTEMPS, CHILD'N'FUN…) : on réduit la taille jusqu'à ce qu'ils tiennent. */
  function fitTitles(){
    els.forEach(function(sec){
      var h=sec.querySelector('h2.big');if(!h||sec.classList.contains('intro')||sec.classList.contains('end'))return;
      h.style.fontSize='';var size=parseFloat(getComputedStyle(h).fontSize),n=20;
      while(h.scrollWidth>h.clientWidth+1&&size>18&&n--){size*=.92;h.style.fontSize=size+'px'}
    });
  }
  fitTitles();if(document.fonts&&document.fonts.ready)document.fonts.ready.then(fitTitles);
  var fitT=0;addEventListener('resize',function(){clearTimeout(fitT);fitT=setTimeout(fitTitles,150)});

  var STEP=1,sp=$('#sp');
  function layout(){STEP=Math.max(640,innerHeight*1.5);sp.style.height=((N-1)*STEP+innerHeight)+'px'}
  layout();

  function fail(){document.body.classList.add('nogl');sp.style.height='0'}
  if(!THREE||!THREE.WebGLRenderer){fail();return}

  /* ---------- renderer / scene ---------- */
  var canvas=$('#gl'),renderer;
  try{renderer=new THREE.WebGLRenderer({canvas:canvas,antialias:true,alpha:false,powerPreference:'high-performance'})}catch(e){fail();return}
  renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));
  var TIER=qualityTier();
  if(TIER==='low')renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.5));
  // Rendu physique : sortie sRGB, tone mapping neutre (garde les couleurs de la charte), ombres douces.
  renderer.outputColorSpace=THREE.SRGBColorSpace;
  renderer.toneMapping=THREE.NeutralToneMapping;
  renderer.toneMappingExposure=EXPOSURE;
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFShadowMap;
  var M=makeMaterials(renderer,TIER);
  var scene=new THREE.Scene();
  scene.fog=new THREE.FogExp2(0xbfc8de,.0045); // brume légère sur la ville
  (function(){
    var c=document.createElement('canvas');c.width=8;c.height=512;var x=c.getContext('2d'),g=x.createLinearGradient(0,0,0,512);
    g.addColorStop(0,'#0A0E33');g.addColorStop(.55,'#2230F5');g.addColorStop(.85,'#8A7BE8');g.addColorStop(1,'#FFC3E6');
    x.fillStyle=g;x.fillRect(0,0,8,512);scene.background=new THREE.CanvasTexture(c);
  })();
  var camera=new THREE.PerspectiveCamera(55,1,.1,400);
  scene.add(camera);

  function glossy(c,r,o){return new THREE.MeshPhysicalMaterial(Object.assign({color:c,roughness:r==null?.2:r,metalness:.05,clearcoat:1,clearcoatRoughness:.12,envMapIntensity:1.1},o||{}))}
  function chrome(c){return new THREE.MeshPhysicalMaterial({color:c,roughness:.12,metalness:1,envMapIntensity:1.4})}
  function matte(c,e){return new THREE.MeshStandardMaterial({color:c,roughness:.9,metalness:0,envMapIntensity:e==null?.25:e})}
  function metal(c){return new THREE.MeshStandardMaterial({color:c,roughness:.38,metalness:.85,envMapIntensity:.8})}
  function bar(a,b,r,mat){
    var d=new THREE.Vector3().subVectors(b,a),len=d.length();
    var m=new THREE.Mesh(new THREE.CylinderGeometry(r,r,len,16),mat);
    m.position.copy(a).addScaledVector(d,.5);
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),d.clone().normalize());
    return m;
  }
  function box(w,h,d,mat,x,y,z,parent){var m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),mat);m.position.set(x,y,z);if(parent)parent.add(m);return m}
  function makeEnv(){
    var es=new THREE.Scene(),geo=new THREE.SphereGeometry(10,32,16),cols=[],pos=geo.attributes.position;
    var c1=new THREE.Color(0x2230F5),c2=new THREE.Color(0xFFC3E6);
    for(var i=0;i<pos.count;i++){var c=c1.clone().lerp(c2,(pos.getY(i)/10+1)/2);cols.push(c.r,c.g,c.b)}
    geo.setAttribute('color',new THREE.Float32BufferAttribute(cols,3));
    es.add(new THREE.Mesh(geo,new THREE.MeshBasicMaterial({vertexColors:true,side:THREE.BackSide})));
    function panel(x,y,z,w,h,col){var m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({color:col,side:THREE.DoubleSide}));m.position.set(x,y,z);m.lookAt(0,0,0);es.add(m)}
    // ENV règle la force des reflets/de la lumière ambiante (prototype : 1 → les teintes claires saturaient)
    panel(5,6,5,5,5,new THREE.Color(3,3,3).multiplyScalar(ENV));
    panel(-7,2,3,3,6,new THREE.Color(2.4,1.5,2.1).multiplyScalar(ENV));
    panel(0,-6,4,8,2,new THREE.Color(1.2,1.3,3).multiplyScalar(ENV));
    panel(0,3,-8,10,4,new THREE.Color(1.6,1.6,2.4).multiplyScalar(ENV));
    var pm=new THREE.PMREMGenerator(renderer),rt=pm.fromScene(es,.04);
    pm.dispose();return rt.texture;
  }
  try{scene.environment=makeEnv()}catch(e){}
  /* Lumières : un ciel/studio HDRI (reflets + lumière d'ambiance), le soleil qui entre par la baie,
     un projecteur sur l'objet. Soleil et projecteur suivent l'étage courant : leur nombre reste fixe. */
  var hemi=new THREE.HemisphereLight(0xe6ebff,0xc9c2b8,LIGHT.hemi) /* lumière renvoyée par le sol : éclaire le plafond */;scene.add(hemi);
  var sun=new THREE.DirectionalLight(0xfff0dc,LIGHT.sun);sun.castShadow=true;
  sun.shadow.mapSize.set(TIER==='high'?2048:1024,TIER==='high'?2048:1024);
  var sc=sun.shadow.camera;sc.left=-14;sc.right=14;sc.top=10;sc.bottom=-10;sc.near=1;sc.far=60;
  sun.shadow.bias=-.0004;sun.shadow.normalBias=.03;sun.shadow.radius=4;
  scene.add(sun,sun.target);
  var spot=new THREE.SpotLight(0xfff6ee,LIGHT.spot,0,.42,.65,2);spot.castShadow=true;
  spot.shadow.mapSize.set(1024,1024);spot.shadow.bias=-.0003;spot.shadow.normalBias=.02;spot.shadow.radius=6;
  scene.add(spot,spot.target);
  // HDRI chargés en différé : studio photo pour les reflets, vrai ciel derrière les vitres.
  (function(){
    // image HDRI d'origine (équirectangulaire) : Three la précalcule lui-même, et le mode photo l'utilise telle quelle
    loadHDR('studio').then(function(t){scene.environment=t;scene.environmentIntensity=LIGHT.env}).catch(function(){});
    loadHDR('sky').then(function(t){scene.background=t;scene.backgroundIntensity=LIGHT.sky}).catch(function(){});
  })();

  /* ---------- exhibits ---------- */
  function buildContact(scene){
    var g=new THREE.Group();scene.add(g);
    var knot=new THREE.Mesh(new THREE.TorusKnotGeometry(1.2,.42,200,32,3,2),glossy(0xFFC3E6,.15));g.add(knot);
    var ring=new THREE.Mesh(new THREE.TorusGeometry(2.1,.12,24,96),chrome(0xF1EDFA));g.add(ring);
    var ball=new THREE.Mesh(new THREE.SphereGeometry(.5,40,28),glossy(0x2230F5,.15));g.add(ball);
    return {update:function(t,p){
      knot.rotation.y=t*.0006;knot.rotation.x=t*.0004+p.y*.4;
      ring.rotation.x=1.2+p.y*.3;ring.rotation.y=t*.0005+p.x*.5;
      ball.position.set(Math.sin(t*.0012)*2.1,Math.cos(t*.0012)*.9,Math.cos(t*.0012)*1.4);
    }};
  }
  function pivot(g,t,p){g.rotation.y+=(Math.sin(t*.0006)*.5+p.x*.6-g.rotation.y)*.06;g.rotation.x+=(-p.y*.3-g.rotation.x)*.06}
  function globe(scene){
    var g=new THREE.Group();scene.add(g);
    g.add(new THREE.Mesh(new THREE.SphereGeometry(2,48,32),glossy(0x2230F5,.3)));
    g.add(new THREE.Mesh(new THREE.SphereGeometry(2.05,24,16),new THREE.MeshBasicMaterial({color:0xFFC3E6,wireframe:true,transparent:true,opacity:.45})));
    function ll(lat,lon,r){var ph=(90-lat)*Math.PI/180,th=(lon+180)*Math.PI/180;return new THREE.Vector3(-r*Math.sin(ph)*Math.cos(th),r*Math.cos(ph),r*Math.sin(ph)*Math.sin(th))}
    var pin=new THREE.Mesh(new THREE.SphereGeometry(.17,20,14),glossy(0xFFC3E6,.1));pin.position.copy(ll(-16.5,145.5,2.12));g.add(pin);
    [[52.5,13.4],[48.7,6.2]].forEach(function(c){var m=new THREE.Mesh(new THREE.SphereGeometry(.1,16,12),glossy(0xF1EDFA,.1));m.position.copy(ll(c[0],c[1],2.1));g.add(m)});
    var orb=new THREE.Mesh(new THREE.TorusGeometry(3,.02,12,120),chrome(0xF1EDFA));orb.rotation.x=1.2;g.add(orb);
    return {update:function(t,p){g.rotation.y=t*.00025+p.x*.5-1.2;g.rotation.x=-p.y*.25+.2;pin.scale.setScalar(1+.35*Math.sin(t*.004))}};
  }
  function office(scene){
    var g0=new THREE.Group();scene.add(g0);
    var g=new THREE.Group();g.rotation.y=Math.PI/2;g0.add(g);
    var wood=M.oak(1,.5),dark=M.anodized(0x1c1f2e);
    box(4,.14,2,wood,0,-.9,0,g);
    [[-1.8,-.9],[1.8,-.9],[-1.8,.9],[1.8,.9]].forEach(function(l){box(.1,1.6,.1,dark,l[0],-1.7,l[1]*.9,g)});
    // monitor with live-drawn screen
    var c=document.createElement('canvas');c.width=1024;c.height=576;var x=c.getContext('2d'),tex=new THREE.CanvasTexture(c);
    function draw(){
      x.fillStyle='#2230F5';x.fillRect(0,0,1024,576);
      x.fillStyle='#FFC3E6';x.font='800 64px "Archivo Variable", Archivo, Arial, sans-serif';x.fillText('ALEX',60,150);
      x.fillStyle='#F1EDFA';x.font='700 40px "Archivo Variable", Archivo, Arial, sans-serif';x.fillText('Brand & marketing',60,215);
      x.font='600 26px "Archivo Variable", Archivo, Arial, sans-serif';x.fillText('Portfolio 2026 · ICN Business School',60,520);
      x.strokeStyle='rgba(241,237,250,.5)';x.lineWidth=3;x.strokeRect(560,90,380,380);x.beginPath();x.arc(750,280,110,0,6.283);x.stroke();
      tex.needsUpdate=true;
    }
    draw();if(document.fonts&&document.fonts.ready)document.fonts.ready.then(draw);
    box(3.3,1.9,.12,metal(0x0A0E33),0,.3,-.2,g);
    var scr=new THREE.Mesh(new THREE.PlaneGeometry(3.1,1.74),new THREE.MeshStandardMaterial({color:0x000000,emissive:0xffffff,emissiveMap:tex,emissiveIntensity:1.3,roughness:.15}));tex.colorSpace=THREE.SRGBColorSpace;scr.position.set(0,.3,-.27);scr.rotation.y=Math.PI;g.add(scr); // z=-.27 : devant le cadre (à -.13 il était caché derrière)
    box(.18,.7,.18,metal(0x0A0E33),0,-.5,-.2,g);
    box(1.1,.05,.5,metal(0x0A0E33),0,-.84,-.2,g);
    // laptop-free: a small sculpture on the desk
    var knot=new THREE.Mesh(new THREE.TorusKnotGeometry(.28,.09,120,16,2,3),chrome(0xFFC3E6));knot.position.set(1.5,-.45,.4);g.add(knot);
    return {update:function(t,p){knot.rotation.y=t*.001;knot.rotation.x=t*.0006;g0.rotation.y+=(p.x*.15-g0.rotation.y)*.05}};
  }
  var cardBuilders=[
    function duo(scene){
      var g=new THREE.Group();scene.add(g);
      // verre épais teinté (réfraction réelle), bouchons en métal brossé
      function glassOf(tint){return TIER==='high'
        ?new THREE.MeshPhysicalMaterial({color:0xffffff,transmission:1,thickness:1.4,ior:1.5,roughness:.04,attenuationColor:tint,attenuationDistance:.9,clearcoat:1,clearcoatRoughness:.05,envMapIntensity:1.2,specularIntensity:1})
        :glossy(tint,.08,{transparent:true,opacity:.85})}
      var rose=glassOf(0xE5A9B8),slate=glassOf(0x7F93AE),cap=new THREE.MeshStandardMaterial({color:0x2b2b33,metalness:1,roughness:.25}),red=glossy(0xB5403A,.3);
      var b1=new THREE.Group(),b2=new THREE.Group();
      b1.add(new THREE.Mesh(new THREE.CylinderGeometry(.85,.95,2.6,48),rose));
      var n1=new THREE.Mesh(new THREE.CylinderGeometry(.28,.34,.6,24),rose);n1.position.y=1.6;b1.add(n1);
      var c1=new THREE.Mesh(new THREE.CylinderGeometry(.36,.36,.5,24),cap);c1.position.y=2.15;b1.add(c1);
      b2.add(new THREE.Mesh(new THREE.BoxGeometry(1.5,2.6,1),slate));
      var n2=new THREE.Mesh(new THREE.CylinderGeometry(.28,.34,.6,24),slate);n2.position.y=1.6;b2.add(n2);
      var c2=new THREE.Mesh(new THREE.BoxGeometry(.6,.5,.6),cap);c2.position.y=2.15;b2.add(c2);
      var col=new THREE.Mesh(new THREE.BoxGeometry(.12,2.6,.1),red);col.position.set(.75,0,.52);b2.add(col);
      b1.position.set(-.7,0,0);b1.rotation.z=.12;b2.position.set(.8,0,.2);b2.rotation.z=-.12;
      g.add(b1);g.add(b2);
      return {update:function(t,p){b1.position.x=-.7-Math.sin(t*.0012)*.08;b2.position.x=.8+Math.sin(t*.0012)*.08;pivot(g,t,p)}};
    },
    function dream(scene){
      var g=new THREE.Group();scene.add(g);var rings=[];
      [[1,0x0A0E33],[1.8,0x2230F5],[2.6,0xFFC3E6]].forEach(function(r){
        var m=new THREE.Mesh(new THREE.TorusGeometry(r[0],.09,24,96),glossy(r[1],.2));g.add(m);rings.push(m);
      });
      g.add(new THREE.Mesh(new THREE.SphereGeometry(.6,40,28),glossy(0xFFC3E6,.15)));
      var V=THREE.Vector3,a=new V(.3,.3,.9),b=new V(1.9,1.9,.9);
      g.add(bar(a,b,.1,chrome(0x2230F5)));
      var cone=new THREE.Mesh(new THREE.ConeGeometry(.3,.65,24),chrome(0x2230F5));
      cone.position.copy(b);cone.quaternion.setFromUnitVectors(new V(0,1,0),new V(1,1,0).normalize());g.add(cone);
      return {update:function(t,p){
        rings.forEach(function(r,i){r.scale.setScalar(1+.06*Math.sin(t*.002+i*1.1))});
        pivot(g,t,p);
      }};
    },
    function closet(scene){
      var g=new THREE.Group();g.scale.setScalar(.85);g.position.y=.2;scene.add(g);
      var V=THREE.Vector3,m=chrome(0x2230F5),hook=new THREE.Mesh(new THREE.TorusGeometry(.42,.08,16,40,Math.PI*1.5),m);
      hook.position.set(0,2.3,0);hook.rotation.z=Math.PI*.1;g.add(hook);
      g.add(bar(new V(0,1.9,0),new V(0,1.2,0),.08,m));
      g.add(bar(new V(0,1.2,0),new V(-2.3,-.2,0),.08,m));
      g.add(bar(new V(0,1.2,0),new V(2.3,-.2,0),.08,m));
      g.add(bar(new V(-2.3,-.2,0),new V(2.3,-.2,0),.08,m));
      var pink=glossy(0xFFC3E6,.35);
      function part(w,h,x,y,rz){var b=new THREE.Mesh(new THREE.BoxGeometry(w,h,.35),pink);b.position.set(x,y,0);b.rotation.z=rz||0;g.add(b)}
      part(1.7,1.7,0,-1.15);part(.8,.5,-1.1,-.55,.5);part(.8,.5,1.1,-.55,-.5);
      return {update:function(t,p){g.rotation.z=Math.sin(t*.0015)*.06;pivot(g,t,p)}};
    },
    function bento(scene){
      var g=new THREE.Group();g.scale.setScalar(.95);scene.add(g);
      var lacquer=glossy(0x1c1f45,.2);
      box(3.6,.5,2.5,lacquer,0,-.35,0,g);
      box(.08,.5,2.5,glossy(0xF1EDFA,.3),.1,-.1,0,g);box(1.7,.5,.08,glossy(0xF1EDFA,.3),-.85,-.1,0,g);
      var white=glossy(0xffffff,.3);
      [-.62,.62].forEach(function(z){var r=new THREE.Mesh(new THREE.CylinderGeometry(.5,.5,.45,32),white);r.position.set(-.95,.1,z);g.add(r)});
      var plum=new THREE.Mesh(new THREE.SphereGeometry(.17,16,12),glossy(0xB5403A,.2));plum.position.set(-.95,.4,-.62);g.add(plum);
      box(1.2,.4,.8,glossy(0xFFD46B,.3),.95,.05,-.62,g);
      box(1.2,.4,.8,glossy(0xFF8A5C,.3),.95,.05,.55,g);
      for(var i=0;i<3;i++){var br=new THREE.Mesh(new THREE.SphereGeometry(.2,16,12),glossy(0x3DAA6B,.4));br.position.set(.5+i*.32,.35,.55+(i%2)*.1);g.add(br)}
      var lid=box(3.6,.12,2.5,new THREE.MeshPhysicalMaterial({color:0xffffff,transparent:true,opacity:.22,roughness:.1,clearcoat:1}),0,1.5,0,g);
      return {update:function(t,p){lid.position.y=1.5+Math.sin(t*.0018)*.12;lid.rotation.y=Math.sin(t*.001)*.15;pivot(g,t,p)}};
    },
    function mazic(scene){
      var g=new THREE.Group();scene.add(g);
      var band=new THREE.Mesh(new THREE.TorusGeometry(1.5,.16,16,64,Math.PI),chrome(0xF1EDFA));band.position.y=.4;g.add(band);
      [-1.5,1.5].forEach(function(x){
        var cup=new THREE.Mesh(new THREE.CylinderGeometry(.62,.62,.5,40),glossy(0x2230F5,.2));cup.rotation.z=Math.PI/2;cup.position.set(x,.4,0);g.add(cup);
        var pad=new THREE.Mesh(new THREE.TorusGeometry(.55,.14,12,40),glossy(0xFFC3E6,.5));pad.rotation.y=Math.PI/2;pad.position.set(x>0?x-.3:x+.3,.4,0);g.add(pad);
      });
      var bars=[];
      for(var i=0;i<9;i++){var b=new THREE.Mesh(new THREE.BoxGeometry(.2,1,.2),glossy(i%2?0xFFC3E6:0xF1EDFA,.2));b.position.set(-1.6+i*.4,-1.4,0);g.add(b);bars.push(b)}
      return {update:function(t,p){bars.forEach(function(b,i){var h=.4+Math.abs(Math.sin(t*.004+i*.7))*1.4;b.scale.y=h;b.position.y=-1.9+h/2});pivot(g,t,p)}};
    },
    function cnf(scene){
      var g=new THREE.Group();scene.add(g);
      var sh=new THREE.Shape();sh.moveTo(0,-1.3);sh.bezierCurveTo(-2.6,.4,-1.4,2,0,.9);sh.bezierCurveTo(1.4,2,2.6,.4,0,-1.3);
      var hg=new THREE.ExtrudeGeometry(sh,{depth:.5,bevelEnabled:true,bevelSize:.12,bevelThickness:.12,bevelSegments:6,curveSegments:32});
      var heart=new THREE.Mesh(hg,glossy(0xFFC3E6,.15));heart.position.set(0,-.1,-.25);heart.scale.setScalar(.8);g.add(heart);
      var ring=new THREE.Group();g.add(ring);var cols=[0x2230F5,0xFFE3A3,0xD8F3E6,0xE4D2FF,0xFF8A5C,0xC9D4FF,0x3DAA6B,0xF1EDFA];
      for(var i=0;i<8;i++){var a=i/8*Math.PI*2,m=new THREE.Mesh(new THREE.SphereGeometry(.28,24,18),glossy(cols[i],.2));m.position.set(Math.cos(a)*2.6,Math.sin(a)*2.6*.8,0);ring.add(m)}
      return {update:function(t,p){ring.rotation.z=t*.0005;heart.scale.setScalar(.8*(1+.05*Math.sin(t*.004)));pivot(g,t,p)}};
    },
    function plane(scene){
      var g=new THREE.Group();scene.add(g);
      var body=glossy(0xffffff,.15),gold=glossy(0xD6B36A,.2),navy=glossy(0x14204a,.2);
      var f=new THREE.Mesh(new THREE.CylinderGeometry(.5,.5,4,40),body);f.rotation.z=Math.PI/2;g.add(f);
      var nose=new THREE.Mesh(new THREE.SphereGeometry(.5,32,24),body);nose.position.x=2;nose.scale.set(1.5,1,1);g.add(nose);
      var tail=new THREE.Mesh(new THREE.ConeGeometry(.5,1.4,32),body);tail.rotation.z=Math.PI/2;tail.position.x=-2.7;g.add(tail);
      var stripe=new THREE.Mesh(new THREE.CylinderGeometry(.51,.51,.18,40),gold);stripe.rotation.z=Math.PI/2;stripe.position.x=.6;g.add(stripe);
      [1,-1].forEach(function(s){
        var w=box(1.3,.08,2.3,body,.3,-.1,s*1.35,g);w.rotation.y=-s*.45;
        var e=new THREE.Mesh(new THREE.CylinderGeometry(.22,.22,.8,20),navy);e.rotation.z=Math.PI/2;e.position.set(.9,-.38,s*1.3);g.add(e);
        var st=box(.7,.06,1,body,-2.4,0,s*.6,g);st.rotation.y=-s*.35;
      });
      var fin=box(1,.9,.08,gold,-2.3,.65,0,g);fin.rotation.z=-.5;
      return {update:function(t,p){g.rotation.y=Math.sin(t*.0006)*.6+p.x*.5-.4;g.rotation.z=Math.sin(t*.0012)*.08+.1;g.position.y=Math.sin(t*.0015)*.15}};
    },
    function bag(scene){
      var g=new THREE.Group();scene.add(g);
      var body=glossy(0xFFC3E6,.25);
      box(2.2,2.5,1.2,body,0,-.2,0,g);
      var h1=new THREE.Mesh(new THREE.TorusGeometry(.6,.07,12,32,Math.PI),chrome(0xF1EDFA));h1.position.set(0,1.05,.2);g.add(h1);
      var h2=h1.clone();h2.position.z=-.2;g.add(h2);
      box(2.24,.14,1.24,glossy(0x2230F5,.25),0,.55,0,g);
      var star=new THREE.Mesh(new THREE.OctahedronGeometry(.28,0),chrome(0xF1EDFA));star.position.set(0,-.3,.65);g.add(star);
      return {update:function(t,p){star.rotation.y=t*.002;g.position.y=Math.sin(t*.0014)*.1;pivot(g,t,p)}};
    },
    function blocks(scene){
      var g=new THREE.Group();scene.add(g);
      function brick(w,d,col,x,y,z,studs){
        var b=box(w,.8,d,glossy(col,.25),x,y,z,g);
        for(var i=0;i<studs[0];i++)for(var j=0;j<studs[1];j++){var s=new THREE.Mesh(new THREE.CylinderGeometry(.2,.2,.18,20),glossy(col,.25));s.position.set(x-w/2+.35+i*.7,y+.49,z-d/2+.35+j*.7);g.add(s)}
        return b;
      }
      brick(2.8,1.4,0x2230F5,0,-.8,0,[4,2]);brick(2.1,1.4,0xFFC3E6,.35,0,0,[3,2]);brick(1.4,1.4,0xFFE3A3,-.3,.8,0,[2,2]);
      return {update:function(t,p){g.rotation.y+=(Math.sin(t*.0008)*.6+p.x*.5-g.rotation.y)*.06;g.rotation.x+=(-p.y*.25-g.rotation.x)*.06}};
    }
  ];

  /* ---------- canvas textures ---------- */
  function hexStr(col){return '#'+('000000'+col.toString(16)).slice(-6)}
  function framePanel(num,title,col){
    var img=null,caption='';
    var c=document.createElement('canvas');c.width=1024;c.height=640;
    var x=c.getContext('2d'),tex=new THREE.CanvasTexture(c),hex=hexStr(col);
    function draw(){
      if(img){
        var iw=img.naturalWidth||img.width,ih=img.naturalHeight||img.height,sc=Math.max(1024/iw,640/ih),dw=iw*sc,dh=ih*sc;
        x.fillStyle='#fff';x.fillRect(0,0,1024,640);x.drawImage(img,(1024-dw)/2,(640-dh)/2,dw,dh);tex.needsUpdate=true;return;
      }
      x.fillStyle=hex;x.fillRect(0,0,1024,640);
      x.strokeStyle='rgba(10,14,51,.16)';x.lineWidth=2;
      for(var i=0;i<=1024;i+=64){x.beginPath();x.moveTo(i,0);x.lineTo(i,640);x.stroke()}
      for(var j=0;j<=640;j+=64){x.beginPath();x.moveTo(0,j);x.lineTo(1024,j);x.stroke()}
      x.fillStyle='#0A0E33';x.font='700 30px "Archivo Variable", Archivo, Arial, sans-serif';x.fillText(num+' · PROJET',48,76);
      x.font='800 84px "Archivo Variable", Archivo, Arial, sans-serif';
      var words=title.toUpperCase().split(' '),line='',y=170;
      words.forEach(function(w){var test=line?line+' '+w:w;if(x.measureText(test).width>900&&line){x.fillText(line,48,y);y+=88;line=w}else line=test});
      x.fillText(line,48,y);
      x.setLineDash([16,12]);x.lineWidth=4;x.strokeStyle='#0A0E33';x.strokeRect(48,360,928,224);
      x.beginPath();x.moveTo(48,360);x.lineTo(976,584);x.moveTo(976,360);x.lineTo(48,584);x.stroke();x.setLineDash([]);
      x.fillStyle=hex;x.fillRect(372,448,280,48);x.fillStyle='#0A0E33';x.font='700 30px "Archivo Variable", Archivo, Arial, sans-serif';x.textAlign='center';x.fillText('TON VISUEL ICI',512,482);x.textAlign='left';
      tex.needsUpdate=true;
    }
    draw();if(document.fonts&&document.fonts.ready)document.fonts.ready.then(draw);
    var g=new THREE.Group();
    g.userData.setImage=function(im){img=im;draw()};
    box(3.7,2.35,.12,metal(0x0A0E33),0,0,0,g);
    var plane=new THREE.Mesh(new THREE.PlaneGeometry(3.5,2.19),new THREE.MeshBasicMaterial({map:tex,toneMapped:false}));plane.position.z=.07;g.add(plane);g.userData.plane=plane;
    return g;
  }
  function signTex(num,title,tag,col){
    var c=document.createElement('canvas');c.width=2048;c.height=480;
    var x=c.getContext('2d'),tex=new THREE.CanvasTexture(c),hex=hexStr(col);
    function draw(){
      x.fillStyle=hex;x.fillRect(0,0,2048,480);
      x.fillStyle='#0A0E33';x.font='700 44px "Archivo Variable", Archivo, Arial, sans-serif';x.fillText((tag||'').toUpperCase(),90,100);
      x.font='850 250px "Archivo Variable", Archivo, Arial, sans-serif';x.fillText(num||'',90,370);
      x.font='850 130px "Archivo Variable", Archivo, Arial, sans-serif';
      var words=(title||'').toUpperCase().split(' '),line='',y=270,xs=num?600:90;
      words.forEach(function(w){var test=line?line+' '+w:w;if(x.measureText(test).width>1350&&line){x.fillText(line,xs,y);y+=130;line=w}else line=test});
      x.fillText(line,xs,y);
      tex.needsUpdate=true;
    }
    draw();if(document.fonts&&document.fonts.ready)document.fonts.ready.then(draw);
    return tex;
  }
  function numTex(txt){
    var c=document.createElement('canvas');c.width=128;c.height=64;var x=c.getContext('2d');
    x.fillStyle='#0A0E33';x.fillRect(0,0,128,64);x.fillStyle='#FFC3E6';x.font='800 44px "Archivo Variable", Archivo, Arial, sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText(txt,64,34);
    return new THREE.CanvasTexture(c);
  }
  /* ---------- skyline ---------- */
  (function(){
    var c=document.createElement('canvas');c.width=64;c.height=64;var x=c.getContext('2d');
    // façades vitrées de jour : bandeaux de verre sombre et allèges claires
    x.fillStyle='#b8c0d4';x.fillRect(0,0,64,64);
    for(var j=0;j<8;j++){x.fillStyle=['#5b6886','#66748f','#4f5c7a'][j%3];x.fillRect(0,j*8+1,64,5)}
    for(var i=0;i<8;i++){x.fillStyle='rgba(30,34,50,.35)';x.fillRect(i*8,0,1,64)}
    var t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.colorSpace=THREE.SRGBColorSpace;
    var mat=new THREE.MeshStandardMaterial({map:t,roughness:.35,metalness:.4,envMapIntensity:1});
    for(var n=0;n<150;n++){
      var w=4+Math.random()*9,h=16+Math.random()*48,d=4+Math.random()*9,g=new THREE.BoxGeometry(w,h,d),uv=g.attributes.uv;
      for(var i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)*Math.max(w,d)/6,uv.getY(i)*h/6);
      var m=new THREE.Mesh(g,mat);m.position.set(36+Math.random()*150,h/2-14,(Math.random()-.5)*300);m.userData.sky=true;scene.add(m);
    }
  })();

  /* ---------- the tower ---------- */
  var H=6,RX=7.5,EX=.4,floors=[],carFloorY=0,framePlanes=[];
  var plinthMat=M.marble(1.5,.5),wallWhite=M.plaster(0xF4F2F7),ceilMat=M.plaster(0xFFFFFF,5,3),doorMat=M.steel(0xC4C8D4,.28),mullionMat=M.anodized(0x23263a),frameMat=M.anodized(0x15172a);
  var glassMat=M.glass(),floorMat=M.concrete(5,3);
  var lightMat=new THREE.MeshStandardMaterial({color:0x000000,emissive:0xffffff,emissiveIntensity:LIGHT.panel}) /* très lumineux : seules les lampes déclenchent le halo */,pinkGlow=new THREE.MeshStandardMaterial({color:0x000000,emissive:0xFFC3E6,emissiveIntensity:2.5});


  STEPS.forEach(function(s,k){
    s.objRight=(k===0||k===N-1)?true:(k%2===1);
    var fg=new THREE.Group();fg.position.y=(N-1-k)*H;scene.add(fg);
    var rec={g:fg,k:k};
    // slabs
    box(20.4,.3,12.4,floorMat,11.95,-.15,0,fg);
    box(20.4,.3,12.4,ceilMat,11.95,4.55,0,fg);
    // walls: accent (north), white (south), lobby wall with door opening
    var accent=s.bg||0x2230F5;
    box(20.4,4.4,.2,M.plaster(accent),11.95,2.2,-6.1,fg);
    box(20.4,4.4,.2,wallWhite,11.95,2.2,6.1,fg);
    box(.3,4.4,5,wallWhite,1.7,2.2,-3.5,fg);
    box(.3,4.4,5,wallWhite,1.7,2.2,3.5,fg);
    box(.3,2,2,wallWhite,1.7,3.4,0,fg);
    box(.3,1.6,4,matte(0x10132e,.1),1.7,5.2,0,fg);
    // glass wall (east) with mullions
    var glass=new THREE.Mesh(new THREE.PlaneGeometry(12,4.4),glassMat);glass.userData.noShadow=true;
    glass.position.set(22.1,2.2,0);glass.rotation.y=Math.PI/2;fg.add(glass);
    for(var z=-6;z<=6;z+=3)box(.14,4.4,.14,mullionMat,22.1,2.2,z,fg);
    box(.2,.14,12.2,mullionMat,22.1,0.07,0,fg);box(.2,.14,12.2,mullionMat,22.1,4.4,0,fg);
    // ceiling light panels
    for(var lx=0;lx<4;lx++)for(var lz=-1;lz<=1;lz++)box(2.2,.04,1.3,lightMat,6+lx*5.2,4.38,lz*3.6,fg);
    // north sign + south frames
    var sign=new THREE.Mesh(new THREE.PlaneGeometry(11,2.57),new THREE.MeshBasicMaterial({map:signTex(s.n||(k===0?'00':''),s.title||(k===0?'Mon bureau':'Accueil'),s.tag||(k===0?'Dernier étage':'Rez-de-chaussée'),accent),toneMapped:false}));
    sign.position.set(14,2.5,-5.98);fg.add(sign);
    var fp=null;
    if(s.n){
      fp=framePanel(s.n,s.title,s.bg);fp.scale.setScalar(1.25);fp.position.set(11,2.2,5.95);fp.rotation.y=Math.PI;fg.add(fp);
      var fp2=framePanel(s.n,s.title,s.bg);fp2.scale.setScalar(1.25);fp2.position.set(17,2.2,5.95);fp2.rotation.y=Math.PI;fg.add(fp2);
      rec.frames=[fp,fp2];
      [fp,fp2].forEach(function(f,ix){f.userData.plane.userData.k=k;f.userData.plane.userData.ix=ix;framePlanes.push(f.userData.plane)});
      // textures murales (1024 px) : chargées quand l'étage approche, voir loadImages()
      rec.wall=images(s,1024).slice(0,2);rec.loaded=false;
    }
    // plinth + exhibit
    var oz=s.objRight?2.2:-2.2;
    var ex=new THREE.Group();ex.position.set(14,2.5,oz);ex.scale.setScalar(.66);fg.add(ex);
    var api;
    if(k===0){api=office(ex);ex.scale.setScalar(.6);ex.position.set(14,1.5,oz)}
    else{
      var pl=new THREE.Mesh(new THREE.CylinderGeometry(1.5,1.6,.5,48),plinthMat);pl.position.set(14,.25,oz);fg.add(pl);
      var halo=new THREE.Mesh(new THREE.TorusGeometry(1.62,.03,8,64),pinkGlow);halo.rotation.x=Math.PI/2;halo.position.set(14,.52,oz);fg.add(halo);
      // objet choisi par son nom (champ "exhibit" de content.json), plus par la position de l'étage
      var B={duo:cardBuilders[0],dream:cardBuilders[1],closet:cardBuilders[2],bento:cardBuilders[3],mazic:cardBuilders[4],heart:cardBuilders[5],plane:cardBuilders[6],bag:cardBuilders[7],blocks:cardBuilders[8],globe:globe,contact:buildContact};
      api=(k===N-1?buildContact:(B[s.exhibit]||buildContact))(ex);
    }
    // landing doors + frame + floor plates
    var dLeft=box(.05,2.4,1.02,doorMat,1.48,1.2,-.5,fg),dRight=box(.05,2.4,1.02,doorMat,1.48,1.2,.5,fg);
    box(.1,2.4,.1,frameMat,1.9,1.2,-1.05,fg);box(.1,2.4,.1,frameMat,1.9,1.2,1.05,fg);box(.1,.12,2.2,frameMat,1.9,2.46,0,fg);
    var lbl=floorLabel(k);
    var plIn=new THREE.Mesh(new THREE.PlaneGeometry(.7,.35),new THREE.MeshBasicMaterial({map:numTex(lbl)}));plIn.position.set(1.53,2.75,0);plIn.rotation.y=-Math.PI/2;fg.add(plIn);
    var plOut=new THREE.Mesh(new THREE.PlaneGeometry(.9,.45),new THREE.MeshBasicMaterial({map:numTex(lbl)}));plOut.position.set(1.86,2.95,0);plOut.rotation.y=Math.PI/2;fg.add(plOut);
    rec.api=api;rec.dL=dLeft;rec.dR=dRight;rec.oz=oz;floors.push(rec);
  });

  /* shaft + car */
  var shaftMat=matte(0x0c0f2a,.05);
  box(.2,H*N+4,3.6,shaftMat,-1.7,H*N/2-2,0,scene);
  box(3.6,H*N+4,.2,shaftMat,0,H*N/2-2,-1.8,scene);box(3.6,H*N+4,.2,shaftMat,0,H*N/2-2,1.8,scene);
  var car=new THREE.Group();scene.add(car);
  var carWall=metal(0xB9BEDB);
  box(3,.1,3.2,matte(0x1c1f45,.2),0,-.05,0,car);
  box(3,.1,3.2,carWall,0,3.05,0,car);
  box(1.6,.04,1.6,lightMat,0,2.98,0,car);
  box(.1,3,3.2,carWall,-1.5,1.5,0,car);
  box(3,3,.1,carWall,0,1.5,-1.6,car);box(3,3,.1,carWall,0,1.5,1.6,car);
  box(.04,1.6,.9,metal(0x0A0E33),-1.43,1.5,0,car);
  var panelDots=new THREE.Mesh(new THREE.PlaneGeometry(.5,1.2),new THREE.MeshBasicMaterial({color:0xFFC3E6}));panelDots.position.set(-1.4,1.5,0);panelDots.rotation.y=Math.PI/2;car.add(panelDots);
  var carLight=new THREE.PointLight(0xfff2e4,LIGHT.car,7,2);carLight.position.set(0,2.6,0);car.add(carLight);
  // Portes de la cabine (absentes du prototype : pendant la descente on voyait défiler la cage, un mur blanc)
  var carDoorMat=new THREE.MeshStandardMaterial({color:0x6A7099,roughness:.38,metalness:.85,envMapIntensity:.6});
  var cdL=box(.04,2.4,.82,carDoorMat,1.4,1.2,-.41,car),cdR=box(.04,2.4,.82,carDoorMat,1.4,1.2,.41,car);
  box(.08,.6,3.2,carWall,1.44,2.7,0,car);        // linteau au-dessus des portes
  box(.08,2.4,.4,carWall,1.44,1.2,-1.4,car);box(.08,2.4,.4,carWall,1.44,1.2,1.4,car); // montants

  /* ---------- textures dessinées (enseignes, cadres, écrans) en sRGB ; ombres ---------- */
  scene.traverse(function(o){
    if(o.material){[].concat(o.material).forEach(function(m){if(m.map&&m.map.isCanvasTexture&&m.map.colorSpace!==THREE.SRGBColorSpace){m.map.colorSpace=THREE.SRGBColorSpace;m.map.needsUpdate=true}})}
    if(!o.isMesh)return;
    var m=[].concat(o.material)[0],emissive=m.isMeshBasicMaterial;
    o.castShadow=!emissive&&!m.transparent&&!o.userData.noShadow;
    o.receiveShadow=!emissive;
  });
  if(scene.background&&scene.background.isCanvasTexture)scene.background.colorSpace=THREE.SRGBColorSpace;

  /* ---------- size ---------- */
  var aspect=1;
  var baseFov=55,lookDrop=0,zAim=.45;
  var post=null;
  function resize(){
    var w=innerWidth,h=innerHeight;renderer.setSize(w,h,false);if(post)post.setSize(w,h);camera.aspect=w/h;aspect=w/h;camera.updateProjectionMatrix();layout();
    // Écran en portrait : champ de vision plus large (sinon l'objet est coupé) et regard un peu plus bas,
    // pour que l'objet se place au-dessus du panneau de texte.
    var pk=clamp((1-aspect)/.55,0,1);baseFov=lerp(55,76,pk);lookDrop=lerp(0,.85,pk);zAim=lerp(.45,.85,pk);
  }
  addEventListener('resize',resize);resize();
  post=makeComposer(renderer,scene,camera,TIER);post.setSize(innerWidth,innerHeight);
  // Mode photo (path tracing à l'arrêt) : ordinateurs seulement ; ?photo=0 pour le couper, ?photo=1 pour le forcer.
  var photoFlag=new URLSearchParams(location.search).get('photo');
  var photo=(photoFlag==='1'||(photoFlag!=='0'&&TIER==='high'))?makePhoto(renderer,scene,camera):null;
  var stillT=0,animT=0,lastT=0;
  addEventListener('resize',function(){if(photo)photo.stop();stillT=0});

  /* ---------- loop ---------- */
  var smoothP=0,lx=0,ly=0,barEl=$('#bar'),lab=$('#lab'),hint=$('#hint'),fovNow=55,lift=$('#lift'),liftNum=$('#liftNum'),liftName=$('#liftName'),liftArr=$('#liftArr');
  function sg(f,a,b){return clamp((f-a)/(b-a),0,1)}
  function sm(x){return x*x*(3-2*x)}
  function lerp(a,b,t){return a+(b-a)*t}
  $('#top').addEventListener('click',function(){scrollTo({top:0,behavior:reduce?'auto':'smooth'})});
  /* ---------- mode 360° ---------- */
  var m360=false,t360=0,k360=0,p3x=11.5,p3z=0,mvF=0,mvS=0,yaw=-Math.PI/2,yawS=-Math.PI/2,pit=0,pitS=0,drag=false,lastX=0,lastY=0,moved=0;
  var b360=$('#b360'),lb=$('#lb'),lbImg=$('#lbImg'),lbCap=$('#lbCap'),lbList=[],lbI=0,ray=new THREE.Raycaster(),q360=new THREE.Quaternion(),eul=new THREE.Euler(0,0,0,'YXZ'),qTmp=new THREE.Quaternion();
  function enter360(k){
    m360=true;k360=k;var oz=floors[k].oz;p3x=RX;p3z=0;yaw=yawS=Math.atan2(-(14-RX),-oz*.45);pit=pitS=0;mvF=mvS=0;
    document.body.classList.add('v360');document.documentElement.style.overflow='hidden';b360.classList.remove('show');
  }
  function exit360(){m360=false;document.body.classList.remove('v360');document.documentElement.style.overflow='';closeLb()}
  var lbTitle='';
  function openLb(k,start){
    var l=images(STEPS[k],1600);if(!l.length)return;
    lbList=l;lbTitle=STEPS[k].title||'';lbI=Math.min(start||0,l.length-1);showLb();lb.classList.add('on');
  }
  function showLb(){
    lbImg.src=lbList[lbI];lbImg.alt=lbTitle+', visuel '+(lbI+1);
    lbCap.textContent=lbTitle+' · '+(lbI+1)+' / '+lbList.length;
    if(lbList.length>1){var nx=new Image();nx.src=lbList[(lbI+1)%lbList.length]} // précharge la suivante
  }
  function closeLb(){lb.classList.remove('on')}
  $('#lbX').addEventListener('click',closeLb);
  $('#lbPrev').addEventListener('click',function(){lbI=(lbI+lbList.length-1)%lbList.length;showLb()});
  $('#lbNext').addEventListener('click',function(){lbI=(lbI+1)%lbList.length;showLb()});
  lb.addEventListener('click',function(e){if(e.target===lb)closeLb()});
  b360.addEventListener('click',function(){enter360(Math.round(clamp(smoothP*(N-1),0,N-1)))});
  b360.textContent='◎ Explorer en 360°';
  canvas.addEventListener('pointerdown',function(e){if(!m360)return;drag=true;moved=0;lastX=e.clientX;lastY=e.clientY;try{canvas.setPointerCapture(e.pointerId)}catch(_){}});
  canvas.addEventListener('pointermove',function(e){
    if(!m360||!drag)return;var dx=e.clientX-lastX,dy=e.clientY-lastY;lastX=e.clientX;lastY=e.clientY;moved+=Math.abs(dx)+Math.abs(dy);
    yaw+=dx*.0055;pit=clamp(pit+dy*.0042,-1.15,1.15);
  });
  canvas.addEventListener('pointerup',function(e){
    if(!m360||!drag)return;drag=false;
    if(moved<6){
      var r=canvas.getBoundingClientRect();ray.setFromCamera(new THREE.Vector2(((e.clientX-r.left)/r.width)*2-1,-((e.clientY-r.top)/r.height)*2+1),camera);
      var hit=pickFrame(e,k360);
      if(hit)openLb(k360,hit.userData.ix);
    }
  });
  addEventListener('keydown',function(e){
    if(lb.classList.contains('on')){if(e.key==='Escape')closeLb();if(e.key==='ArrowRight')$('#lbNext').click();if(e.key==='ArrowLeft')$('#lbPrev').click();return}
    if(!m360)return;
    if(e.key==='Escape')exit360();
    if(e.key==='ArrowLeft')yaw+=.12;if(e.key==='ArrowRight')yaw-=.12;
    var kk=e.key.toLowerCase();
    if(kk==='arrowup'||kk==='w'||kk==='z')mvF=1;if(kk==='arrowdown'||kk==='s')mvF=-1;
    if(kk==='a'||kk==='q')mvS=-1;if(kk==='d')mvS=1;
  });
  addEventListener('keyup',function(e){var kk=e.key.toLowerCase();
    if(['arrowup','w','z','arrowdown','s'].indexOf(kk)>-1)mvF=0;if(['a','q','d'].indexOf(kk)>-1)mvS=0});
  canvas.addEventListener('wheel',function(e){if(m360){e.preventDefault();p3x=clamp(p3x+(-Math.sin(yaw))*(-e.deltaY*.01),3.2,20.4);p3z=clamp(p3z+(-Math.cos(yaw))*(-e.deltaY*.01),-5,5)}},{passive:false});
  /* clic sur un cadre : aussi hors 360°, quand on est arrêté dans une salle */
  function pickFrame(e,k){
    var r=canvas.getBoundingClientRect();ray.setFromCamera(new THREE.Vector2(((e.clientX-r.left)/r.width)*2-1,-((e.clientY-r.top)/r.height)*2+1),camera);
    var hit=ray.intersectObjects(framePlanes.filter(function(pl){return pl.userData.k===k}),false);
    return hit.length?hit[0].object:null;
  }
  function stoppedAt(){var u=smoothP*(N-1),k=Math.round(clamp(u,0,N-1));return Math.abs(u-k)<.035?k:-1}
  var downX=0,downY=0;
  canvas.addEventListener('pointerdown',function(e){downX=e.clientX;downY=e.clientY});
  canvas.addEventListener('click',function(e){
    if(m360||Math.abs(e.clientX-downX)+Math.abs(e.clientY-downY)>6)return;
    var k=stoppedAt();if(k<0)return;
    var hit=pickFrame(e,k);if(hit)openLb(k,hit.userData.ix);
  });
  canvas.addEventListener('pointermove',function(e){
    if(m360||e.pointerType!=='mouse')return;
    var k=stoppedAt(),hit=k>=0&&images(STEPS[k],1600).length?pickFrame(e,k):null;
    canvas.style.cursor=hit?'pointer':'';
  });
  var walkEl=document.createElement('div');walkEl.className='walk';walkEl.id='walk';
  walkEl.innerHTML='<button type="button" data-d="1" aria-label="Avancer">▲</button><button type="button" data-d="-1" aria-label="Reculer">▼</button>';
  $('#hud').appendChild(walkEl);
  Array.prototype.forEach.call(walkEl.querySelectorAll('button'),function(b){var d=+b.dataset.d;
    b.addEventListener('pointerdown',function(e){mvF=d;try{b.setPointerCapture(e.pointerId)}catch(_){}});
    ['pointerup','pointercancel','lostpointercapture'].forEach(function(n){b.addEventListener(n,function(){mvF=0})});});
  var x360=document.createElement('button');x360.type='button';x360.className='b360';x360.id='x360';x360.textContent='✕ Quitter la vue 360°';$('#hud').appendChild(x360);
  x360.addEventListener('click',exit360);
  function frame(t){
    var dt=Math.min(.1,Math.max(0,(t-lastT)/1000));lastT=t;
    var frozen=photo&&photo.state!=='off'; // photo en cours : scène et caméra figées
    if(!frozen)animT+=dt*1000;
    var tgt=clamp(scrollY/((N-1)*STEP),0,1);
    var prev=smoothP;smoothP=reduce?tgt:smoothP+(tgt-smoothP)*.08;
    var u=smoothP*(N-1),seg=Math.min(N-2,Math.floor(u)),f=u-seg;
    var walk=sm(sg(f,.12,.30)),close=sm(sg(f,.30,.40)),ride=sm(sg(f,.40,.78)),open=sm(sg(f,.78,.88)),fwd=sm(sg(f,.88,1));
    var doorAmt=f<.30?1:f<.40?1-close:f<.78?0:f<.88?open:1;
    var carFloor=f<.5?seg:seg+1;
    var carY=lerp((N-1-seg)*H,(N-2-seg)*H,ride);
    var camX=f<.5?lerp(RX,EX,walk):lerp(EX,RX,fwd);
    var shake=(f>.45&&f<.75)?Math.sin(t*.05)*.008:0;
    var camY=carY+1.6+shake;
    var fl=floors[carFloor],tgtZ=fl.oz*zAim;
    var w=f<.5?walk:(f<.78?1:1-fwd);
    var nx=hasPointer?px:Math.sin(animT*.0004)*.3,ny=hasPointer?py:Math.cos(animT*.0005)*.2;
    if(reduce){nx=0;ny=0}
    if(!frozen){lx+=(nx-lx)*.05;ly+=(ny-ly)*.05}
    camera.position.set(camX,camY,0);
    var tx=lerp(14,camX+10,w),ty=lerp((N-1-carFloor)*H+1.7-lookDrop,camY,w),tz=lerp(tgtZ,0,w);
    camera.lookAt(tx,ty+ly*1.4,tz+lx*3.2);
    t360+=((m360?1:0)-t360)*.09;
    if(t360>.002){
      if(m360){var fx=-Math.sin(yaw),fz=-Math.cos(yaw),rx=Math.cos(yaw),rz=-Math.sin(yaw),sp=.09;
        p3x=clamp(p3x+(fx*mvF+rx*mvS)*sp,3.2,20.4);p3z=clamp(p3z+(fz*mvF+rz*mvS)*sp,-5,5)}
      yawS+=(yaw-yawS)*.18;pitS+=(pit-pitS)*.18;
      eul.set(pitS,yawS,0);q360.setFromEuler(eul);
      var gy=(N-1-k360)*H+1.6;
      camera.position.set(lerp(camera.position.x,p3x,t360),lerp(camera.position.y,gy,t360),lerp(camera.position.z,p3z,t360));
      camera.quaternion.slerp(q360,t360);
    }
    var tf=baseFov+Math.min(10,Math.abs(smoothP-prev)*700);fovNow+=(tf-fovNow)*.1;
    if(Math.abs(camera.fov-fovNow)>.01){camera.fov=fovNow;camera.updateProjectionMatrix()}
    car.position.y=carY;
    cdL.position.z=-(.41+doorAmt*.8);cdR.position.z=.41+doorAmt*.8;

    var camF=camY/H,p={x:lx,y:ly,sc:0,aspect:aspect};
    floors.forEach(function(r,i){
      var fi=N-1-i,near=Math.abs(fi-camF)<1.7;r.g.visible=near;
      if(r.wall&&!r.loaded&&Math.abs(fi-camF)<2.6){r.loaded=true;r.wall.forEach(function(u,ix){var im=new Image();im.onload=function(){r.frames[ix].userData.setImage(im)};im.src=u})}
      if(!near)return;
      var amt=(i===carFloor)?doorAmt:0;
      r.dL.position.z=-(.5+amt*1.0);r.dR.position.z=.5+amt*1.0;
      if(Math.abs(fi-camF)<1.1)r.api.update(reduce?0:animT,p);
    });
    // panneaux de texte : calculés pour TOUS les étages (avant, un panneau quitté trop vite restait affiché)
    els.forEach(function(el,i){
      var d=u-i,o;
      if(d>=0)o=1-sg(d,.05,.17);else o=sg(d,-.12,-.02);
      el.style.opacity=o;el.style.visibility=o<.01?'hidden':'visible';
      el.style.transform='translateY('+((1-o)*26)+'px)';
    });
    // elevator display
    var lo=sm(sg(f,.28,.4))*(1-sm(sg(f,.8,.92)));
    lift.style.opacity=lo;
    var shown=Math.round(lerp(seg,seg+1,ride));
    liftNum.textContent=floorLabel(shown);
    liftName.textContent=STEPS[shown].title||STEPS[shown].label||'';
    liftArr.textContent='▼';

    barEl.style.transform='scaleX('+smoothP+')';
    var nearK=Math.round(clamp(u,0,N-1));
    lab.textContent=('0'+(nearK+1)).slice(-2)+' / '+('0'+N).slice(-2);
    dotBtns.forEach(function(b,i){b.classList.toggle('on',i===nearK)});
    hint.style.opacity=scrollY>40?0:1;
    var nearK2=Math.round(clamp(u,0,N-1));
    b360.classList.toggle('show',!m360&&Math.abs(u-nearK2)<.035&&scrollY>=0);
    x360.classList.toggle('show',m360&&!lb.classList.contains('on'));
    walkEl.classList.toggle('show',m360&&!lb.classList.contains('on'));
    // soleil et projecteur : placés sur l'étage le plus proche de la caméra
    var lfi=m360?N-1-k360:Math.round(clamp(camera.position.y/H,0,N-1)),fy=lfi*H,lf=floors[N-1-lfi];
    sun.target.position.set(12,fy+1,0);sun.position.set(12+16,fy+11,-7);
    spot.target.position.set(14,fy+1.6,lf.oz);spot.position.set(12.6,fy+4.3,lf.oz*.6);
    sun.target.updateMatrixWorld();spot.target.updateMatrixWorld();
    post.render();
    if(photo){
      // immobile = plus de scroll, arrêté dans une salle (ou en 360° sans bouger), galerie fermée
      var still=Math.abs(tgt-smoothP)<1e-4&&!lb.classList.contains('on')&&
        (m360?(!drag&&!mvF&&!mvS&&t360>.998&&Math.abs(yaw-yawS)<1e-3&&Math.abs(pit-pitS)<1e-3):Math.abs(u-Math.round(u))<.002);
      if(still){stillT+=dt}else{stillT=0;if(photo.state!=='off')photo.stop()}
      if(stillT>.8&&photo.state==='off'){
        var keepG=floors[m360?k360:Math.round(clamp(u,0,N-1))].g;
        photo.start(function(o){return o===keepG||o.userData.sky});
      }
      photo.render();
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();
