# T11 — edge-tts (`rany2/edge-tts`) — Tool Review

**Date:** 2026-12-25 · **Reviewer:** T11 · **Repo:** https://github.com/rany2/edge-tts
**Method:** GitHub API, PyPI JSON, raw README/LICENSE, shallow read-only clone to `%TEMP%\opencode\t11-review` (no install, no execution).

## Verdict: **Partially useful — scratch/draft reference only; do NOT adopt in Film 003 pipeline**

| Use | Allowed? | Why |
|---|---|---|
| Final voice for Film 003 | **No** | Cloud Microsoft neural TTS, unofficial Edge Read Aloud endpoint. Violates "VoxCPM2-only local voice" policy. |
| Scratch/draft timing or animatic reference | **Technically possible, not recommended** | Works on Windows and needs no key, but draft voice ≠ final VoxCPM2 voice, so timing is only approximate; sends script text to Microsoft; adds an LGPLv3 cloud dependency for marginal benefit. |
| Dev/research utility (prosody reference, subtitle format test) | **Marginal** | `--write-subtitles` SRT output and rate/pitch knobs are handy for a one-off comparison, but nothing that VoxCPM2 + local tooling cannot do. |

**Recommendation:** Do not add `edge-tts` to Filmcraft requirements, scripts, or CI. Generate drafts with VoxCPM2 itself (same voice, local, compliant) so animatic timing matches the final render. If a human temporarily wants a quick no-key voice reference outside the repo, run `uvx edge-tts ...` ad hoc and delete the output; never ship or archive it as a Film 003 asset.

## Repo facts (checked 2026-12-25)

- **Exists / owner:** Public repo `rany2/edge-tts`, maintained by individual developer `rany2`; 12,935 stars, 1,275 forks, 80 watchers, 3 open issues.
- **Created:** 2021-05-10 · **Latest release:** 7.4.2 (2026-11-30) · **Latest commit:** 2026-12-04 · **Last push:** 2026-12-24.
- **Activity:** Very active, recent releases 7.3.0 (Oct 2026) → 7.4.2 (Nov 2026), CI-tested Python 3.9–3.14, trusted PyPI publishing (provenance attestations added in 7.4.1). Low bus-factor risk (single maintainer), low abandonment risk.
- **License:** `LGPL-3.0-only AND MIT`. **MIT applies only to `src/edge_tts/srt.py`**; all other files are LGPLv3. GitHub API reports "Other/NOASSERTION" because of that split; PyPI metadata is correct.
- **What it actually is:** Unofficial Python library + CLI (`edge-tts`, `edge-playback`) wrapping Microsoft Edge's **online Read Aloud API** (`wss://speech.platform.bing.com/consumer/speech/synthesize/readaloud/edge/v1`). Not a local TTS engine. No Edge browser or Azure key required because the library embeds Microsoft's `TrustedClientToken`, spoofs Edge/Chrome headers and extension Origin, and generates the `Sec-MS-GEC` token via SHA-256 over a Windows-epoch timestamp with clock-skew correction (`src/edge_tts/drm.py`).
- **Output:** 24 kHz 48 kbps mono MP3 audio stream; optional SRT subtitles with word-boundary timings; streaming/chunked async API.

## Capabilities

- **Voices:** Live catalog from Microsoft (`--list-voices`), hundreds of neural voices across many locales; not bundled, so offline voice listing/synthesis is impossible. Default `en-US-EmmaMultilingualNeural`.
- **SSML:** Custom SSML **not supported** (README is explicit: service only accepts SSML Microsoft Edge itself generates). No `mstts:express-as` styles, emotion, or voice cloning.
- **Prosody controls:** `--rate` (e.g. `+10%`, `--rate=-50%`), `--volume`, `--pitch` (Hz/%), plus text and voice selection. Enough for rough pacing tests only.
- **Subtitles:** `--write-subtitles` produces SRT; `SubMaker` exposes word boundaries in source.
- **Windows support:** Pure Python, `Operating System :: OS Independent`; `edge-playback` uses native Windows playback on win32 (no mpv needed; mpv required on other OSes). Trivially runs on the local Windows 16 GB / RTX 3060 machine; uses **no GPU**, only network.
- **Python / deps:** Python **>=3.9** (since 7.4.0; older 7.x allowed >=3.7). Deps: `aiohttp>=3.8,<4`, `certifi`, `tabulate`, `typing-extensions`. Small, mainstream dependency tree; no ffmpeg required for core synthesis.

