# Film 003 remaining path to upload (from 25 Dec 2026 state)

Current state: 50.4 s 2D animatic done with temp proxy voice and temp score; Beat A/C and rollback notes exist; Remotion bump to 4.0.551 BLOCKED on `@types/react` 19.2.7 vs `@types/react-dom` 19.3.0, rolled back cleanly to 4.0.536. Gate 1 (claim-owner) and Gate 5 (cold read) are OPEN. Script is DRAFT, not voiced.

| Order | Step | Gate name | Est. | Depends on / blocking |
|---:|---|---|---:|---|
| 1 | Owner signs 134-token 05 draft waivers and runtime decision (`KEEP 134 + SIGN ~50 s` vs `ACCEPT DRAFT-V3 CUTS`); otherwise runtime is 44.4-45.0 s and pace must reach >=3.08 wps | Gate 1: claim-owner signature; Gate 2: runtime/words (needs signed exception or v3 + pace) | 15-30 min owner | Blocks production voice. Can run in parallel with steps 2, 4, 5. |
| 2 | Run 5-8 person cold read on 50.4 s animatic or script read-aloud; fix first confusion before voice/render | Gate 5: read-aloud/screening | 45-90 min | Can run in parallel with step 1 and 4. Blocks voice/render until PASS. |
| 3 | Record clean human anchor: 6-30 s, 3 takes, neutral unrelated text, quiet room, transcript + consent/licence sidecar, hash, human listen | R1 anchor gate (voiced >=30%, phrase IQR <=5.0 st, no gap >0.8 s, ASR >=95%) | 30-45 min | Can run in parallel with steps 1, 2, 4, 5. Blocks voice pilot; proxy anchor is not shippable. |
| 4 | Resolve optional Remotion bump: align `@types/react*` with owner approval, reapply 9-package 4.0.551 bump, clean `npm ls`, one-frame `still.mts` smoke | Dependency/smoke check (not a film gate) | 30-60 min, optional | Parallel and non-blocking. Ship on 4.0.536 if it stays blocked; do not use `--force`/`--legacy-peer-deps`. |
| 5 | Upgrade 2D animatic stages to Three.js/Remotion via Beat A/C recipe, or use implied-human fallback; add Beat A/C guide and final art/chips | Visual upgrade QA | 4-8 h | Parallel to 1-3 after script choice is clear; chips must match signed sheet. Blocks benchmark and final render. |
| 6 | Voice pilot + candidate pool: 3 takes/line x 10 = 30 calls, one style, fixed seeds, Tier 1-3 gates, then owner audition | Tier 1 hard, Tier 2 soft, Tier 3 film; R7 ear pass; owner audition | 1-2 h pilot + 1-2 h audition | BLOCKED by steps 1, 2, 3. Blocks captions and final render. |
| 7 | Hardest-stage benchmark at final resolution, then full render at 1080p/2K | Benchmark + render QA | 1-2 h benchmark; 1-3 h render | BLOCKED by step 5 and final voice for mux. |
| 8 | Forced-alignment captions on final voice, replace interpolated caption starts; keep chip timing >=1.5 s | Caption QA | 45-90 min | BLOCKED by step 6. Can finish alongside step 7. |
| 9 | Final QA: flash, transition, beat, audio, captions, plus Gate 2-4 recheck on final asset | `flash_check`, `transition_qa`, beat QA, `audio_qa`, caption QA; Gates 2-4 | 1-2 h | BLOCKED by steps 6-8. |
| 10 | Cold read on final candidate + private screening with owner; fix first confusion if any | Gate 5 final screening; owner sign-off | 45-90 min | BLOCKED by step 9. |
| 11 | Upload kit: final MP4, cover/thumbnail, title, description with source credit, chapters/captions file, disclosure/consent records, archive hashes | Publish sign-off | 30-45 min | BLOCKED by step 10. |

**Parallel:** steps 1, 2, 3, 4, and design work in 5 can start together. **Hard blockers:** Gate 1 and Gate 5 before any production voice; R1 before pilot; owner audition before captions/render; final render before final QA, private screening, and upload. Total remaining after gate 1: about 1-2 working days if voice and visual upgrade run in parallel; add 1-2 days if the clean anchor misses pace and v3 or a runtime exception is chosen.
