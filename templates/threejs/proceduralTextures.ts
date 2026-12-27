/**
 * proceduralTextures.ts — seeded, deterministic CanvasTexture generators for Film 003 sets.
 *
 * Clean-room re-implementation of the *pattern* (seeded canvas PBR-ish maps) noted in the
 * tool review; no code from any reviewed package is copied. Film 003 needs (03 §3.5, §5 P0.2/P1.2):
 *   - hero paper: bill / ledger / permit (fibres, folds, ink rules, red stamp);
 *   - data hall: glossy painted rack panels, brushed metal, concrete/asphalt floor;
 *   - map desk: parchment map with graticule, routes, pins; wood desk;
 *   - meter: dial face with ticks, numerals, red danger arc, glassy sheen.
 *
 * Every generator returns THREE.CanvasTexture in one of three variants:
 *   - 'albedo'    : sRGB colour map, wrap per surface (repeat for tileable sets, clamp for sheets);
 *   - 'roughness' : linear data map (NoColorSpace), use as material.roughnessMap;
 *   - 'bump'      : linear data map (NoColorSpace), mid-grey = flat, use as bumpMap (or convert to normal).
 * `makePbrSet()` builds all three from the same seed so a material gets a matched set.
 *
 * Determinism: all randomness comes from mulberry32(seed); never Math.random / Date.
 * Requires a browser DOM canvas (Remotion Studio / renderer); dispose textures on scene teardown.
 */
import * as THREE from 'three';
import { mulberry32 } from './frameClock';

export type MapVariant = 'albedo' | 'roughness' | 'bump';
export type TextureWrapMode = 'repeat' | 'clamp';

export interface TextureOptions {
  /** Square size shorthand; width/height win if given. Default 1024. */
  size?: number;
  width?: number;
  height?: number;
  seed?: number;
  /** UV repeats; number or [u, v]. Default 1. */
  repeat?: number | readonly [number, number];
  /** Overrides the generator's default wrap. */
  wrap?: TextureWrapMode;
  /** Renderer max anisotropy (clamped 1..16 here). Default 8. */
  anisotropy?: number;
  /** Default 'albedo'. */
  variant?: MapVariant;
}

export type TextureGenerator = (opts?: TextureOptions) => THREE.CanvasTexture;

export interface PbrTextureSet {
  map: THREE.CanvasTexture;
  roughnessMap: THREE.CanvasTexture;
  bumpMap: THREE.CanvasTexture;
}

/** Build matched albedo + roughness + bump textures from one generator/seed. */
export function makePbrSet(generator: TextureGenerator, opts: TextureOptions = {}): PbrTextureSet {
  return {
    map: generator({ ...opts, variant: 'albedo' }),
    roughnessMap: generator({ ...opts, variant: 'roughness' }),
    bumpMap: generator({ ...opts, variant: 'bump' }),
  };
}

/* ------------------------------------------------------------------ */
/* shared helpers                                                      */
/* ------------------------------------------------------------------ */

interface CanvasCtx {
  canvas: HTMLCanvasElement;
  ctx: CanvasRenderingContext2D;
  w: number;
  h: number;
}

function begin(opts: TextureOptions): CanvasCtx {
  if (typeof document === 'undefined') {
    throw new Error('proceduralTextures: needs a DOM canvas (run inside Remotion Studio/render or a browser).');
  }
  const w = Math.max(4, Math.round(opts.width ?? opts.size ?? 1024));
  const h = Math.max(4, Math.round(opts.height ?? opts.size ?? 1024));
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('proceduralTextures: 2D canvas context unavailable');
  return { canvas, ctx, w, h };
}

const variantOf = (o: TextureOptions): MapVariant => o.variant ?? 'albedo';
const seedOf = (o: TextureOptions, fallback: number): number => (o.seed ?? fallback) >>> 0;

function finish(
  canvas: HTMLCanvasElement,
  variant: MapVariant,
  opts: TextureOptions,
  defaultWrap: TextureWrapMode,
  name: string,
): THREE.CanvasTexture {
  const tex = new THREE.CanvasTexture(canvas);
  const wrap = opts.wrap ?? defaultWrap;
  const mode = wrap === 'clamp' ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping;
  tex.wrapS = mode;
  tex.wrapT = mode;
  const rep = opts.repeat ?? 1;
  const [ru, rv] = typeof rep === 'number' ? [rep, rep] : rep;
  tex.repeat.set(ru, rv);
  tex.center.set(0.5, 0.5);
  tex.anisotropy = Math.max(1, Math.min(16, Math.round(opts.anisotropy ?? 8)));
  // Colour maps are authored in sRGB; roughness/bump are raw linear data.
  tex.colorSpace = variant === 'albedo' ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  tex.name = `${name}:${variant}`;
  tex.needsUpdate = true;
  return tex;
}

/** Monochrome helper for data maps: v in 0..255. */
const gray = (v: number, a = 1): string => {
  const c = Math.max(0, Math.min(255, Math.round(v)));
  return `rgba(${c},${c},${c},${a})`;
};
const rgba = (r: number, g: number, b: number, a = 1): string =>
  `rgba(${Math.round(r)},${Math.round(g)},${Math.round(b)},${a})`;

/** Simple bar helper used for print ink (works in all three variants). */
function fillBar(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, style: string): void {
  ctx.fillStyle = style;
  ctx.fillRect(x, y, Math.max(1, w), Math.max(1, h));
}

/* ------------------------------------------------------------------ */
/* 1. Paper / bill (hero macro: fibres, folds, ink lines, red stamp)   */
/* ------------------------------------------------------------------ */

