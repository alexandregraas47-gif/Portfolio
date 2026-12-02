import * as THREE from 'three';
import { EXRLoader } from 'three/addons/loaders/EXRLoader.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

/* Rendu réaliste : éclairage HDRI (photos 360° de vrais lieux, CC0), matières PBR texturées,
   ombres douces, occlusion ambiante et halo des lumières. Deux niveaux de qualité. */

/** 'high' : ordinateur ; 'low' : téléphone / petite machine. Forçable avec ?q=low ou ?q=high. */
export function qualityTier() {
  const q = new URLSearchParams(location.search).get('q');
  if (q === 'low' || q === 'high') return q;
  const mobile = matchMedia('(pointer: coarse)').matches || /Android|iPhone|iPad|iPod/i.test(navigator.userAgent);
  const weak = (navigator.hardwareConcurrency || 8) <= 4 || (navigator.deviceMemory || 8) <= 4;
  return mobile || weak ? 'low' : 'high';
}

// Seuls les HDRI utilisés sont empaquetés (chargés à la demande, ~150-250 Ko chacun).
const hdris = {
  studio: () => import('@pmndrs/assets/hdri/studio.exr.js'),
  sky: () => import('@pmndrs/assets/hdri/sky.exr.js'),
};
export async function loadHDR(name) {
  const mod = await hdris[name]();
  const t = await new EXRLoader().loadAsync(mod.default);
  t.mapping = THREE.EquirectangularReflectionMapping;
  return t;
}

/* ---------- matières ---------- */
export function makeMaterials(renderer, tier) {
  const base = import.meta.env.BASE_URL + 'tex/';
  const loader = new THREE.TextureLoader();
  const aniso = Math.min(tier === 'high' ? 8 : 4, renderer.capabilities.getMaxAnisotropy());
  const cache = {};
  function tex(name, color, rx, ry) {
    const k = name + rx + 'x' + ry;
    if (cache[k]) return cache[k];
    const t = loader.load(base + name + '.webp');
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(rx, ry);
    t.anisotropy = aniso;
    if (color) t.colorSpace = THREE.SRGBColorSpace;
    return (cache[k] = t);
  }
  return {
    /** Béton ciré, légèrement vernis (reflets doux). */
    concrete(rx = 5, ry = 3) {
      return new THREE.MeshPhysicalMaterial({
        color: 0xc9c6d2, map: tex('concrete_albedo', true, rx, ry),
        roughnessMap: tex('concrete_rough', false, rx, ry), roughness: 0.75,
        normalMap: tex('concrete_normal', false, rx, ry), normalScale: new THREE.Vector2(0.35, 0.35),
        clearcoat: 0.35, clearcoatRoughness: 0.28, envMapIntensity: 0.8,
      });
    },
    /** Enduit mat, teinté. */
    plaster(color, rx = 4, ry = 1.5) {
      return new THREE.MeshStandardMaterial({
        color, roughnessMap: tex('plaster_rough', false, rx, ry), roughness: 1,
        normalMap: tex('plaster_normal', false, rx, ry), normalScale: new THREE.Vector2(0.18, 0.18), envMapIntensity: 0.6,
      });
    },
    marble(rx = 1, ry = 1) {
      return new THREE.MeshPhysicalMaterial({
        color: 0xffffff, map: tex('marble_albedo', true, rx, ry), roughnessMap: tex('marble_rough', false, rx, ry), roughness: 1,
        clearcoat: 0.6, clearcoatRoughness: 0.12, envMapIntensity: 1,
      });
    },
    oak(rx = 1, ry = 1) {
      return new THREE.MeshPhysicalMaterial({
        color: 0xffffff, map: tex('oak_albedo', true, rx, ry), roughnessMap: tex('oak_rough', false, rx, ry), roughness: 1,
        normalMap: tex('oak_normal', false, rx, ry), normalScale: new THREE.Vector2(0.4, 0.4),
        clearcoat: 0.25, clearcoatRoughness: 0.3, envMapIntensity: 0.9,
      });
    },
    /** Acier brossé (portes, encadrements). */
    steel(color = 0xb8bcc8, rough = 0.32) {
      return new THREE.MeshStandardMaterial({ color, metalness: 1, roughness: rough, envMapIntensity: 1 });
    },
    /** Aluminium anodisé sombre (menuiseries, cadres). */
    anodized(color = 0x1b1e2e) {
      return new THREE.MeshStandardMaterial({ color, metalness: 0.8, roughness: 0.35, envMapIntensity: 1 });
    },
    /** Vitrage : quasi transparent, mais reflète l'environnement. */
    glass() {
      return new THREE.MeshPhysicalMaterial({
        color: 0xdfe8ff, metalness: 0, roughness: 0.04, transparent: true, opacity: 0.12,
        envMapIntensity: 1.2, side: THREE.DoubleSide, depthWrite: false,
      });
    },
  };
}

/* ---------- post-traitement ---------- */
export function makeComposer(renderer, scene, camera, tier) {
  const size = renderer.getDrawingBufferSize(new THREE.Vector2());
  const rt = new THREE.WebGLRenderTarget(size.x, size.y, { type: THREE.HalfFloatType, samples: tier === 'high' ? 4 : 0 });
  const composer = new EffectComposer(renderer, rt);
  composer.addPass(new RenderPass(scene, camera));
  const flags = new URLSearchParams(location.search); // diagnostic : ?ao=0 / ?bloom=0
  let gtao = null;
  if (tier === 'high' && flags.get('ao') !== '0') {
    gtao = new GTAOPass(scene, camera, size.x, size.y);
    gtao.blendIntensity = 0.85;
    gtao.updateGtaoMaterial({ radius: 0.6, distanceExponent: 1.5, thickness: 1, scale: 1 });
    composer.addPass(gtao);
  }
  // halo uniquement sur ce qui est très lumineux (dalles du plafond, néons)
  const bloom = new UnrealBloomPass(new THREE.Vector2(size.x, size.y), 0.14, 0.2, 6);
  if (flags.get('bloom') !== '0') composer.addPass(bloom);
  composer.addPass(new OutputPass()); // tone mapping + sRGB
  return {
    composer,
    setSize(w, h) { composer.setPixelRatio(renderer.getPixelRatio()); composer.setSize(w, h); },
    render() { composer.render(); },
  };
}
