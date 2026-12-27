import { readFileSync, writeFileSync, mkdirSync } from "fs";
import { join } from "path";
import { selectComposition, renderStill } from "@remotion/renderer";
import { decodePng } from "C:/Users/Narwal/Desktop/projects/remotion/src/generator/qa/png.ts";

async function main() {
  const root = "C:/Users/Narwal/Desktop/projects/remotion";
  const bundle = join(root, "out/phase4-bundles/a8d38fce14d1f014");
  const props = JSON.parse(readFileSync(join(root, "output/craft-bench-p7-candidate/props.json"), "utf8"));
  const outDir = join(root, "out/craft-bench/p7/p4-env-probe");
  mkdirSync(outDir, { recursive: true });

  const comp = await selectComposition({
    serveUrl: bundle,
    id: "WhatIfVideo",
    inputProps: props,
    chromiumOptions: { gl: "angle" },
    logLevel: "warn",
  });
  const frames = [100, 188];
  for (const frame of frames) {
    for (const mode of ["off", "on"]) {
      const out = join(outDir, `f${String(frame).padStart(5, "0")}-${mode}.png`);
      await renderStill({
        composition: { ...comp, width: 1080, height: 1920, fps: 30, durationInFrames: 805 },
        serveUrl: bundle,
        output: out,
        frame,
        inputProps: props,
        imageFormat: "png",
        scale: 0.5,
        chromiumOptions: { gl: "angle" },
        envVariables: mode === "on" ? { FACTORY_CRAFT_P4: "on" } : {},
        logLevel: "warn",
      });
    }
    const a = decodePng(readFileSync(join(outDir, `f${String(frame).padStart(5, "0")}-off.png`)));
    const b = decodePng(readFileSync(join(outDir, `f${String(frame).padStart(5, "0")}-on.png`)));
    let pixels = 0, maxAbs = 0, sum = 0;
    const n = a.width * a.height;
    for (let p = 0; p < n; p++) {
      let dp = 0;
      for (let c = 0; c < a.channels; c++) {
        const d = Math.abs(a.data[p * a.channels + c] - b.data[p * b.channels + c]);
        if (d > 0) dp = 1;
        if (d > maxAbs) maxAbs = d;
        sum += d;
      }
      if (dp) pixels++;
    }
    const r = { frame, differingPixels: pixels, totalPixels: n, maxAbs, meanAbs: sum / (n * a.channels) };
    console.log(JSON.stringify(r));
    writeFileSync(join(outDir, `f${String(frame).padStart(5, "0")}-diff.json`), JSON.stringify(r, null, 2));
  }
}
main().catch((e) => { console.error(e); process.exit(1); });