export function paperBillTexture(opts: TextureOptions = {}): THREE.CanvasTexture {
  const { canvas, ctx, w, h } = begin(opts);
  const rng = mulberry32(seedOf(opts, 101));
  const v = variantOf(opts);
  const albedo = v === 'albedo';
  const bump = v === 'bump';
  ctx.lineCap = 'round';

  // Stock tone: warm cream paper / high-roughness map / flat bump mid-grey.
  if (albedo) {
    const g = ctx.createLinearGradient(0, 0, w * 0.3, h);
    g.addColorStop(0, '#f4eddc');
    g.addColorStop(0.55, '#ece3cd');
    g.addColorStop(1, '#e3d8be');
    ctx.fillStyle = g;
  } else {
    ctx.fillStyle = bump ? '#808080' : '#e2e2e2';
  }
  ctx.fillRect(0, 0, w, h);

  // Paper fibres: mostly horizontal, a few cross-grain, low alpha.
  const fibres = Math.round((900 * w * h) / (1024 * 1024));
  ctx.lineWidth = 1;
  for (let i = 0; i < fibres; i++) {
    const x = rng() * w;
    const y = rng() * h;
    const len = 3 + rng() * 18;
    const ang = rng() < 0.25 ? Math.PI / 2 + (rng() - 0.5) * 0.7 : (rng() - 0.5) * 1.0;
    const a = 0.035 + rng() * 0.07;
    const light = rng() < 0.5;
    ctx.strokeStyle = albedo
      ? light
        ? rgba(255, 250, 235, a * 1.7)
        : rgba(96, 78, 50, a)
      : bump
        ? gray(light ? 255 : 0, a)
        : gray(light ? 255 : 70, a);
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x + Math.cos(ang) * len, y + Math.sin(ang) * len);
    ctx.stroke();
  }

  // Bill folds: two horizontal thirds + one vertical half, with highlight/shadow pair.
  const crease = (vertical: boolean, at: number, s: number): void => {
    const draw = (off: number, width: number, style: string): void => {
      ctx.strokeStyle = style;
      ctx.lineWidth = Math.max(1, width);
      ctx.beginPath();
      if (vertical) {
        ctx.moveTo(at + off, 0);
        ctx.lineTo(at + off, h);
      } else {
        ctx.moveTo(0, at + off);
        ctx.lineTo(w, at + off);
      }
      ctx.stroke();
    };
    if (albedo) {
      draw(0, w * 0.004, rgba(70, 52, 30, 0.11 * s));
      draw(w * 0.0016, w * 0.0014, rgba(255, 252, 242, 0.38 * s));
    } else if (bump) {
      draw(0, w * 0.004, rgba(0, 0, 0, 0.5 * s));
      draw(w * 0.0018, w * 0.0016, rgba(255, 255, 255, 0.4 * s));
    } else {
      draw(0, w * 0.003, rgba(255, 255, 255, 0.35 * s)); // crease is slightly rougher
    }
  };
  crease(false, h * 0.335, 1.0);
  crease(false, h * 0.665, 0.9);
  crease(true, w * 0.5, 0.75);

  // Print ink: dark navy on albedo, slightly smoother (darker) on roughness, raised on bump.
  ctx.lineCap = 'butt';
  const ink = albedo ? rgba(36, 45, 58, 0.86) : bump ? rgba(104, 104, 104, 0.65) : rgba(184, 184, 184, 0.85);
  const soft = albedo ? rgba(36, 45, 58, 0.42) : ink;
  const red = albedo ? rgba(184, 56, 48, 0.9) : bump ? rgba(112, 112, 112, 0.65) : rgba(190, 190, 190, 0.85);
  const X = (u: number): number => u * w;
  const Y = (u: number): number => u * h;
  const rule = (x1: number, y1: number, x2: number, y2: number, lw: number, style = ink): void => {
    ctx.strokeStyle = style;
    ctx.lineWidth = Math.max(1, lw);
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();
  };

  rule(X(0.07), Y(0.068), X(0.93), Y(0.068), w * 0.005);
  rule(X(0.07), Y(0.074), X(0.93), Y(0.074), w * 0.0016, soft);
  // Brand / header block (top-left) and invoice meta (top-right).
  fillBar(ctx, X(0.07), Y(0.095), X(0.2), Y(0.02), ink);
  fillBar(ctx, X(0.07), Y(0.122), X(0.14), Y(0.007), soft);
  fillBar(ctx, X(0.07), Y(0.14), X(0.09), Y(0.007), soft);
  for (let i = 0; i < 3; i++) fillBar(ctx, X(0.72 - i * 0.02), Y(0.098 + i * 0.019), X(0.21), Y(0.007), soft);
  // Amount-due box (outlined, with red total bar).
  ctx.strokeStyle = ink;
  ctx.lineWidth = Math.max(1, w * 0.0022);
  ctx.strokeRect(X(0.67), Y(0.168), X(0.26), Y(0.08));
  fillBar(ctx, X(0.695), Y(0.188), X(0.1), Y(0.008), soft);
  fillBar(ctx, X(0.695), Y(0.21), X(0.19), Y(0.02), red);
  // Line-item rows: left description bar, dotted leaders, right amount bar.
  for (let i = 0; i < 9; i++) {
    const y = Y(0.3 + i * 0.034);
    fillBar(ctx, X(0.07), y, X(0.15 + rng() * 0.12), Y(0.007), soft);
    ctx.fillStyle = soft;
    for (let x = X(0.45); x < X(0.83); x += X(0.012)) ctx.fillRect(x, y + Y(0.002), Math.max(1, X(0.004)), Math.max(1, Y(0.004)));
    const aw = X(0.055 + rng() * 0.045);
    fillBar(ctx, X(0.93) - aw, y, aw, Y(0.007), ink);
    if (i === 6) rule(X(0.07), y + Y(0.017), X(0.93), y + Y(0.017), w * 0.0018, red);
  }
  // Microtext block (fine print, three rows of tiny dashes).
  for (let r = 0; r < 3; r++) {
    let x = X(0.07);
    const y = Y(0.655 + r * 0.013);
    while (x < X(0.93)) {
      const seg = X(0.006 + rng() * 0.02);
      fillBar(ctx, x, y, Math.min(seg, X(0.93) - x), Y(0.0045), soft);
      x += seg + X(0.004);
    }
  }
  // Red "past due" stamp, rotated ellipse + two bars, upper right.
  ctx.save();
  ctx.translate(X(0.795), Y(0.405));
  ctx.rotate(-0.22);
  ctx.strokeStyle = red;
  ctx.lineWidth = Math.max(1.5, w * 0.0038);
  ctx.beginPath();
  ctx.ellipse(0, 0, X(0.095), Y(0.043), 0, 0, Math.PI * 2);
  ctx.stroke();
  ctx.lineWidth = Math.max(1, w * 0.002);
  ctx.beginPath();
  ctx.ellipse(0, 0, X(0.083), Y(0.034), 0, 0, Math.PI * 2);
  ctx.stroke();
  fillBar(ctx, -X(0.055), -Y(0.012), X(0.11), Y(0.009), red);
  fillBar(ctx, -X(0.04), Y(0.004), X(0.08), Y(0.006), red);
  ctx.restore();
  // Tear-off perforation near the bottom edge.
  rule(X(0.07), Y(0.93), X(0.93), Y(0.93), w * 0.0016, soft);

  return finish(canvas, v, opts, 'clamp', 'paperBill');
}

