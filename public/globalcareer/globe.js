/* Globe de GlobalCareer : le vol enchaîne les villes tout seul quand l'onglet est visible */
(()=>{const cv=document.getElementById('globeTrip');if(!cv)return;const $=s=>document.querySelector(s);
const CITIES={Berlin:[52.52,13.40],Tokyo:[35.68,139.69],Sydney:[-33.87,151.21],Toronto:[43.65,-79.38],Singapore:[1.35,103.82],Melbourne:[-37.81,144.96],Vancouver:[49.28,-123.12],Luxembourg:[49.61,6.13]};
const NAMES={fr:{Berlin:'Berlin',Tokyo:'Tokyo',Sydney:'Sydney',Toronto:'Toronto',Singapore:'Singapour'},en:{Berlin:'Berlin',Tokyo:'Tokyo',Sydney:'Sydney',Toronto:'Toronto',Singapore:'Singapore'}};
const rad=d=>d*Math.PI/180;
function hav(a,b){const [la1,lo1]=a.map(rad),[la2,lo2]=b.map(rad);const h=Math.sin((la2-la1)/2)**2+Math.cos(la1)*Math.cos(la2)*Math.sin((lo2-lo1)/2)**2;return 2*6371*Math.asin(Math.sqrt(h))}
function v3(lat,lon){const la=rad(lat),lo=rad(lon);return [Math.cos(la)*Math.cos(lo),Math.cos(la)*Math.sin(lo),Math.sin(la)]}
function slerp(a,b,t){const d=Math.min(1,Math.max(-1,a[0]*b[0]+a[1]*b[1]+a[2]*b[2])),om=Math.acos(d),s=Math.sin(om)||1;return a.map((x,i)=>(Math.sin((1-t)*om)*x+Math.sin(t*om)*b[i])/s)}
const tex=new Image();tex.src='img/earth.webp';let texData=null,TW=0,TH=0;
tex.onload=()=>{const c=document.createElement('canvas');c.width=TW=tex.width;c.height=TH=tex.height;const x=c.getContext('2d');x.drawImage(tex,0,0);texData=x.getImageData(0,0,TW,TH).data};
function makeGlobe(cv,size){cv.width=cv.height=size;const ctx=cv.getContext('2d'),img=ctx.createImageData(size,size),R=size*0.46,c=size/2;
  // vue : centre (lat0, lon0)
  return function draw(lat0,lon0,arcs,plane){
    if(texData){const sl=Math.sin(rad(lat0)),cl=Math.cos(rad(lat0)),d=img.data;
      for(let y=0;y<size;y++){const yy=(c-y)/R;for(let x=0;x<size;x++){const xx=(x-c)/R,r2=xx*xx+yy*yy,i=(y*size+x)*4;
        if(r2>1){d[i+3]=0;continue}const z=Math.sqrt(1-r2);
        // rotation inverse : point écran -> lat/lon
        const Y=yy*cl+z*sl, Z=-yy*sl+z*cl; const lat=Math.asin(Y), lon=Math.atan2(xx,Z)+rad(lon0);
        let u=((lon/Math.PI+1)/2)%1;if(u<0)u+=1;const v=(0.5-lat/Math.PI);const ti=((Math.min(TH-1,v*TH|0))*TW+(u*TW|0))*4;
        const shade=0.35+0.65*Math.max(0,z*0.9+xx*-0.15+yy*0.25);
        d[i]=texData[ti]*shade;d[i+1]=texData[ti+1]*shade;d[i+2]=Math.min(255,texData[ti+2]*shade+8);d[i+3]=255}}
      ctx.putImageData(img,0,0)}else{ctx.clearRect(0,0,size,size);ctx.fillStyle='#16233f';ctx.beginPath();ctx.arc(c,c,R,0,7);ctx.fill()}
    // halo
    const g=ctx.createRadialGradient(c,c,R*0.92,c,c,R*1.08);g.addColorStop(0,'rgba(93,139,255,0)');g.addColorStop(.5,'rgba(93,139,255,.35)');g.addColorStop(1,'rgba(93,139,255,0)');ctx.fillStyle=g;ctx.beginPath();ctx.arc(c,c,R*1.08,0,7);ctx.fill();
    const P=(p)=>{const sl=Math.sin(rad(lat0)),cl=Math.cos(rad(lat0)),lo=rad(lon0);// monde -> écran
      const x0=p[0]*Math.cos(-lo)-p[1]*Math.sin(-lo),y0=p[0]*Math.sin(-lo)+p[1]*Math.cos(-lo),z0=p[2];// tourner lon
      const X=y0, Zf=x0*cl+z0*sl, Y=-x0*sl+z0*cl;return [c+X*R,c-Y*R,Zf]};
    ctx.lineCap='round';
    for(const a of arcs){const A=v3(...a.from),B=v3(...a.to),n=64,end=Math.max(0,Math.min(1,a.t??1));ctx.beginPath();let pen=false;
      for(let k=0;k<=n*end;k++){const tt=k/n;let p=slerp(A,B,tt);const lift=1+0.12*Math.sin(Math.PI*tt);p=p.map(x=>x*lift);const [sx,sy,sz]=P(p);
        if(sz<-0.05){pen=false;continue}if(!pen){ctx.moveTo(sx,sy);pen=true}else ctx.lineTo(sx,sy)}
      ctx.strokeStyle=a.dim?'rgba(240,212,175,.35)':'rgba(240,212,175,.95)';ctx.lineWidth=a.dim?1.2:2.4;ctx.shadowColor='#f0d4af';ctx.shadowBlur=a.dim?0:10;ctx.stroke();ctx.shadowBlur=0}
    for(const [k,ll] of Object.entries(CITIES)){const [sx,sy,sz]=P(v3(...ll));if(sz<0)continue;ctx.fillStyle='#f0d4af';ctx.beginPath();ctx.arc(sx,sy,size*0.008,0,7);ctx.fill()}
    if(plane){const A=v3(...plane.from),B=v3(...plane.to),tt=plane.t;let p=slerp(A,B,tt),q=slerp(A,B,Math.min(1,tt+0.02));const l1=1+0.12*Math.sin(Math.PI*tt),l2=1+0.12*Math.sin(Math.PI*Math.min(1,tt+.02));
      const [x1,y1,z1]=P(p.map(x=>x*l1)),[x2,y2]=P(q.map(x=>x*l2));if(z1>-0.05){const ang=Math.atan2(y2-y1,x2-x1);ctx.save();ctx.translate(x1,y1);ctx.rotate(ang);const s=size*0.03;
        ctx.fillStyle='#fff';ctx.beginPath();ctx.moveTo(s,0);ctx.lineTo(-s*.6,s*.18);ctx.lineTo(-s*.6,-s*.18);ctx.closePath();ctx.fill();
        ctx.beginPath();ctx.moveTo(s*.1,0);ctx.lineTo(-s*.25,s*.75);ctx.lineTo(-s*.4,s*.75);ctx.lineTo(-s*.15,0);ctx.lineTo(-s*.4,-s*.75);ctx.lineTo(-s*.25,-s*.75);ctx.closePath();ctx.fill();ctx.restore()}}
  }}
const draw=makeGlobe(cv,Math.round(Math.min(480,Math.max(300,innerWidth*.3))));
const LEGS=[['Berlin','Tokyo'],['Tokyo','Sydney'],['Sydney','Toronto'],['Toronto','Singapore']],MS=5200;
let t0=0,last=0,key='';
function frame(now){requestAnimationFrame(frame);if(!cv.offsetParent||now-last<33)return;last=now;t0=t0||now;
  const still=document.body.classList.contains('still'),u=still?.5:((now-t0)/MS)%LEGS.length,k=Math.floor(u),x=u-k,f=still?.5:Math.min(1,x/.86),e=f<.5?2*f*f:1-Math.pow(-2*f+2,2)/2,[a,b]=LEGS[k];
  const m=slerp(v3(...CITIES[a]),v3(...CITIES[b]),e),arcs=LEGS.slice(0,k).map(([p,q])=>({from:CITIES[p],to:CITIES[q],dim:true}));arcs.push({from:CITIES[a],to:CITIES[b],t:e});
  draw(Math.asin(m[2])*180/Math.PI*.7,Math.atan2(m[1],m[0])*180/Math.PI,arcs,{from:CITIES[a],to:CITIES[b],t:Math.min(.999,e)});
  const lang=document.documentElement.lang==='fr'?'fr':'en',K=k+lang;if(K!==key){key=K;$('#route').textContent=`${NAMES[lang][a]} → ${NAMES[lang][b]}`;$('#km').textContent=(Math.round(hav(CITIES[a],CITIES[b])/10)*10).toLocaleString(lang==='fr'?'fr-FR':'en-GB')+' km'}}
requestAnimationFrame(frame)})();
