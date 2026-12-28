# Godot trial — 28 Dec 2026

**Question:** can an AI agent drive Godot 4.8 on *this* machine (Intel i5-1235U,
Iris Xe iGPU, 16 GB RAM, Windows 11 Pro) to make a short, deterministic,
Filmcraft-style shot — and how painful/fast is it?

**Answer:** yes. A 3 s stylised shot was authored 100% in GDScript code,
rendered twice with **73/73 frames byte-identical**, at ~11.5 ms GPU/frame
(720p) on the integrated GPU. Godot is qualified as a fallback/secondary
engine for this class of shot. It does not replace Three.js+Remotion as the
production standard without an owner pipeline decision (see Verdict).

This is a research trial, not a film. No locked Filmcraft scene was touched.

## What was built

`shot/` — Godot project. `main.tscn` is a one-node bootstrap; **all** scene
content is built in `main.gd` (~420 lines): plank table + backdrop, a coded
match (stick/head/strike strip), matchbox and pebble props, a custom flame
shader (vertical gradient + fresnel edge fade + vertex teardrop pinch,
additive), flickering omni light, seeded ballistic sparks, deterministic
sprite smoke (pure function of frame index), a fading `Label3D` caption,
key directional light with shadows, ACES tonemap + glow + light fog +
mild DOF, and a slow camera push-in. Motion is `t = frame / 24` — no
physics, no `delta` accumulation — so Movie Maker output is deterministic
by construction.

Shot beats (3 s @ 24 fps): 0–0.8 s establish unlit match → 0.8 s strike
(sparks) → flame catches, smoke rises → caption in/out → camera push ends.

## Versions & provenance

- Godot **4.8-stable** (`4.8.stable.official.6b1d9928d`), official Windows
  x86_64 portable zip from GitHub releases, downloaded to `D:\tools\godot-4.8\`
  (outside the repo; delete the folder to remove).
  Zip SHA-256 `a7e86c1dcbf8a1846f5f26c3d35a2bdd222459b5fc74c52f13f4422941e38001`
  — matched the release digest from the GitHub API (`…_win64.exe.zip`, 70,001,334 bytes).
- Machine measured: i5-1235U (10c/12t), 15.7 GB RAM, Intel Iris Xe,
  Vulkan 1.4.323 driver 101.7088, Windows 11 Pro (build 26300), D: 118 GB free.

## Commands (regenerate everything)

```powershell
$exe = 'D:\tools\godot-4.8\bin\Godot_v4.8-stable_win64_console.exe'
$proj = 'D:\amit\filmcraft\research\2026-12-28-godot-trial\shot'

# 720p, 3 s (73 frames incl. frame 0)
& $exe --path $proj --write-movie '...\out\runN\frame.png' --fixed-fps 24 --quit-after 73 --resolution 1280x720

# 1080p stills (first 41 frames)
& $exe --path $proj --write-movie '...\out\run5-1080p\frame.png' --fixed-fps 24 --quit-after 41 --resolution 1920x1080

# determinism check (run the 720p command twice into run3/run4, then:)
python hash_compare.py out\run3 out\run4

# preview + contact sheet
ffmpeg -framerate 24 -i out\run3\frame%08d.png -c:v libx264 -pix_fmt yuv420p -crf 17 -preset medium out\preview.mp4
ffmpeg -framerate 24 -i out\run3\frame%08d.png -vf "fps=2,scale=426:240,tile=3x2" -frames:v 1 -update 1 out\contact.png
```

Movie Maker writes `frame%08d.png` plus a silent `frame.wav`. Outputs are in
`out/` (frames gitignored; `preview.mp4` ~0.43 MB and `contact.png` kept).

## Measured results (this machine)

| Run | What | Wall | GPU / frame | Notes |
|---|---|---|---|---|
| run1 | 720p ×73, first ever (import + shader compile; env bug, no key light) | 12.4 s | 7.33 ms | exit 0 despite script error |
| run2 | 720p ×73, env fixed, flame shader v1 | 4.28 s | 12.42 ms | clean log |
| run3 | 720p ×73, final code | 3.69 s | 11.39 ms | deterministic pair A |
| run4 | 720p ×73, final code | 3.46 s | 11.67 ms | deterministic pair B |
| run5 | 1080p ×41 | 4.7 s | 24.69 ms | encoding 11.52 ms/frame |

- **Determinism:** `hash_compare.py run3 run4` → `frames_a=73 frames_b=73 identical=73 differ=0`.
- **Extrapolated 15 s film** (360 frames @24, this scene complexity):
  ~11 s wall at 720p, ~15–18 s at 1080p on Iris Xe (GPU+encode+startup).
  PNG encoding (~12 ms/frame) rivals GPU time at 720p.
- Look: stylised low-poly PBR with warm key + flame light falloff reads well
  at phone size (`out/contact.png`). AA is MSAA 4×. No GI probes/SDFGI were
  enabled in this trial — headroom exists before hitting quality limits.

## Agent friction log (honest)

1. **Stale corpus vs 4.8:** `Environment.bg_color` no longer exists (renamed
   `background_color`). The render still exited 0 and reported “Done
   recording”; the error silently aborted the rest of `_build_environment()`
   (no env, no key light) while `_ready()` continued. **Exit codes are
   meaningless here — scan the log for `SCRIPT ERROR`.** Fix was found by
   introspecting `Environment.get_property_list()` with a throwaway
   headless SceneTree script — self-service API discovery works well.
2. **Download asset name** is `Godot_v4.8-stable_win64.exe.zip` (not
   `…_win64.zip`); the GitHub API listing resolves this and gives digests.
3. **Movie Maker is windowed:** `--write-movie` opens a real window; there is
   no useful `--headless` movie path on this setup. Fine on an interactive
   desktop, awkward for unattended CI.
4. **First-run cost:** project import + shader compile added ~8 s once;
   warm renders are ~3.5 s for the 3 s clip.
5. **Look iterations (3 renders):** flat-sphere flame → shader flame →
   teardrop pinch; smoke blob → smaller/darker sprites; DOF blurred the
   caption → gentler DOF/far distance. Each iteration was one ~4 s render —
   the loop is fast.
6. **Known composition flaws in final:** caption drifts out of frame-left
   during the push-in before its fade completes; matchbox is cropped at the
   right edge late in the move. Both are fixable (anchor/fade earlier), noted
   as agent-iteration items, not engine limits.

## Verdict for Filmcraft

- **Qualified:** Godot 4.8 is agent-drivable, deterministic under Movie
  Maker + frame-counter motion, fast on this integrated-GPU laptop, and its
  PNG-sequence output slots into the existing FFmpeg/frame-hash review loop.
  Built-in shadows/glow/DOF/tonemap reduce hand-rolled shader work vs raw
  Three.js for stylised shots.
- **Ceiling:** realtime Forward+ only — no path tracing/hardware RT; glass,
  true bounced light and photoreal hero shots still belong to Blender
  (hero plates) or path-tracing engines. Godot’s own docs concede this.
- **Recommendation:** keep Three.js+Remotion as the production standard;
  treat Godot as a proven fallback/secondary engine. Adopting it for films
  would be an owner-recorded pipeline change (craft templates, audio gates
  and Review-UI are built around the current stack), not an agent swap.

## Cleanup

Delete `D:\tools\godot-4.8\` and this folder’s `out\` anytime; `shot\` +
`hash_compare.py` + this README are the durable record. Nothing was
committed by the trial.