/* ------------------------------------------------------------------ */
/* 2. Glossy painted metal (data-hall rack doors / panels)             */
/* ------------------------------------------------------------------ */

export function glossyPaintedMetalTexture(opts: TextureOptions = {}): THREE.CanvasTexture {
  const { canvas, ctx, w, h } = begin(opts);
  const rng = mulberry32(seedOf(opts, 202));
  const v = variantOf(opts);
  const albedo = v === 'albedo';
  const bump = v === 'bump';
  ctx.lineCap = 'butt';

  // Paint coat (graphite-blue rack paint) / gloss map / orange-peel bump base.
  if (albedo) {
    const g = ctx.createLinearGradient(0, 0, w, h);
    g.addColorStop(0, '#3d4552');
    g.addColorStop(0.45, '#333a45');
    g.addColorStop(1, '#282e37');
    ctx.fillStyle = g;
  } else {
    ctx.fillStyle = bump ? '#808080' : '#3c3c3c'; // low roughness = glossy enamel
  }
  ctx.fillRect(0, 0, w, h);

  // Orange-peel mottling + broad sheen.
  for (let i = 0; i < 380; i++) {
    const x = rng() * w;
    const y = rng() * h;
    const r = (0.006 + rng() * 0.018) * w;
    const a = 0.02 + rng() * 0.035;
    ctx.fillStyle = albedo ? (rng() < 0.5 ? rgba(255, 255, 255, a) : rgba(0, 0, 10, a * 1.2)) : bump ? gray(rng() < 0.5 ? 150 : 108, a * 3) : gray(rng() < 0.5 ? 96 : 44, a * 2);
    ctx.beginPath();
    ctx.ellipse(x, y, r, r * (0.6 + rng() * 0.8), 0, 0, Math.PI * 2);
    ctx.fill();
  }

  // Panel grid: 2 columns x 3 rows doors with bevelled seams.
  const cols = 2;
  const rows = 3;
  const cw = w / cols;
  const rh = h / rows;
  for (let c = 0; c <= cols; c++) {
    const x = Math.min(w - 2, Math.max(0, c * cw - w * 0.004));
    ctx.fillStyle = albedo ? rgba(8, 10, 14, 0.75) : bump ? rgba(40, 40, 40, 0.9) : rgba(170, 170, 170, 0.85);
    ctx.fillRect(x, 0, w * 0.008, h);
    ctx.fillStyle = albedo ? rgba(190, 205, 225, 0.14) : bump ? rgba(190, 190, 190, 0.35) : rgba(110, 110, 110, 0.35);
    ctx.fillRect(x + w * 0.008, 0, w * 0.0025, h);
  }
  for (let r = 0; r <= rows; r++) {
    const y = Math.min(h - 2, Math.max(0, r * rh - h * 0.004));
    ctx.fillStyle = albedo ? rgba(8, 10, 14, 0.75) : bump ? rgba(40, 40, 40, 0.9) : rgba(170, 170, 170, 0.85);
    ctx.fillRect(0, y, w, h * 0.007);
    ctx.fillStyle = albedo ? rgba(190, 205, 225, 0.13) : bump ? rgba(190, 190, 190, 0.35) : rgba(110, 110, 110, 0.35);
    ctx.fillRect(0, y + h * 0.007, w, h * 0.002);
  }

  // Per-door hardware: corner screws, vent slots, status LED bar, label plate.
  for (let c = 0; c < cols; c++) {
    for (let r = 0; r < rows; r++) {
      const x0 = c * cw;
      const y0 = r * rh;
      // Screws.
      for (const [sx, sy] of [
        [0.06, 0.07],
        [0.94, 0.07],
        [0.06, 0.93],
        [0.94, 0.93],
      ] as const) {
        const cx = x0 + sx * cw;
        const cy = y0 + sy * rh;
        const rad = w * 0.009;
        if (albedo) {
          const sg = ctx.createRadialGradient(cx - rad * 0.3, cy - rad * 0.3, 0, cx, cy, rad);
          sg.addColorStop(0, '#b9c2cf');
          sg.addColorStop(1, '#4a525e');
          ctx.fillStyle = sg;
        } else {
          ctx.fillStyle = bump ? (rng() < 0.5 ? '#d8d8d8' : '#b0b0b0') : '#8c8c8c';
        }
        ctx.beginPath();
        ctx.arc(cx, cy, rad, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = albedo ? 'rgba(0,0,0,0.55)' : bump ? 'rgba(20,20,20,0.8)' : 'rgba(200,200,200,0.6)';
        ctx.lineWidth = Math.max(1, w * 0.002);
        ctx.stroke();
      }
      // Vent slots (lower half of each door): 2 columns x 6 rows.
      for (let vy = 0; vy < 6; vy++) {
        for (let vx = 0; vx < 2; vx++) {
          const px = x0 + (0.14 + vx * 0.40) * cw;
          const py = y0 + (0.56 + vy * 0.052) * rh;
          const pw = 0.32 * cw;
          const ph = 0.018 * rh;
          ctx.fillStyle = albedo ? rgba(4, 6, 9, 0.88) : bump ? rgba(25, 25, 25, 0.95) : rgba(200, 200, 200, 0.85);
          ctx.fillRect(px, py, pw, ph);
          ctx.fillStyle = albedo ? rgba(150, 170, 195, 0.16) : bump ? rgba(200, 200, 200, 0.4) : rgba(90, 90, 90, 0.4);
          ctx.fillRect(px, py + ph, pw, Math.max(1, ph * 0.28));
        }
      }
      // Status LED strip (albedo punched with cyan/green/amber; data maps keep a soft housing).
      const ledY = y0 + 0.2 * rh;
      const leds = 6;
      for (let i = 0; i < leds; i++) {
        const cx = x0 + (0.22 + i * 0.085) * cw;
        if (albedo) {
          const on = rng() > 0.3;
          const hue = i === 4 ? '#ffb340' : i === 2 ? '#4ade80' : '#35d6ff';
          ctx.fillStyle = 'rgba(6,8,12,0.9)';
          ctx.beginPath();
          ctx.arc(cx, ledY, w * 0.0085, 0, Math.PI * 2);
          ctx.fill();
          if (on) {
            ctx.fillStyle = hue;
            ctx.beginPath();
            ctx.arc(cx, ledY, w * 0.0052, 0, Math.PI * 2);
            ctx.fill();
          }
        } else {
          ctx.fillStyle = bump ? gray(170 + rng() * 50, 0.7) : gray(120, 0.5);
          ctx.beginPath();
          ctx.arc(cx, ledY, w * 0.008, 0, Math.PI * 2);
          ctx.fill();
        }
      }
      // Label / asset plate (top-left of each door).
      fillBar(ctx, x0 + 0.14 * cw, y0 + 0.27 * rh, 0.3 * cw, 0.035 * rh, albedo ? '#d9d4c4' : bump ? gray(150, 0.5) : gray(180, 0.8));
      fillBar(ctx, x0 + 0.16 * cw, y0 + 0.285 * rh, 0.18 * cw, 0.008 * rh, albedo ? 'rgba(30,36,44,0.85)' : bump ? gray(120, 0.5) : gray(120, 0.8));
      // Handle recess.
      ctx.strokeStyle = albedo ? 'rgba(10,12,16,0.8)' : bump ? rgba(30, 30, 30, 0.85) : rgba(170, 170, 170, 0.6);
      ctx.lineWidth = Math.max(1, w * 0.004);
      ctx.strokeRect(x0 + 0.83 * cw, y0 + 0.36 * rh, 0.035 * cw, 0.14 * rh);
    }
  }

  // Fine scratches (gloss variation).
  for (let i = 0; i < 70; i++) {
    const x = rng() * w;
    const y = rng() * h;
    const len = (0.02 + rng() * 0.12) * w;
    const ang = (rng() - 0.5) * 0.6;
    const a = 0.04 + rng() * 0.08;
    ctx.strokeStyle = albedo ? rgba(220, 230, 240, a * 0.6) : bump ? rgba(150, 150, 150, a) : rgba(200, 200, 200, a * 2.2);
    ctx.lineWidth = Math.max(1, w * 0.0008);
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x + Math.cos(ang) * len, y + Math.sin(ang) * len);
    ctx.stroke();
  }

  return finish(canvas, v, opts, 'repeat', 'glossyPaintedMetal');
}

