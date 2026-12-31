/**
 * Film 001 lighting proof — Three.js r178 (project node_modules), standalone prototype.
 *
 * Loads the Cycles-baked Radiance environment (PMREM / scene.environment), the
 * blockout GLB exported from Blender, and a directional sun with a shadow map.
 * Materials are overridden by Blender material name with MeshStandard/Physical
 * equivalents (glTF cannot carry Cycles procedural node trees); the floor uses
 * a small world-space tile shader matching the Cycles Brick grid (0.2167 m).
 *
 * This is ENV-IBL + SUN only: no baked lightmaps or probe-grid sampling yet.
 * Post stack mirrors the film's PostPipeline conventions where it matters for
 * comparison: ACES Filmic, bloom 0.35 / threshold 0.85 / radius 0.55, vignette
 * darkness 0.45 / offset 0.30; DoF and grain are skipped.
 *
 * Query params (all optional):
 *   cam=hero|closeup|wide_window|high_cheat
 *   exposure=<renderer.toneMappingExposure>   default 4.0 (ACES, calibrated)
 *   env=<scene.environmentIntensity>          default 0.45 (calibrated)
 *   sun=<directionalLight.intensity>          default 4.0 (matches Cycles sun strength)
 *   envrot=<degrees about Y>                  default -90 (equirect alignment)
 *   probes=1                                  apply L2 SH probe irradiance as a material emissive test
 *   dbg=1                                     print stats to document title
 */
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const WIDTH = 540;
const HEIGHT = 960;
const Q = new URLSearchParams(location.search);
const num = (k, d) => (Q.has(k) ? parseFloat(Q.get(k)) : d);

// Film camera.ts proof cameras (must match scripts/room_blockout.py PROOF_CAMERAS)
const CAMERAS = {
  hero: { pos: [0.28, 0.42, 1.05], target: [0.0, 0.58, 0.05], fov: 95 },
  closeup: { pos: [0.0, 0.6, 0.62], target: [0.0, 0.55, 0.0], fov: 71 },
  wide_window: { pos: [-0.55, 1.15, 2.85], target: [-0.55, 0.85, -0.4], fov: 66 },
  high_cheat: { pos: [0.0, 2.35, 1.05], target: [0.0, 0.35, -0.15], fov: 90 },
};
const camName = Q.get('cam') || 'hero';
const camSpec = CAMERAS[camName] || CAMERAS.hero;

// Lighting calibration (kept in sync with metadata + README)
const EXPOSURE = num('exposure', 4.0);
const ENV_INTENSITY = num('env', 0.45);
const SUN_INTENSITY = num('sun', 4.0);
const ENV_ROT_DEG = num('envrot', -90);
const SUN_TOWARD = new THREE.Vector3(-0.28, 0.788, -0.55).normalize();
const SUN_COLOR = [1.0, 0.96, 0.9];

