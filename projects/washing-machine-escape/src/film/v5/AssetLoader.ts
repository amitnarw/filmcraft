/**
 * AssetLoader.ts — Film 001 v5 asset loading cache for Remotion.
 *
 * Every asset URL goes through Remotion `staticFile()` so files under
 * `projects/washing-machine-escape/public/assets/...` resolve for the Studio,
 * reviewed scene renders and stills alike (outside Remotion `staticFile`
 * falls back to a root-relative `/assets/...` URL, used by the standalone
 * lighting proof page).
 *
 * `useAssetPreload()` wraps Remotion `delayRender()` / `continueRender()` so
 * no frame is captured before glTFs, textures and baked HDRs have finished
 * loading. Loaded objects are cached per URL for the lifetime of the page;
 * cache entries are shared between SetV5 and LightingV5.
 */
import { useCallback, useEffect, useRef, useState } from 'react';
import { cancelRender, continueRender, delayRender, staticFile } from 'remotion';
import * as THREE from 'three';
import { GLTFLoader, type GLTF } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { RGBELoader } from 'three/examples/jsm/loaders/RGBELoader.js';

/** Resolve a path relative to `public/` with Remotion's base-path-safe helper. */
export function assetUrl(rel: string): string {
  const clean = rel.replace(/^\/+/, '');
  try {
    return staticFile(clean);
  } catch {
    return `/${clean}`;
  }
}

/* ------------------------------------------------------------------ */
/* caches                                                              */
/* ------------------------------------------------------------------ */

const gltfPromises = new Map<string, Promise<GLTF>>();
const gltfResolved = new Map<string, GLTF>();
const texturePromises = new Map<string, Promise<THREE.Texture>>();
const textureResolved = new Map<string, THREE.Texture>();
const hdrPromises = new Map<string, Promise<THREE.DataTexture>>();
const hdrResolved = new Map<string, THREE.DataTexture>();
const jsonPromises = new Map<string, Promise<unknown>>();
const jsonResolved = new Map<string, unknown>();

/** Load (once) a glTF/GLB from `public/`. Returns the shared GLTF result. */
export function loadGLTF(rel: string): Promise<GLTF> {
  const key = rel;
  let p = gltfPromises.get(key);
  if (!p) {
    p = new GLTFLoader().loadAsync(assetUrl(rel)).then((gltf) => {
      gltfResolved.set(key, gltf);
      return gltf;
    });
    gltfPromises.set(key, p);
  }
  return p;
}

/** Synchronous access after preload has resolved. */
export function getLoadedGLTF(rel: string): GLTF {
  const g = gltfResolved.get(rel);
  if (!g) throw new Error(`AssetLoader: glTF not preloaded: ${rel}`);
  return g;
}

export type TextureKind = 'srgb' | 'linear';

/** Load (once) a JPG/PNG texture from `public/`. */
export function loadTexture(rel: string, kind: TextureKind): Promise<THREE.Texture> {
  const key = `${kind}:${rel}`;
  let p = texturePromises.get(key);
  if (!p) {
    p = new THREE.TextureLoader().loadAsync(assetUrl(rel)).then((tex) => {
      tex.colorSpace = kind === 'srgb' ? THREE.SRGBColorSpace : THREE.NoColorSpace;
      tex.wrapS = THREE.RepeatWrapping;
      tex.wrapT = THREE.RepeatWrapping;
      tex.anisotropy = 8;
      tex.needsUpdate = true;
      textureResolved.set(key, tex);
      return tex;
    });
    texturePromises.set(key, p);
  }
  return p;
}

export function getLoadedTexture(rel: string, kind: TextureKind): THREE.Texture {
  const t = textureResolved.get(`${kind}:${rel}`);
  if (!t) throw new Error(`AssetLoader: texture not preloaded: ${rel}`);
  return t;
}

/** Load (once) a Radiance `.hdr` file from `public/`. */
export function loadHDR(rel: string): Promise<THREE.DataTexture> {
  let p = hdrPromises.get(rel);
  if (!p) {
    p = new RGBELoader().loadAsync(assetUrl(rel)).then((tex) => {
      hdrResolved.set(rel, tex);
      return tex;
    });
    hdrPromises.set(rel, p);
  }
  return p;
}

export function getLoadedHDR(rel: string): THREE.DataTexture {
  const t = hdrResolved.get(rel);
  if (!t) throw new Error(`AssetLoader: HDR not preloaded: ${rel}`);
  return t;
}

/** Load (once) a JSON file from `public/`. */
export function loadJSON<T>(rel: string): Promise<T> {
  let p = jsonPromises.get(rel);
  if (!p) {
    p = fetch(assetUrl(rel)).then((res) => {
      if (!res.ok) throw new Error(`AssetLoader: ${rel} -> HTTP ${res.status}`);
      return res.json() as Promise<T>;
    });
    jsonPromises.set(rel, p);
    p.then((v) => jsonResolved.set(rel, v)).catch(() => undefined);
  }
  return p as Promise<T>;
}

export function getLoadedJSON<T>(rel: string): T {
  const v = jsonResolved.get(rel);
  if (v === undefined) throw new Error(`AssetLoader: JSON not preloaded: ${rel}`);
  return v as T;
}

/* ------------------------------------------------------------------ */
/* Remotion preload gate                                               */
/* ------------------------------------------------------------------ */

export interface PreloadGate {
  ready: boolean;
  /** Call ONCE after the loaded content has been committed and advanced into the GL canvas. */
  release: () => void;
}

/**
 * Blocks Remotion frame capture (`delayRender`) until `task()` resolves. The
 * returned `ready` flips to true once the loader promises settle; the caller
 * must then mount its content, force an R3F `advance()` (ThreeCanvas uses
 * `frameloop='never'`), and call `release()` so Remotion captures a drawn
 * frame. Errors call `cancelRender` so Remotion fails loudly instead of
 * hanging on a black or empty frame.
 */
export function useAssetPreload(task: () => Promise<unknown>, label: string): PreloadGate {
  const [handle] = useState(() => delayRender(label, { timeoutInMilliseconds: 600000 }));
  const [ready, setReady] = useState(false);
  const released = useRef(false);
  useEffect(() => {
    let alive = true;
    Promise.resolve()
      .then(task)
      .then(() => {
        if (alive) setReady(true);
      })
      .catch((err: unknown) => {
        cancelRender(err instanceof Error ? err : new Error(String(err)));
      });
    return () => {
      alive = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  const release = useCallback(() => {
    if (released.current) return;
    released.current = true;
    continueRender(handle);
  }, [handle]);
  return { ready, release };
}