/* ------------------------------------------------------------------ */
/* 3. Concrete / asphalt (floors, substation yards, walls)             */
/* ------------------------------------------------------------------ */

export function concreteAsphaltTexture(opts: TextureOptions = {}): THREE.CanvasTexture {
  const { canvas, ctx, w, h } = begin(opts);
  const rng = mulberry32(seedOf(opts, 303));
  const v = variantOf(opts);
  const albedo = v === 'albedo';
  const bump = v === 'bump';
  const n = Math.min(w, h);
  const area = (w * h) / (1024 * 1024);

  ctx.fillStyle = albedo ? '#6c6f71' : bump ? '#808080' : '#d6d6d6';
  ctx.fillRect(0, 0, w, h);

  // Large mottled patches (curing / wear).
  for (let i = 0; i < 110 * area; i++) {
    const x = rng() * w;
    const y = rng() * h;
    const r = (0.03 + rng() * 0.13) * n;
    const a = 0.03 + rng() * 0.06;
    const light = rng() < 0.5;
    ctx.fillStyle = albedo ? (light ? rgba(180, 184, 186, a) : rgba(28, 30, 32, a * 1.2)) : bump ? gray(light ? 148 : 108, a * 2) : gray(light ? 245 : 196, a * 2.2);
    ctx.beginPath();
    ctx.ellipse(x, y, r, r * (0.45 + rng() * 0.9), rng() * Math.PI, 0, Math.PI * 2);
    ctx.fill();
  }
  // Aggregate speckle.
  const pebbles = Math.round(3200 * area);
  for (let i = 0; i < pebbles; i++) {
    const x = rng() * w;
    const y = rng() * h;
    const r = (0.0009 + rng() * 0.0028) * n;
    const light = rng() < 0.5;
    const a = 0.12 + rng() * 0.3;
    ctx.fillStyle = albedo ? (light ? rgba(205, 203, 195, a) : rgba(26, 27, 28, a)) : bump ? gray(light ? 205 : 50, a) : gray(light ? 238 : 200, a * 0.9);
    ctx.beginPath();
    ctx.ellipse(x, y, r, r * (0.6 + rng() * 0.6), rng() * Math.PI, 0, Math.PI * 2);
    ctx.fill();
  }
  // Hairline cracks (random walks).
  ctx.lineCap = 'round';
  for (let c = 0; c < 6; c++) {
    let x = rng() * w;
    let y = rng() * h;
    let ang = rng() * Math.PI * 2;
    const steps = 18 + Math.floor(rng() * 22);
    ctx.strokeStyle = albedo ? rgba(20, 20, 22, 0.35) : bump ? rgba(0, 0, 0, 0.75) : rgba(70, 70, 70, 0.7);
    ctx.lineWidth = Math.max(1, n * (0.001 + rng() * 0.0015));
    ctx.beginPath();
    ctx.moveTo(x, y);
    for (let s = 0; s < steps; s++) {
      ang += (rng() - 0.5) * 0.9;
      x += Math.cos(ang) * n * 0.035;
      y += Math.sin(ang) * n * 0.035;
      ctx.lineTo(x, y);
    }
    ctx.stroke();
  }
  // Oil / water stains with soft radial falloff.
  for (let i = 0; i < 7; i++) {
    const x = rng() * w;
    const y = rng() * h;
    const r = (0.06 + rng() * 0.14) * n;
    const g = ctx.createRadialGradient(x, y, 0, x, y, r);
    const base = albedo ? '18,20,22' : bump ? '104,104,104' : '190,190,190';
    g.addColorStop(0, `rgba(${base},0.22)`);
    g.addColorStop(1, `rgba(${base},0)`);
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.ellipse(x, y, r, r * (0.6 + rng() * 0.6), rng() * Math.PI, 0, Math.PI * 2);
    ctx.fill();
  }
  // Control joint (expansion saw cut) every half tile.
  ctx.strokeStyle = albedo ? rgba(18, 19, 20, 0.55) : bump ? rgba(30, 30, 30, 0.9) : rgba(235, 235, 235, 0.9);
  ctx.lineWidth = Math.max(1, n * 0.004);
  ctx.beginPath();
  ctx.moveTo(0, h * 0.5);
  ctx.lineTo(w, h * 0.5);
  ctx.moveTo(w * 0.5, 0);
  ctx.lineTo(w * 0.5, h);
  ctx.stroke();

  return finish(canvas, v, opts, 'repeat', 'concreteAsphalt');
}