/* ------------------------------------------------------------------ */
/* renderer / scene                                                    */
/* ------------------------------------------------------------------ */
const renderer = new THREE.WebGLRenderer({ antialias: false, alpha: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1);
renderer.setSize(WIDTH, HEIGHT, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = EXPOSURE;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x000000);
const camera = new THREE.PerspectiveCamera(camSpec.fov, WIDTH / HEIGHT, 0.05, 80);
camera.position.set(...camSpec.pos);
camera.lookAt(...camSpec.target);

const sun = new THREE.DirectionalLight(new THREE.Color().setRGB(...SUN_COLOR), SUN_INTENSITY);
sun.position.copy(SUN_TOWARD).multiplyScalar(9);
sun.target.position.set(0, 0.6, 0.2);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -6.5;
sun.shadow.camera.right = 6.5;
sun.shadow.camera.top = 6.5;
sun.shadow.camera.bottom = -6.5;
sun.shadow.camera.near = 0.5;
sun.shadow.camera.far = 30;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.02;
sun.shadow.radius = 2.5;
scene.add(sun);
scene.add(sun.target);

/* ------------------------------------------------------------------ */
/* sky backdrop behind the garden (stand-in for the Cycles Nishita sky) */
/* ------------------------------------------------------------------ */
if (Q.get('bgsky') !== '0') {
  const sc = document.createElement('canvas');
  sc.width = 32; sc.height = 256;
  const sctx = sc.getContext('2d');
  const g = sctx.createLinearGradient(0, 0, 0, 256);
  g.addColorStop(0.0, 'rgb(120,160,220)');
  g.addColorStop(0.42, 'rgb(160,195,232)');
  g.addColorStop(0.72, 'rgb(215,228,235)');
  g.addColorStop(1.0, 'rgb(242,240,232)');
  sctx.fillStyle = g; sctx.fillRect(0, 0, 32, 256);
  const skyTex = new THREE.CanvasTexture(sc);
  skyTex.colorSpace = THREE.SRGBColorSpace;
  const skyMesh = new THREE.Mesh(
    new THREE.PlaneGeometry(44, 28),
    new THREE.MeshBasicMaterial({ map: skyTex, color: new THREE.Color().setRGB(0.70 * num('skyk', 1.0), 0.74 * num('skyk', 1.0), 0.82 * num('skyk', 1.0)), depthWrite: true }),
  );
  skyMesh.position.set(-0.5, 8.0, -17.0);
  skyMesh.name = 'proof_sky_backdrop';
  scene.add(skyMesh);
}

/* ------------------------------------------------------------------ */
/* material library (names = Blender material names carried in GLB)    */
/* ------------------------------------------------------------------ */
const C = (hex) => new THREE.Color(hex);
const std = (hex, rough = 0.8, metal = 0, extra = {}) =>
  new THREE.MeshStandardMaterial({ color: C(hex), roughness: rough, metalness: metal, ...extra });

function floorTileMaterial() {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.62, metalness: 0.02 });
  m.onBeforeCompile = (shader) => {
    shader.vertexShader =
      'varying vec3 vFloorWPos;\n' +
      shader.vertexShader.replace(
        '#include <begin_vertex>',
        '#include <begin_vertex>\n  vFloorWPos = (modelMatrix * vec4(transformed, 1.0)).xyz;',
      );
    shader.fragmentShader =
      'varying vec3 vFloorWPos;\n' +
      shader.fragmentShader.replace(
        '#include <map_fragment>',
        `#include <map_fragment>
         {
           vec2 tp = vFloorWPos.xz / 0.2167;
           vec2 cell = floor(tp);
           vec2 f = fract(tp);
           float gw = 0.0115;
           float line = step(f.x, gw) + step(1.0 - gw, f.x) + step(f.y, gw) + step(1.0 - gw, f.y);
           line = clamp(line, 0.0, 1.0);
           float h = fract(sin(dot(cell, vec2(127.1, 311.7))) * 43758.5453);
           vec3 tile = mix(vec3(0.545, 0.456, 0.362), vec3(0.397, 0.328, 0.258), h);
           vec3 grout = vec3(0.036, 0.032, 0.027);
           diffuseColor.rgb = mix(tile, grout, line);
         }`,
      );
  };
  m.customProgramCacheKey = () => 'film001-floor-tiles-v1';
  return m;
}

function physical(hex, rough, metal, extra = {}) {
  return new THREE.MeshPhysicalMaterial({ color: C(hex), roughness: rough, metalness: metal, ...extra });
}