## Network & operational requirements

- Outbound HTTPS/WSS to `speech.platform.bing.com` port 443; voice list is an HTTPS GET to the same host. Proxy supported via `--proxy`. No offline mode.
- Requires an Internet connection and a system clock close enough for the `Sec-MS-GEC` token (library self-corrects skew from server `Date` header).
- Rate limiting / failures are documented in `TROUBLESHOOTING.md`: overloaded voices, sustained bulk generation, and some home/datacenter/VPN/proxy IPs get connections dropped; 403 responses trigger a DRM/clock retry; 7.4.1 added retries (`max_retries=2`, exponential backoff) and new `ConnectionClosedBeforeAudio` / `IncompleteAudio` exceptions for early closes and truncated audio. Long scripts must be chunked and retried; truncated audio was returned silently in older versions.

## Reliability / ToS / security caveats

1. **Unofficial / undocumented service:** Uses Edge's consumer endpoint with an embedded client token and DRM-like request signing. Microsoft can change tokens, headers, or block clients at any time; no SLA, no support, no deprecation notice. Not an Azure Speech product.
2. **Terms-of-service risk:** No explicit license from Microsoft to use this endpoint from third-party software. It emulates Edge; using it for production or bulk generation is outside the intended use and could conflict with Microsoft service terms. This is the main reason not to build any pipeline on it even for drafts.
3. **Data leaves the machine:** Every line of script text is transmitted to Microsoft. Fine for public scratch narration, undesirable for unreleased scripts, client work, or anything under NDA; conflicts with the project's local-first / no-paid-API posture in spirit (it is free, but cloud).
4. **Supply chain:** Repo is popular and actively maintained with tests and PyPI provenance, but it is one maintainer's unofficial client; pin versions if ever used. `src/edge_tts/drm.py` is a moving target by design.
5. **Quality against VoxCPM2 / paid TTS:** Edge neural voices are the same family as Azure Neural TTS and are generally smooth, natural, and low-artifact for English and many other languages — clearly above classic robotic TTS and roughly "good commercial neural" tier. However: fixed voice catalog, no cloning or character/emotion direction, no custom SSML/pronunciation control, compressed 48 kbps MP3, and no local reproducibility. VoxCPM2 is local, steerable/cloneable on our RTX 3060, and aligns with the Film 003 character voice, so Edge's audio has no path into final delivery. For drafts its voice mismatch actually weakens timing fidelity (speaking rate, pauses, chunking differ from VoxCPM2).

## License obligations (if ever used or redistributed)

- Code except `srt.py` is **LGPLv3**. Internal use as a separate tool (e.g. `pip install edge-tts` in a scratch venv) creates no distribution obligation. If bundled with or linked into a distributed Filmcraft application, LGPLv3 requires: include license text and copyright notice; state that the library is LGPLv3 and where to obtain source; allow users to replace/relink the library and reverse engineer for debugging such modifications; publish source of any modifications to the library. Keep `srt.py` (MIT) attribution separate.
- To avoid all of this, do not vendor or bundle it; none of that is needed since we are not adopting it.

## Alternatives (preferred order)

1. **VoxCPM2 (local, RTX 3060, 16 GB RAM):** Use for both animatic/draft timing and final voice. Same speaker, same pacing, no cloud, policy-compliant. Generate scratch WAVs into a temp folder and feed the actual durations to Remotion.
2. **Silent/placeholder timing or human read-through:** For early storyboard timing, a recorded table read or fixed WPM placeholder needs no dependency at all.
3. **If a tiny local draft voice is ever needed:** Piper or Kokoro (Apache/MIT, fully offline CPU) — no cloud, no ToS risk; still not final under VoxCPM2-only policy, but at least local and redistributable.
4. **Paid-cloud benchmark only:** Azure/ElevenLabs are out of policy for Film 003; not needed for this review.

## Bottom line

Technically capable, actively maintained, easy on Windows, and free — but it is an unofficial cloud wrapper for Microsoft's Edge Read Aloud service with token/DRM workarounds, text leaving the machine, ToS ambiguity, and a voice that is not VoxCPM2. Under the VoxCPM2-only local voice policy its legitimate usefulness is limited to occasional throwaway scratch reference; that is not worth adding a dependency, license surface, or workflow inconsistency. **Partially useful / do not adopt.**