/* ------------------------------------------------------------------ */
/* 4. Wood (desk, table, kitchen counter, bill desk)                   */
/* ------------------------------------------------------------------ */

export function woodTexture(opts: TextureOptions = {}): THREE.CanvasTexture {
  const { canvas, ctx, w, h } = begin(opts);
  const rng = mulberry32(seedOf(opts, 404));
  const v = variantOf(opts);
  const albedo = v === 'albedo';
  const bump = v === 'bump';
  const planks = 4;
  const pw = w / planks;
  ctx.lineCap = 'round';

  for (let p = 0; p < planks; p++) {
    const x0 = p * pw;
    // Slight per-plank tone shift.
    const shift = (rng() - 0.5) * 26;
    if (albedo) {
      const base = ctx.createLinearGradient(x0, 0, x0 + pw, h);
      base.addColorStop(0, rgba(126 + shift, 86 + shift * 0.6, 50 + shift * 0.4));
      base.addColorStop(0.5, rgba(112 + shift, 74 + shift * 0.6, 42 + shift * 0.4));
      base.addColorStop(1, rgba(98 + shift, 62 + shift * 0.6, 34 + shift * 0.4));
      ctx.fillStyle = base;
    } else {
      ctx.fillStyle = bump ? gray(128 + shift * 0.4) : gray(184 + shift * 0.4);
    }
    ctx.fillRect(x0, 0, pw + 1, h);

    // Grain: wavy long strokes clipped to this plank.
    ctx.save();
    ctx.beginPath();
    ctx.rect(x0, 0, pw, h);
    ctx.clip();
    const lines = 62;
    for (let i = 0; i < lines; i++) {
      const gy = (i / lines) * h + (rng() - 0.5) * (h / lines);
      const amp = (0.002 + rng() * 0.012) * pw;
      const freq = 2 + rng() * 3.5;
      const phase = rng() * Math.PI * 2;
      const dark = rng() < 0.55;
      const a = 0.06 + rng() * 0.16;
      ctx.strokeStyle = albedo ? (dark ? rgba(48, 28, 12, a) : rgba(190, 140, 86, a * 0.6)) : bump ? gray(dark ? 40 : 215, a * 2.2) : gray(dark ? 232 : 132, a * 1.6);
      ctx.lineWidth = Math.max(1, (0.001 + rng() * 0.004) * pw);
      ctx.beginPath();
      for (let s = 0; s <= 32; s++) {
        const ty = s / 32;
        const yy = ty * h;
        const xx = x0 + pw * (0.5 + 0.46 * (ty * 2 - 1) * 0.15 + 0.42 * Math.sin(ty * freq * Math.PI + phase) * 0.1) + Math.sin(ty * Math.PI * freq + phase) * amp;
        if (s === 0) ctx.moveTo(xx, yy);
        else ctx.lineTo(xx, yy);
      }
      ctx.stroke();
    }
    // Knots: concentric ellipses.
    for (let k = 0; k < 1 + Math.floor(rng() * 2); k++) {
      const kx = x0 + pw * (0.25 + rng() * 0.5);
      const ky = h * (0.15 + rng() * 0.7);
      const kr = pw * (0.05 + rng() * 0.05);
      for (let ring = 0; ring < 5; ring++) {
        const rr = kr * (1 - ring * 0.17);
        ctx.strokeStyle = albedo ? rgba(46, 26, 10, 0.32 - ring * 0.035) : bump ? gray(50 + ring * 30, 0.6) : gray(230 - ring * 18, 0.7);
        ctx.lineWidth = Math.max(1, pw * 0.008);
        ctx.beginPath();
        ctx.ellipse(kx, ky, rr, rr * 0.55, 0.2 * k, 0, Math.PI * 2);
        ctx.stroke();
      }
      ctx.fillStyle = albedo ? rgba(40, 22, 9, 0.75) : bump ? gray(45, 0.9) : gray(235, 0.9);
      ctx.beginPath();
      ctx.ellipse(kx, ky, kr * 0.26, kr * 0.16, 0.2 * k, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();

    // Plank seam: dark gap + highlight bevel on the next board.
    ctx.fillStyle = albedo ? rgba(20, 11, 5, 0.8) : bump ? rgba(15, 15, 15, 0.95) : rgba(240, 240, 240, 0.9);
    ctx.fillRect(x0, 0, Math.max(2, w * 0.004), h);
    if (p < planks - 1) {
      ctx.fillStyle = albedo ? rgba(210, 165, 110, 0.14) : bump ? rgba(200, 200, 200, 0.35) : rgba(120, 120, 120, 0.4);
      ctx.fillRect(x0 + pw - w * 0.003, 0, Math.max(1, w * 0.002), h);
    }
  }

  return finish(canvas, v, opts, 'repeat', 'wood');
}

/* ------------------------------------------------------------------ */
/* 5. Brushed metal (aluminium bezels, meter rings, cable trays)       */
/* ------------------------------------------------------------------ */

export function brushedMetalTexture(opts: TextureOptions = {}): THREE.CanvasTexture {
  const { canvas, ctx, w, h } = begin(opts);
  const rng = mulberry32(seedOf(opts, 505));
  const v = variantOf(opts);
  const albedo = v === 'albedo';
  const bump = v === 'bump';

  // Brushed along U (horizontal streaks); rotate UVs on the mesh for vertical brushing.
  if (albedo) {
    const g = ctx.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, '#b3b9bf');
    g.addColorStop(0.35, '#9ea5ab');
    g.addColorStop(0.7, '#aab0b6');
    g.addColorStop(1, '#8e959b');
    ctx.fillStyle = g;
  } else {
    ctx.fillStyle = bump ? '#808080' : '#5c5c5c'; // semi-bright machined finish
  }
  ctx.fillRect(0, 0, w, h);

  // Broad tonal bands.
  for (let i = 0; i < 16; i++) {
    const y = rng() * h;
    const bh = (0.006 + rng() * 0.035) * h;
    const a = 0.025 + rng() * 0.05;
    ctx.fillStyle = albedo ? (rng() < 0.5 ? rgba(255, 255, 255, a) : rgba(30, 36, 42, a)) : bump ? gray(rng() < 0.5 ? 150 : 106, a * 2) : gray(rng() < 0.5 ? 110 : 52, a * 2.2);
    ctx.fillRect(0, y, w, bh);
  }
  // Fine brush streaks.
  const streaks = Math.round(1500 * (w * h) / (1024 * 1024));
  for (let i = 0; i < streaks; i++) {
    const y = rng() * h;
    const x = rng() * w;
    const len = w * (0.15 + rng() * 0.85);
    const light = rng() < 0.5;
    const a = 0.03 + rng() * 0.1;
    ctx.strokeStyle = albedo ? (light ? rgba(255, 255, 255, a) : rgba(30, 34, 38, a)) : bump ? gray(light ? 200 : 56, a * 1.5) : gray(light ? 96 : 52, a * 2);
    ctx.lineWidth = Math.max(1, (0.0006 + rng() * 0.0018) * h);
    ctx.beginPath();
    ctx.moveTo(x - len / 2, y);
    ctx.lineTo(x + len / 2, y + (rng() - 0.5) * h * 0.004);
    ctx.stroke();
  }
  // A few longer scratches across the grain.
  for (let i = 0; i < 10; i++) {
    const x = rng() * w;
    const y = rng() * h;
    const ang = (rng() - 0.5) * 0.5;
    const len = w * (0.05 + rng() * 0.2);
    ctx.strokeStyle = albedo ? rgba(255, 255, 255, 0.22) : bump ? rgba(230, 230, 230, 0.6) : rgba(150, 150, 150, 0.6);
    ctx.lineWidth = Math.max(1, w * 0.0012);
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x + Math.cos(ang) * len, y + Math.sin(ang) * len);
    ctx.stroke();
  }

  return finish(canvas, v, opts, 'repeat', 'brushedMetal');
}