const MATS = {
  wall_paint_warm_white: std('#e8e0d2', 0.92),
  ceiling_off_white: std('#ddd5c4', 0.95),
  floor_tiles: floorTileMaterial(),
  baseboard_paint: std('#d8d0bf', 0.8),
  window_frame_paint: std('#e9e6dd', 0.5),
  glass_window: physical('#dfeaf0', 0.03, 0, { transparent: true, opacity: 0.10, depthWrite: false, clearcoat: 1, clearcoatRoughness: 0.03 }),
  curtain_sheer_cream: std('#ece2cc', 1.0, 0, { transparent: true, opacity: 0.42, side: THREE.DoubleSide, depthWrite: false }),
  enamel_washer_white: physical('#edf0f2', 0.26, 0.04, { clearcoat: 0.35, clearcoatRoughness: 0.22 }),
  enamel_dryer_grey: physical('#dde3e6', 0.28, 0.04, { clearcoat: 0.35, clearcoatRoughness: 0.22 }),
  washer_dark_panel: std('#22272c', 0.45, 0.25),
  black_plastic: std('#16181a', 0.62, 0.05),
  chrome_door_ring: std('#9aa1a8', 0.2, 1.0),
  brushed_steel: std('#b9bec2', 0.32, 1.0),
  chrome_faucet: std('#d9dde0', 0.12, 1.0),
  washer_door_glass: physical('#232d31', 0.07, 0.0, { clearcoat: 1.0, clearcoatRoughness: 0.05 }),
  rubber_dark: std('#1d1f21', 0.9),
  display_cyan_off_black: std('#0a1418', 0.25, 0, { emissive: C('#4fd8f0'), emissiveIntensity: 0.28 * EXPOSURE / 4.0 }),
  bulb_warm_emissive: std('#ffdfae', 0.3, 0, { emissive: C('#ffdfae'), emissiveIntensity: 1.2 }),
  shelf_wood: std('#a17a4a', 0.55),
  counter_wood: std('#b18a5a', 0.45),
  basin_dark_steel: std('#4d555c', 0.28, 0.85),
  towel_cream: std('#efe6d3', 0.95),
  towel_blue: std('#7d9bbd', 0.95),
  clock_face_cream: std('#efe8d6', 0.85),
  clock_rim_dark_steel: std('#30363c', 0.4, 0.6),
  picture_frame_wood: std('#5a4630', 0.6),
  picture_paper_cream: std('#efe5cf', 0.9),
  picture_amber_disc: std('#d9902c', 0.9),
  bottle_sage: std('#7a9e8f', 0.35),
  bottle_beige: std('#c9b48a', 0.35),
  bottle_blue: std('#5f7f9e', 0.35),
  bottle_grey: std('#a3a38f', 0.4),
  bottle_cap_dark: std('#2b3a34', 0.5),
  terracotta: std('#a85f3f', 0.85),
  pendant_shade_slate: std('#31404a', 0.45, 0.35),
  garden_lawn_grass: std('#56743c', 0.95),
  garden_gravel_path: std('#c0b394', 0.92),
  garden_hedge_foliage: std('#4a6a36', 0.9),
  garden_tree_bark: std('#5a452f', 0.9),
  garden_tree_canopy_a: std('#4f6f38', 0.9),
  garden_tree_canopy_b: std('#5c8042', 0.9),
  garden_fence_wood_a: std('#97846c', 0.9),
  garden_fence_wood_b: std('#a8967c', 0.9),
};

const NO_SHADOW_MATS = new Set(['glass_window', 'curtain_sheer_cream']);
const NO_CAST_MATS = new Set(['glass_window', 'curtain_sheer_cream']);

/* ------------------------------------------------------------------ */
/* optional: probe-grid irradiance demo (L2 SH)                        */
/* ------------------------------------------------------------------ */
function evalSH(sh, nx, ny, nz) {
  const b = [
    0.28209479177387814,
    0.4886025119029199 * ny, 0.4886025119029199 * nz, 0.4886025119029199 * nx,
    1.0925484305920792 * nx * ny, 1.0925484305920792 * ny * nz,
    0.31539156525252005 * (3 * nz * nz - 1),
    1.0925484305920792 * nx * nz,
    0.5462742152960396 * (nx * nx - ny * ny),
  ];
  const A = [Math.PI, 2 * Math.PI / 3, 2 * Math.PI / 3, 2 * Math.PI / 3, Math.PI / 4, Math.PI / 4, Math.PI / 4, Math.PI / 4, Math.PI / 4];
  const e = [0, 0, 0];
  for (let k = 0; k < 9; k++) for (let c = 0; c < 3; c++) e[c] += A[k] * sh[k][c] * b[k];
  return e;
}

