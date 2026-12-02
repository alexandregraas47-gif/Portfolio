import { NormalBlending } from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { WebGLPathTracer, DenoiseMaterial } from 'three-gpu-pathtracer';
import { ParallelMeshBVHWorker } from 'three-mesh-bvh/worker';

/* Mode « photo » : quand la caméra s'arrête, l'image est recalculée par path tracing
   (simulation physique de la lumière : rebonds, verre, ombres douces) et devient
   photo-réaliste en quelques secondes. Dès que ça bouge, on revient au rendu temps réel.

   Seul l'étage courant est envoyé au path tracer (les autres sont masqués le temps de
   préparer la scène), pour que la préparation reste rapide. */
export function makePhoto(renderer, scene, camera) {
  const pt = new WebGLPathTracer(renderer);
  let useWorker = true, failed = false;
  try { pt.setBVHWorker(new ParallelMeshBVHWorker()); } catch { useWorker = false; /* préparation sur le thread principal */ }
  pt.rasterizeScene = false; // l'image temps réel est déjà à l'écran : le path tracer se fond par-dessus
  pt.renderDelay = 0;
  pt.minSamples = 3;
  pt.fadeDuration = 900;
  pt.bounces = 5;
  pt.transmissiveBounces = 8;
  pt.filterGlossyFactor = 0.5;
  const qs = new URLSearchParams(location.search); // réglages de test : ?pttiles=4&ptscale=.5
  const tiles = Number(qs.get('pttiles')) || 2;
  pt.tiles.set(tiles, tiles);

  // Débruitage : fort tant qu'il y a peu de passes, puis de plus en plus léger.
  // (le matériau d'origine ne fait pas le tone mapping : on l'ajoute pour coller au rendu temps réel)
  const dn = new DenoiseMaterial();
  dn.fragmentShader = dn.fragmentShader.replace('gl_FragColor.a *= opacity;',
    '#if defined( TONE_MAPPING )\n gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );\n#endif\n gl_FragColor = linearToOutputTexel( gl_FragColor );\n gl_FragColor.a *= opacity;');
  dn.transparent = true; dn.blending = NormalBlending; dn.toneMapped = true;
  const dnQuad = new FullScreenQuad(dn);
  pt.renderToCanvasCallback = (target, r, quad) => {
    const n = pt.samples;
    dn.uniforms.map.value = target.texture;
    dn.uniforms.opacity.value = quad.material.opacity;
    dn.uniforms.sigma.value = Math.max(0.6, 5 * 6 / (n + 6));
    dn.uniforms.threshold.value = n > 200 ? 0.01 : 0.03;
    const ac = r.autoClear; r.autoClear = false; dnQuad.render(r); r.autoClear = ac;
  };

  let state = 'off'; // off | preparing | on
  let token = 0;

  return {
    get state() { return state; },
    get samples() { return state === 'on' ? pt.samples : 0; },
    /** Prépare la scène ; keep(objet) dit quels enfants directs de la scène garder (étage courant, ciel…). */
    async start(keep) {
      if (state !== 'off' || failed) return;
      state = 'preparing';
      const my = ++token;
      // la géométrie est collectée tout de suite (objets visibles seulement) : on masque le reste
      // le temps de l'appel, puis on rend la main ; la construction du BVH continue en arrière-plan
      const hidden = [];
      scene.children.forEach((o) => { if (o.visible && !o.isLight && o !== camera && !keep(o)) { o.visible = false; hidden.push(o); } });
      let job, sync = !useWorker;
      try {
        if (!sync) job = pt.setSceneAsync(scene, camera);
      } catch (e) { sync = true; }
      if (sync) {
        try { pt.setScene(scene, camera); } catch (e) { console.warn('Mode photo indisponible :', e); failed = true; }
      }
      hidden.forEach((o) => { o.visible = true; });
      if (failed) { state = 'off'; return; }
      if (!sync) {
        try { await job; } catch (e) {
          // worker indisponible : on retentera en préparation directe
          useWorker = false;
          if (my === token) state = 'off';
          return;
        }
      }
      if (my !== token) return; // annulé pendant la préparation
      pt.renderScale = Number(qs.get('ptscale')) || Math.min(1, 1.25 / renderer.getPixelRatio()); // ~ définition écran
      pt.updateCamera();
      pt.reset();
      state = 'on';
    },
    /** À appeler après le rendu temps réel de chaque image. */
    render() { if (state === 'on') pt.renderSample(); },
    stop() {
      token++;
      state = 'off';
    },
  };
}