/* ------------------------------------------------------------------ */
/* 6. Map / parchment sheet (PJM-style grid map on the desk)           */
/* ------------------------------------------------------------------ */

export function mapPaperTexture(opts: TextureOptions = {}): THREE.CanvasTexture {
  const { canvas, ctx, w, h } = begin(opts);
  const rng = mulberry32(seedOf(opts, 606));
  const v = variantOf(opts);
  const albedo = v === 'albedo';
  const bump = v === 'bump';
  const n = Math.min(w, h);

  if (albedo) {
    const g = ctx.createRadialGradient(w * 0.45, h * 0.4, n * 0.1, w * 0.5, h * 0.5, n * 0.85);
    g.addColorStop(0, '#efe4c8');
    g.addColorStop(0.65, '#e6d8b8');
    g.addColorStop(1, '#d4c29c');
    ctx.fillStyle = g;
  } else {
    ctx.fillStyle = bump ? '#808080' : '#dedede';
  }
  ctx.fillRect(0, 0, w, h);

  // Paper mottling.
  for (let i = 0; i < 160; i++) {
    const x = rng() * w;
    const y = rng() * h;
    const r = (0.02 + rng() * 0.09) * n;
    const a = 0.02 + rng() * 0.045;
    ctx.fillStyle = albedo ? (rng() < 0.5 ? rgba(120, 92, 54, a) : rgba(255, 248, 228, a * 1.4)) : bump ? gray(rng() < 0.5 ? 146 : 112, a * 2) : gray(rng() < 0.5 ? 236 : 204, a * 2);
    ctx.beginPath();
    ctx.ellipse(x, y, r, r * (0.5 + rng()), rng() * Math.PI, 0, Math.PI * 2);
    ctx.fill();
  }
  // Landmass blobs (muted sage / tan), layered with irregular edges.
  const land = albedo ? [rgba(168, 176, 132, 0.55), rgba(186, 163, 112, 0.5), rgba(150, 168, 128, 0.45)] : bump ? [gray(134, 0.5), gray(122, 0.5), gray(138, 0.5)] : [gray(226, 0.7), gray(218, 0.7), gray(230, 0.7)];
  for (let k = 0; k < 3; k++) {
    const cx = w * (0.28 + rng() * 0.44);
    const cy = h * (0.28 + rng() * 0.4);
    const steps = 26;
    const base = (0.11 + rng() * 0.1) * n;
    ctx.beginPath();
    for (let s = 0; s <= steps; s++) {
      const a = (s / steps) * Math.PI * 2;
      const wob = 0.72 + 0.28 * Math.sin(a * 3 + k) + (rng() - 0.5) * 0.22;
      const px = cx + Math.cos(a) * base * wob * 1.45;
      const py = cy + Math.sin(a) * base * wob * 0.95;
      if (s === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    }
    ctx.closePath();
    ctx.fillStyle = land[k];
    ctx.fill();
    ctx.strokeStyle = albedo ? rgba(86, 78, 56, 0.4) : bump ? rgba(90, 90, 90, 0.5) : rgba(150, 150, 150, 0.6);
    ctx.lineWidth = Math.max(1, w * 0.0016);
    ctx.stroke();
  }
  // Graticule (8 x 10 grid), thin and slightly faded.
  const grid = albedo ? rgba(64, 74, 88, 0.2) : gray(112, 0.5);
  ctx.strokeStyle = grid;
  ctx.lineWidth = Math.max(1, w * 0.0012);
  for (let i = 1; i < 8; i++) {
    ctx.beginPath();
    ctx.moveTo((i / 8) * w, 0);
    ctx.lineTo((i / 8) * w, h);
    ctx.stroke();
  }
  for (let j = 1; j < 10; j++) {
    ctx.beginPath();
    ctx.moveTo(0, (j / 10) * h);
    ctx.lineTo(w, (j / 10) * h);
    ctx.stroke();
  }
  // River (blue-grey wandering curve).
  ctx.strokeStyle = albedo ? rgba(74, 116, 148, 0.6) : gray(120, 0.5);
  ctx.lineWidth = Math.max(1, n * 0.0045);
  ctx.lineJoin = 'round';
  ctx.beginPath();
  let rx = w * 0.08;
  let ry = h * 0.3;
  ctx.moveTo(rx, ry);
  for (let s = 0; s < 16; s++) {
    rx += w * 0.053;
    ry += (rng() - 0.48) * h * 0.06;
    ctx.lineTo(rx, ry);
  }
  ctx.stroke();
  // Red route polyline with waypoint pins (substation nodes).
  const route: Array<[number, number]> = [];
  let px = w * 0.16;
  let py = h * 0.68;
  for (let s = 0; s < 6; s++) {
    route.push([px, py]);
    px += w * (0.085 + rng() * 0.06);
    py += (rng() - 0.52) * h * 0.11;
  }
  if (albedo) {
    ctx.strokeStyle = rgba(190, 62, 48, 0.88);
    ctx.lineWidth = Math.max(2, n * 0.0055);
    ctx.setLineDash([n * 0.022, n * 0.013]);
    ctx.beginPath();
    route.forEach(([x, y], i) => (i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y)));
    ctx.stroke();
    ctx.setLineDash([]);
    route.forEach(([x, y], i) => {
      ctx.fillStyle = i === route.length - 1 ? '#2f8f5b' : '#c8402f';
      ctx.beginPath();
      ctx.arc(x, y, n * 0.011, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = 'rgba(255,248,232,0.9)';
      ctx.lineWidth = Math.max(1, n * 0.003);
      ctx.stroke();
    });
  } else {
    ctx.strokeStyle = bump ? rgba(170, 170, 170, 0.6) : rgba(150, 150, 150, 0.7);
    ctx.lineWidth = Math.max(2, n * 0.005);
    ctx.beginPath();
    route.forEach(([x, y], i) => (i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y)));
    ctx.stroke();
    route.forEach(([x, y]) => {
      ctx.fillStyle = bump ? rgba(175, 175, 175, 0.7) : rgba(160, 160, 160, 0.8);
      ctx.beginPath();
      ctx.arc(x, y, n * 0.01, 0, Math.PI * 2);
      ctx.fill();
    });
  }
  // Compass rose (lower right).
  const ccx = w * 0.87;
  const ccy = h * 0.86;
  const cr = n * 0.045;
  const compass = albedo ? rgba(70, 62, 46, 0.55) : gray(110, 0.6);
  ctx.strokeStyle = compass;
  ctx.fillStyle = compass;
  ctx.lineWidth = Math.max(1, w * 0.002);
  ctx.beginPath();
  ctx.arc(ccx, ccy, cr, 0, Math.PI * 2);
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(ccx, ccy - cr * 1.25);
  ctx.lineTo(ccx + cr * 0.28, ccy + cr * 0.2);
  ctx.lineTo(ccx, ccy);
  ctx.lineTo(ccx - cr * 0.28, ccy + cr * 0.2);
  ctx.closePath();
  ctx.fill();
  // Fold creases: vertical thirds + horizontal half.
  const crease = (vertical: boolean, at: number, s: number): void => {
    const draw = (off: number, width: number, style: string): void => {
      ctx.strokeStyle = style;
      ctx.lineWidth = Math.max(1, width);
      ctx.beginPath();
      if (vertical) {
        ctx.moveTo(at + off, 0);
        ctx.lineTo(at + off, h);
      } else {
        ctx.moveTo(0, at + off);
        ctx.lineTo(w, at + off);
      }
      ctx.stroke();
    };
    if (albedo) {
      draw(0, w * 0.0045, rgba(74, 56, 32, 0.16 * s));
      draw(w * 0.0022, w * 0.0016, rgba(255, 250, 235, 0.4 * s));
    } else if (bump) {
      draw(0, w * 0.0045, rgba(0, 0, 0, 0.5 * s));
      draw(w * 0.0022, w * 0.0018, rgba(255, 255, 255, 0.4 * s));
    } else {
      draw(0, w * 0.0035, rgba(255, 255, 255, 0.35 * s));
    }
  };
  crease(true, w * 0.333, 0.9);
  crease(true, w * 0.667, 0.85);
  crease(false, h * 0.5, 0.95);

  return finish(canvas, v, opts, 'clamp', 'mapPaper');
}