function nearestProbe(payload, p) {
  const { x, y, z } = payload.grid;
  const near = (arr, v) => arr.reduce((best, a) => (Math.abs(a - v) < Math.abs(best - v) ? a : best), arr[0]);
  const px = near(x, p.x), py = near(y, p.y), pz = near(z, p.z);
  const ix = x.indexOf(px), iy = y.indexOf(py), iz = z.indexOf(pz);
  return payload.probes.find((q) => q.grid[0] === ix && q.grid[1] === iy && q.grid[2] === iz);
}

/* ------------------------------------------------------------------ */
/* optional: static-shell diffuse GI lightmaps (lm=1)                  */
/* ------------------------------------------------------------------ */
function setPlanarLightmapUv(mesh, role) {
  mesh.updateWorldMatrix(true, false);
  const g = mesh.geometry;
  const pos = g.attributes.position;
  const uv = new Float32Array(pos.count * 2);
  const v = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) {
    v.fromBufferAttribute(pos, i).applyMatrix4(mesh.matrixWorld);
    let u, t;
    if (role === 'floor' || role === 'ceiling') { u = (v.x + 1.5) / 3.0; t = (v.z + 0.6) / 3.8; }
    else if (role === 'wall_back') { u = (v.x + 1.5) / 3.0; t = v.y / 2.6; }
    else { u = (v.z + 0.6) / 3.8; t = v.y / 2.6; }
    uv[2 * i] = u; uv[2 * i + 1] = t;
  }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
}

async function applyLightmaps(gltfScene) {
  const lmdir = Q.get('lmdir') || '/out/lightmaps';
  const files = {
    floor: 'lm_floor.hdr', ceiling: 'lm_ceiling.hdr', wall_back: 'lm_back_wall.hdr',
    wall_left: 'lm_left_wall.hdr', wall_right: 'lm_right_wall.hdr',
  };
  const lmi = num('lmi', 1.0);       // lightMapIntensity
  const lme = num('lme', 0.12);      // envMapIntensity left on static shell (avoid double counting IBL)
  const loader = new RGBELoader();
  const textures = {};
  for (const [role, f] of Object.entries(files)) {
    const t = await loader.loadAsync(`${lmdir}/${f}`);
    t.minFilter = THREE.LinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = false;
    textures[role] = t;
  }
  gltfScene.updateMatrixWorld(true);
  gltfScene.traverse((o) => {
    if (!o.isMesh) return;
    const role = o.userData.film_role;
    if (!textures[role]) return;
    setPlanarLightmapUv(o, role);
    const name = o.material && o.material.name ? o.material.name : '';
    const m = name === 'floor_tiles' ? floorTileMaterial() : (MATS[name] || MATS.wall_paint_warm_white).clone();
    m.lightMap = textures[role];
    m.lightMapIntensity = lmi;
    if ('envMapIntensity' in m) m.envMapIntensity = lme;
    m.needsUpdate = true;
    o.material = m;
  });
  console.log('[lm] applied static-shell lightmaps', Object.keys(textures).join(','), 'lmi', lmi, 'lme', lme);
}

