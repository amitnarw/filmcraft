import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { TexturePass } from 'three/addons/postprocessing/TexturePass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';

const W = 540, H = 960, FPS = 30;
window.__test = { ready: false, error: null };

try {
  const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(1); renderer.setSize(W, H);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.9;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  document.body.appendChild(renderer.domElement);

  const gl = renderer.getContext();
  const dbg = gl.getExtension('WEBGL_debug_renderer_info');
  window.__test.gpu = dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x070b12);
  scene.fog = new THREE.FogExp2(0x0b1420, 0.045);
  const camera = new THREE.PerspectiveCamera(34, W / H, 0.1, 60);
  camera.position.set(1.2, 1.6, 4.2);

  // PMREM environment built from a tiny procedural scene (no HDR fetch)
  const envScene = new THREE.Scene();
  envScene.background = new THREE.Color(0x0a1422);
  const s1 = new THREE.Mesh(new THREE.SphereGeometry(20, 16, 8), new THREE.MeshBasicMaterial({ color: 0x102a44, side: THREE.BackSide }));
  envScene.add(s1);
  const l1 = new THREE.Mesh(new THREE.BoxGeometry(4, 0.2, 4), new THREE.MeshBasicMaterial({ color: new THREE.Color(8, 4.5, 2) }));
  l1.position.set(3, 4, 2); envScene.add(l1);
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(envScene, 0.04).texture;
  scene.environmentIntensity = 0.55;
  pmrem.dispose();

  // Set: wet-ish tiled floor + boxes + emissive lamps + a moving object
  const floorMat = new THREE.MeshStandardMaterial({ color: 0x1a2028, roughness: 0.28, metalness: 0.0, envMapIntensity: 1.1 });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), floorMat);
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const warm = new THREE.MeshStandardMaterial({ color: 0x7a5a3a, roughness: 0.6 });
  const cool = new THREE.MeshStandardMaterial({ color: 0xb8c4d4, roughness: 0.35, metalness: 0.7 });
  const rng = (() => { let s = 123456789; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); })();
  for (let i = 0; i < 26; i++) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(0.35 + rng() * 0.6, 0.3 + rng() * 1.8, 0.35 + rng() * 0.6), rng() > 0.5 ? warm : cool);
    m.position.set((rng() - 0.5) * 5.5, m.geometry.parameters.height / 2, (rng() - 0.5) * 5.5 - 1.5);
    m.rotation.y = rng() * 3; m.castShadow = true; m.receiveShadow = true; scene.add(m);
  }
  const mover = new THREE.Mesh(new THREE.TorusKnotGeometry(0.22, 0.07, 96, 12), new THREE.MeshStandardMaterial({ color: 0xd8a35a, roughness: 0.25, metalness: 0.9 }));
  mover.castShadow = true; scene.add(mover);
  const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.09, 20, 12), new THREE.MeshBasicMaterial({ color: new THREE.Color(12, 6.2, 2.2) }));
  lamp.position.set(-1.3, 1.9, 0.6); scene.add(lamp);

  const key = new THREE.SpotLight(0xffb060, 110, 14, 0.7, 0.8, 2);
  key.position.set(-1.3, 1.9, 0.6); key.target.position.set(0.2, 0.7, -0.8); scene.add(key, key.target);
  key.castShadow = true; key.shadow.mapSize.set(1024, 1024); key.shadow.bias = -0.0004; key.shadow.normalBias = 0.03;
  const rim = new THREE.DirectionalLight(0x8fb8ff, 1.8); rim.position.set(3, 4, -2); scene.add(rim);
  const fill = new THREE.PointLight(0x2a5a8a, 8, 8, 2); fill.position.set(2, 1.2, 2); scene.add(fill);

  // ---- HDR composer: linear scene -> GTAO(Default composite) -> Bokeh, NO OutputPass
  const hdr = new EffectComposer(renderer);
  hdr.renderToScreen = false;
  hdr.addPass(new RenderPass(scene, camera));
  const gtao = new GTAOPass(scene, camera, W, H);
  gtao.output = GTAOPass.OUTPUT.Default;
  gtao.blendIntensity = 0.8;
  gtao.updateGtaoMaterial({ radius: 0.45, distanceExponent: 1.4, thickness: 1.0, scale: 1.0, samples: 16, distanceFallOff: 1.0, screenSpaceRadius: false });
  gtao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 4, radiusExponent: 1.0, rings: 2, samples: 16 });
  hdr.addPass(gtao);
  const bokeh = new BokehPass(scene, camera, { focus: 4.2, aperture: 0.015, maxblur: 0.014 });
  hdr.addPass(bokeh);

  // ---- linear HDR accumulation target + additive quad
  const accumRT = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, depthBuffer: false });
  accumRT.texture.minFilter = THREE.LinearFilter; accumRT.texture.magFilter = THREE.LinearFilter; accumRT.texture.generateMipmaps = false;
  const accumMat = new THREE.ShaderMaterial({
    uniforms: { tSrc: { value: null }, uWeight: { value: 1 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`,
    fragmentShader: `uniform sampler2D tSrc; uniform float uWeight; varying vec2 vUv; void main(){ gl_FragColor = vec4(texture2D(tSrc, vUv).rgb * uWeight, 1.0); }`,
    blending: THREE.AdditiveBlending, transparent: true, depthTest: false, depthWrite: false, toneMapped: false,
  });
  const accumQuad = new FullScreenQuad(accumMat);

  // ---- Display composer: accumulated HDR -> bloom -> ACES+sRGB -> grade/grain
  const disp = new EffectComposer(renderer);
  disp.addPass(new TexturePass(accumRT.texture));
  const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.35, 0.55, 0.95);
  disp.addPass(bloom);
  disp.addPass(new OutputPass());
  const grade = new ShaderPass({
    uniforms: { tDiffuse: { value: null }, uSeed: { value: 0 }, uRes: { value: new THREE.Vector2(W, H) } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `
      uniform sampler2D tDiffuse; uniform float uSeed; uniform vec2 uRes; varying vec2 vUv;
      float hash(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
      void main(){
        vec3 c = texture2D(tDiffuse, vUv).rgb;
        c = (c - 0.4) * 1.06 + 0.405;
        c += vec3(-0.004, 0.002, 0.010) * (1.0 - smoothstep(0.0, 0.4, dot(c, vec3(0.2126,0.7152,0.0722))));
        vec2 q = (vUv - 0.5) * vec2(1.06, 1.0);
        c *= mix(1.0, 0.7, smoothstep(0.3, 0.8, length(q)));
        float g = hash(vUv * uRes + uSeed) - 0.5;
        c += g * 0.035;
        gl_FragColor = vec4(clamp(c, 0.0, 1.0), 1.0);
      }`,
  });
  disp.addPass(grade);

  function halton(i, b) { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; }
  function setTime(t) {
    mover.position.set(Math.cos(t * 2.2) * 0.9, 0.95 + Math.sin(t * 3.1) * 0.2, -0.3 + Math.sin(t * 2.2) * 0.45);
    mover.rotation.set(t * 1.7, t * 2.3, 0);
    camera.position.set(1.2 + Math.sin(t * 0.8) * 0.35, 1.6 + Math.sin(t) * 0.05, 4.2 - t * 0.25);
    camera.lookAt(0.05, 0.85, -0.8);
    camera.updateMatrixWorld();
  }
  function renderAccum(f, N = 3) {
    setTime(f / FPS);
    renderer.setRenderTarget(accumRT);
    renderer.setClearColor(0x000000, 0);
    renderer.clear(true, false, false);
    for (let k = 0; k < N; k++) {
      const u = N === 1 ? 0.5 : (k + 0.5) / N;
      setTime((f + (u - 0.5) * 0.5) / FPS); // 180-degree shutter, 1/60 s at 30 fps
      camera.setViewOffset(W, H, halton(k + 1, 2) - 0.5, halton(k + 1, 3) - 0.5, W, H);
      hdr.render(1 / FPS);
      accumMat.uniforms.tSrc.value = hdr.readBuffer.texture;
      accumMat.uniforms.uWeight.value = 1 / N;
      renderer.autoClear = false;
      renderer.setRenderTarget(accumRT);
      accumQuad.render(renderer);
      renderer.autoClear = true;
    }
    camera.clearViewOffset();
    grade.uniforms.uSeed.value = f * 17 + 3;
    disp.render(1 / FPS);
  }
  // warm-up / compile; first call compiles GTAO/DOF/bloom/output materials
  renderAccum(0, 3);
  renderAccum(12, 3);
  renderer.setRenderTarget(null);
  window.__test.ready = true;
  window.__test.renderAccum = renderAccum;
} catch (e) {
  window.__test.error = String(e && e.stack || e);
  console.error(e);
}