/* ------------------------------------------------------------------ */
/* 7. Dial / meter face (electric meter, auction gauge)                */
/* ------------------------------------------------------------------ */

export function dialFaceTexture(opts: TextureOptions = {}): THREE.CanvasTexture {
  const { canvas, ctx, w, h } = begin(opts);
  const rng = mulberry32(seedOf(opts, 707));
  const v = variantOf(opts);
  const albedo = v === 'albedo';
  const bump = v === 'bump';
  const cx = w * 0.5;
  const cy = h * 0.5;
  const R = Math.min(w, h) * 0.46;
  const START = Math.PI * 0.75; // 135 deg, lower-left
  const SWEEP = Math.PI * 1.5; // 270 deg clockwise
  ctx.lineCap = 'butt';

  // Enamel face / paint roughness / flat bump.
  if (albedo) {
    const g = ctx.createRadialGradient(cx - R * 0.25, cy - R * 0.3, R * 0.1, cx, cy, R * 1.05);
    g.addColorStop(0, '#fbf9f0');
    g.addColorStop(0.7, '#efeadb');
    g.addColorStop(1, '#d8d0bb');
    ctx.fillStyle = g;
  } else {
    ctx.fillStyle = bump ? '#808080' : '#6e6e6e';
  }
  ctx.fillRect(0, 0, w, h);

  // Subtle paper/enamel grain so the face is not a flat gradient.
  for (let i = 0; i < 260; i++) {
    const a = rng() * Math.PI * 2;
    const rr = Math.sqrt(rng()) * R;
    const x = cx + Math.cos(a) * rr;
    const y = cy + Math.sin(a) * rr;
    const r = (0.004 + rng() * 0.012) * R;
    const al = 0.02 + rng() * 0.03;
    ctx.fillStyle = albedo ? (rng() < 0.5 ? rgba(255, 255, 255, al * 2) : rgba(90, 76, 50, al)) : gray(rng() < 0.5 ? 146 : 110, al * 2);
    ctx.beginPath();
    ctx.ellipse(x, y, r, r * (0.6 + rng() * 0.8), 0, 0, Math.PI * 2);
    ctx.fill();
  }

  // Dial bands: safe arc (steel blue), warning arc (amber), danger arc (hot red).
  const arc = (from: number, to: number, radius: number, width: number, style: string): void => {
    ctx.strokeStyle = style;
    ctx.lineWidth = width;
    ctx.beginPath();
    ctx.arc(cx, cy, radius, START + from * SWEEP, START + to * SWEEP);
    ctx.stroke();
  };
  const band = (from: number, to: number, radius: number, width: number, colour: string, gv: number): void => {
    if (albedo) arc(from, to, radius, width, colour);
    else arc(from, to, radius, width, gray(gv, 0.8));
  };
  band(0.0, 0.62, R * 0.86, R * 0.035, rgba(54, 124, 164, 0.85), 110);
  band(0.62, 0.82, R * 0.86, R * 0.035, rgba(228, 158, 44, 0.9), 120);
  band(0.82, 1.0, R * 0.86, R * 0.04, rgba(214, 58, 44, 0.95), 150);
  band(0.0, 1.0, R * 0.86, Math.max(1, R * 0.004), rgba(40, 46, 54, 0.55), 70);

  // Outer bezel rings.
  ctx.strokeStyle = albedo ? rgba(34, 40, 48, 0.9) : gray(90, 0.8);
  ctx.lineWidth = Math.max(2, R * 0.022);
  ctx.beginPath();
  ctx.arc(cx, cy, R * 0.98, 0, Math.PI * 2);
  ctx.stroke();
  ctx.strokeStyle = albedo ? rgba(120, 128, 136, 0.7) : gray(140, 0.7);
  ctx.lineWidth = Math.max(1, R * 0.007);
  ctx.beginPath();
  ctx.arc(cx, cy, R * 0.945, 0, Math.PI * 2);
  ctx.stroke();

  // Ticks: 51 marks (every 2%), major every 10%, with numerals every 20%.
  const tickInk = albedo ? 'rgba(30, 36, 44, 0.92)' : bump ? gray(170, 0.7) : gray(96, 0.85);
  for (let i = 0; i <= 50; i++) {
    const u = i / 50;
    const a = START + u * SWEEP;
    const major = i % 5 === 0;
    const r0 = R * (major ? 0.72 : 0.78);
    const r1 = R * 0.835;
    ctx.strokeStyle = tickInk;
    ctx.lineWidth = Math.max(1, R * (major ? 0.014 : 0.006));
    ctx.beginPath();
    ctx.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0);
    ctx.lineTo(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1);
    ctx.stroke();
  }
  for (let k = 0; k <= 10; k++) {
    const u = k / 10;
    const a = START + u * SWEEP;
    const rr = R * 0.585;
    const label = String(k * 10);
    ctx.save();
    ctx.translate(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr);
    // Keep numerals upright for readability instead of rotating with the arc.
    ctx.font = `700 ${Math.round(R * 0.1)}px "Arial", "Helvetica", sans-serif`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = albedo ? (k >= 9 ? rgba(196, 52, 40, 0.95) : 'rgba(30, 36, 44, 0.9)') : tickInk;
    if (bump) {
      ctx.lineWidth = 1.5;
      ctx.strokeStyle = tickInk;
      ctx.strokeText(label, 0, 0);
    }
    ctx.fillText(label, 0, 0);
    ctx.restore();
  }

  // Unit plate + sub-label bars (no real font dependency beyond the numerals above).
  ctx.save();
  ctx.translate(cx, cy + R * 0.3);
  ctx.font = `700 ${Math.round(R * 0.075)}px "Arial", "Helvetica", sans-serif`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = albedo ? 'rgba(44, 52, 62, 0.8)' : tickInk;
  ctx.fillText('kWh', 0, 0);
  ctx.restore();
  fillBar(ctx, cx - R * 0.16, cy - R * 0.32, R * 0.32, R * 0.018, albedo ? 'rgba(60, 68, 78, 0.5)' : tickInk);
  fillBar(ctx, cx - R * 0.1, cy - R * 0.275, R * 0.2, R * 0.012, albedo ? 'rgba(60, 68, 78, 0.35)' : tickInk);

  // Centre hub (needle is a separate 3D mesh so it can spin deterministically).
  const hubR = R * 0.095;
  if (albedo) {
    const hg = ctx.createRadialGradient(cx - hubR * 0.3, cy - hubR * 0.3, 0, cx, cy, hubR);
    hg.addColorStop(0, '#8b939c');
    hg.addColorStop(0.6, '#3b424b');
    hg.addColorStop(1, '#14181d');
    ctx.fillStyle = hg;
  } else {
    ctx.fillStyle = bump ? gray(175, 0.8) : gray(120, 0.85);
  }
  ctx.beginPath();
  ctx.arc(cx, cy, hubR, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = albedo ? 'rgba(10, 12, 15, 0.8)' : gray(70, 0.8);
  ctx.lineWidth = Math.max(1, R * 0.008);
  ctx.stroke();

  // Subtle glass sheen (albedo only): diagonal highlight wedge + broad reflection.
  if (albedo) {
    ctx.save();
    ctx.beginPath();
    ctx.arc(cx, cy, R * 0.93, 0, Math.PI * 2);
    ctx.clip();
    const sheen = ctx.createLinearGradient(cx - R, cy - R, cx + R * 0.2, cy + R * 0.2);
    sheen.addColorStop(0, 'rgba(255,255,255,0.26)');
    sheen.addColorStop(0.35, 'rgba(255,255,255,0.06)');
    sheen.addColorStop(0.55, 'rgba(255,255,255,0)');
    ctx.fillStyle = sheen;
    ctx.beginPath();
    ctx.moveTo(cx - R, cy - R);
    ctx.lineTo(cx - R * 0.1, cy - R);
    ctx.lineTo(cx - R * 0.75, cy + R * 0.55);
    ctx.lineTo(cx - R, cy + R * 0.55);
    ctx.closePath();
    ctx.fill();
    const glare = ctx.createRadialGradient(cx - R * 0.42, cy - R * 0.45, 0, cx - R * 0.42, cy - R * 0.45, R * 0.42);
    glare.addColorStop(0, 'rgba(255,255,255,0.22)');
    glare.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = glare;
    ctx.fillRect(cx - R, cy - R, R * 2, R * 2);
    ctx.restore();
  }

  return finish(canvas, v, opts, 'clamp', 'dialFace');
}