async function applyProbes(gltfScene) {
  // Demonstration of the SH probe grid on dynamic bodies: add irradiance-derived
  // emissive ambient (albedo * 0.18 * E(n)) to the washer body/front only so the
  // integration path is proven, kept weak so the still stays comparable.
  const payload = await (await fetch('/out/probes/probes_sh_l2.json')).json();
  gltfScene.traverse((o) => {
    if (!o.isMesh || o.userData.film_role !== 'washer_body' && o.userData.film_role !== 'washer_front') return;
    const box = new THREE.Box3().setFromObject(o);
    const c = box.getCenter(new THREE.Vector3());
    const probe = nearestProbe(payload, c);
    if (!probe) return;
    const e = evalSH(probe.sh, 0, 1, 0); // upward-facing ambient estimate
    const albedo = new THREE.Color('#edf0f2');
    const k = num('probek', 0.10);
    o.material = o.material.clone();
    o.material.emissive = new THREE.Color().setRGB(albedo.r * e[0] * k, albedo.g * e[1] * k, albedo.b * e[2] * k);
    o.material.emissiveIntensity = 1.0;
    console.log('[probe]', o.name, 'probe', probe.grid, 'E_up', e.map((v) => v.toFixed(2)));
  });
}

/* ------------------------------------------------------------------ */
/* post chain: RenderPass -> Bloom -> Vignette -> OutputPass (ACES)    */
/* ------------------------------------------------------------------ */
const composer = new EffectComposer(renderer);
composer.setSize(WIDTH, HEIGHT);
composer.addPass(new RenderPass(scene, camera));
composer.addPass(new UnrealBloomPass(new THREE.Vector2(WIDTH, HEIGHT), 0.35, 0.55, 0.85));
const vignettePass = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uDark: { value: 0.45 }, uOffset: { value: 0.30 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`,
  fragmentShader: `
    uniform sampler2D tDiffuse; uniform float uDark; uniform float uOffset; varying vec2 vUv;
    void main(){
      vec4 col = texture2D(tDiffuse, vUv);
      vec2 d = (vUv - 0.5) * vec2(0.5625, 1.0) * 2.0;
      float r = length(d);
      float v = 1.0 - uDark * smoothstep(uOffset, 1.25, r);
      gl_FragColor = vec4(col.rgb * v, col.a);
    }`,
});
composer.addPass(vignettePass);
composer.addPass(new OutputPass());

/* ------------------------------------------------------------------ */
/* load assets                                                         */
/* ------------------------------------------------------------------ */
async function main() {
  // PMREM environment
  const hdrUrl = '/out/env/env_equirect.hdr';
  const hdrTex = await new RGBELoader().loadAsync(hdrUrl);
  hdrTex.mapping = THREE.EquirectangularReflectionMapping;
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envRT = pmrem.fromEquirectangular(hdrTex).texture;
  scene.environment = envRT;
  scene.environmentIntensity = ENV_INTENSITY;
  scene.environmentRotation = new THREE.Euler(0, THREE.MathUtils.degToRad(ENV_ROT_DEG), 0);
  hdrTex.dispose();
  pmrem.dispose();

  // blockout GLB
  const gltf = await new GLTFLoader().loadAsync('/out/blockout.glb');
  gltf.scene.traverse((o) => {
    if (!o.isMesh) return;
    const name = o.material && o.material.name ? o.material.name : '';
    const m = MATS[name] || MATS.wall_paint_warm_white.clone();
    if (!MATS[name]) console.warn('[proof] unmapped material', name, o.name);
    o.material = m;
    o.castShadow = !NO_CAST_MATS.has(name);
    o.receiveShadow = !NO_SHADOW_MATS.has(name);
    o.frustumCulled = true;
  });
  scene.add(gltf.scene);
  if (Q.get('lm') === '1') await applyLightmaps(gltf.scene);
  if (Q.get('probes') === '1') await applyProbes(gltf.scene);

  // render twice so shadow map + PMREM compile settle before screenshot
  await renderer.compileAsync(scene, camera);
  composer.render();
  await new Promise((r) => requestAnimationFrame(r));
  composer.render();
  await new Promise((r) => requestAnimationFrame(r));

  window.__proofReady = true;
  document.title = `READY ${camName} exp=${EXPOSURE} env=${ENV_INTENSITY} sun=${SUN_INTENSITY}`;
}
main().catch((e) => {
  console.error(e);
  document.title = 'ERROR ' + (e && e.message ? e.message : e);
});
