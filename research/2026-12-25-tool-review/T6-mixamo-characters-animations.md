# T6 — Tool review: Adobe Mixamo (characters + animation library) for Film 003

**Reviewer:** T6 (tool-review subagent)
**Date checked:** 25 Dec 2026 (all live checks below performed on this date unless a different date is given)
**Question from the owner:** does Mixamo (mixamo.com; characters such as Remy, animations such as "Sitting Laughing", "Shoved Reaction With Spin") solve what fresh research found is Film 003's biggest gap — human characters?
**Film 003 constraints assumed:** hand-coded 1080×1920 / 30 fps clone of the 2026 Zack D. Films Short format; Three.js / Remotion / Python / numpy; **no AI image/video generation; no paid APIs; local VoxCPM2 voice only**; Windows laptop, 16 GB RAM, RTX 3060 6 GB, Node 22, Python 3.11.
**Reference context used:** `2026-12-24-reference-study/03-zack-picture-motion.md` (TL;DR; §2.5; §3.1; §6.6 capability ceiling), `05-synthesis-film003-rebuild-spec.md` (TL;DR #6, #14, #15; §6.6), and four contact sheets viewed directly this session (`2n5x7gSqNYE.jpg`, `8H_kI3jisUc.jpg`, `l6wc3_g3phc.jpg`, `zHEC3ojOCA0.jpg`).
**Method and limits:** web and metadata research only. **I did not log in, create an account, upload anything, download any Mixamo asset, or purchase anything.** `mixamo.com` was fetched (HTTP 200, HTML shell only — the catalogue is a WebGL app behind a login; its API needs a bearer token, so I did not query it). The owner's Mixamo screenshots exist only in the other conversation and were **not** available to me. Catalogue counts come from the read-only metadata index (`metadata.csv` / `characters.csv`, names/descriptions/frame counts only — no FBX downloaded) of the 2026 Hugging Face mirror `Linzhan/Mixamo-Animations-Characters`, cross-checked against the 30 Nov 2026 live count reported by SHIFT magazine. A small read-only check of the local machine and of `projects/remotion/package.json` was made to ground the integration section. No files other than this report were modified.

---

## Verdict

> **PARTIALLY USEFUL — licence: yes; catalogue and body mocap: yes; integration: very feasible in our existing stack; character look: conditional.**
> Mixamo is a free, still-live, commercially usable source of rigged human meshes and competent body motion capture, and it would let Film 003 put **2–3 silent human "witness" shots in medium / medium-full framing** on screen (≈4–7 s of a 44.9 s film). It does **not** deliver Zack's smooth, doll-like, **expressive-faced** cartoon people: the realistic Mixamo characters are 2014–15-era semi-realistic game meshes with **static faces** (no facial blendshapes, no facial animation clips) and diffuse/normal/specular materials. It can narrow the character gap for medium supporting shots with deliberate look-dev; it cannot close it for close-up face acting, and it is not a reason to rebuild Film 003 around characters.

| Dimension | Verdict | Confidence |
|---|---|---|
| **Licence** — monetised YouTube video, modified, combined into a rendered film | **Allowed** (Adobe FAQ + Adobe General Terms §3.6 + Mixamo Additional Terms). No attribution required (community FAQ). Prohibited: distributing raw character/animation files as files (asset packs, templates, stock sites, free raw-file downloads) and any AI/ML training/testing use. | **High** for use in monetised films/YouTube; **Medium-High** for the "modify + embed + distribute inside the End Use" reading (rests on General Terms §3.6 applying to Mixamo output); **High** for the raw-redistribution and AI/ML prohibitions |
| **Service status (Dec 2026)** | Live (HTTP 200), Adobe-owned since June 2015, free with a personal Adobe ID (no Creative Cloud subscription). Not available for Enterprise/Federated IDs or China country-code accounts. Unsupported/frozen: FAQ last updated Sep 2021, Fuse discontinued 2019, catalogue batch-registered in Feb 2015, outages in Jun 2025 / Apr 2026 / Jul 2026. | **High** for status and account limits; **Medium-High** for how long it will stay up |
| **Catalogue** | 114 rigged characters (mix of semi-realistic humans, fantasy/game/creature characters, X/Y Bot mannequins); ≈2,317 moving animation clips (+129 static poses; 2,446 files; 2,484 live list entries incl. packs); uniform 65-joint `mixamorig` rig, 30 fps FBX; strong in locomotion, combat, dance, sports and broad body reactions; thin in modern-desk / phone / conversation nuance; **zero facial animation**. | **High** (snapshot metadata; live list count from one dated report) |
| **Integration** | **Very feasible.** Our project already ships `three@0.178.0`, `@remotion/three@4.0.536`, R3F, `@react-three/postprocessing`, `GLTFLoader`, `SkeletonUtils` and an existing skinned-GLB + per-instance `AnimationMixer` pattern (`src/compositions/AssetStage.tsx`). Main friction is FBX→GLB conversion (Blender not installed; disk only ~10 GB free) and material cleanup, not runtime. | **High** for the runtime path (read from the repo); **Medium** for conversion tooling on this machine (not executed); **Low/unverified** for actual render timings (not benchmarked) |
| **Look vs 2026 Zack** | **Partially useful.** Plausible in medium / medium-full shots of 1–4 s with look-dev (matte cloth, controlled skin gloss, separate eye material, warm rim + soft key, shallow DOF, saturated clean set, bloom/halation/grain, snap-zoom + in-world graphics carrying the emotion). Would look like a dated 2014 game cutscene in a tight face close-up or as a "talking" character. | **Medium** (judgement from the contact sheets, the Mixamo material/rig facts, and third-party reports; not rendered here) |
| **Overall for Film 003** | **Partially useful** — optional, time-boxed "character layer" pilot (owner downloads 1 character + 6–8 clips; 1-day conversion + look test; 2–3 medium shots in the existing 17-stage film), **not** a backbone replacement and **not** a full fix for the "character gap". Fallback: keep the 05 no-character technical variant. | **Medium-High** |

**One-line:** Mixamo solves the *licence*, *motion* and *mesh* parts of the character gap for free, but not the *style/face* part; use it for a couple of silent, medium-framed human reaction beats after a look test — do not use it for close-up faces, lip-sync, or a character-led rewrite, and never redistribute the raw files.

---

## 1. Current status, account rules and licence (checked 25 Dec 2026)

### 1.1 Is Mixamo still available, and on what terms?

| Fact | Evidence | Confidence |
|---|---|---|
| **Owned by Adobe** since the acquisition announced 1 Jun 2015 | Adobe blog, "Unlocking The Power of 3D for The Creative Community — Adobe Acquires Mixamo", 2015-06-01: https://blog.adobe.com/en/publish/2015/06/01/unlocking-the-power-of-3d-for-the-creative-community | High |
| **Site is live.** `https://www.mixamo.com/` returned HTTP 200, 36,699 bytes of HTML shell (title "Mixamo"; loads `js/mixamo.min.1295a6f5.js`), "Sign Up for Free / Log In". Landing copy (indexed 2026): "Browse a collection of high-quality 3D characters. From realistic to cartoon, fantasy to sci-fi… Each character comes fully textured and rigged"; "Explore a library of thousands of full-body character animations, captured from professional motion actors"; "Download characters and animations in multiple formats". | Live fetch 2026-12-25; https://www.mixamo.com/ | High |
| **Free with an Adobe ID, no Creative Cloud subscription** | Official Adobe FAQ "Mixamo \| Common questions", *Last updated on Sep 14, 2021*, fetched via r.jina.ai 2026-12-25: "Mixamo is available free for anyone with an Adobe ID and does not require a subscription to Creative Cloud." https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html | High |
| **Account restrictions** | Same FAQ: "Mixamo is not available for Enterprise and Federated IDs." "Mixamo is not available for users who have a country code from China. The current release of Creative Cloud in China does not include web services." (Also restated by third-party 2026 guides.) | High |
| **Login / browser requirements** | Requires a WebGL-enabled browser ("Mixamo requires WebGL to be enabled on your browser", mixamo.com landing). Browsing/previews work without login (SHIFT magazine, 2026-12-01, checked 2026-11-30: "동작 목록과 미리보기는 로그인하지 않아도 볼 수 있어서" — list and previews viewable without logging in); **downloading requires login** (every 2026 guide: "log in with your Adobe ID… then Download"). | High |
| **Age restriction** | No Mixamo-specific age rule found in the FAQ. Access is through an Adobe account, so Adobe's General Terms / account eligibility apply. Not verified beyond that. | Low / not established |
| **Only the last used character is stored** | Official FAQ: "Only the last used character is stored. Once you replace the character, no history of the previous characters or animations is stored. It is recommended that you save your rigged characters locally." | High |
| **No support for third-party programs** | Official FAQ: "Adobe does not support troubleshooting for third-party programs." | High |
| **Humanoids only** | Official FAQ: "No. Currently, the auto-rigger and animation libraries are for bipedal humanoids only." | High |
| **Library is frozen / "technology preview"** | FAQ last updated **14 Sep 2021**. The pinned Adobe-community licensing FAQ (29 Sep 2022) still opens: "Mixamo online animation services are currently in a limited duration technology preview…". Adobe Fuse development stopped 13 Sep 2019 (Adobe blog: "we've stopped future development of Adobe Fuse (Beta)"). School of Motion, 24 Jul 2026: "it hasn't seen significant expansion in recent years. Adobe maintains it, but isn't actively adding hundreds of new animations annually." Sorceress, 4 May 2026: "stopped getting new animations, new rig types, or interface updates" (the last two are secondary commentary — Medium confidence). Independent support: every one of the 2,117 UUIDv1 motion IDs in the 2026 snapshot decodes to **2015-02-21 01:56 UTC** (one batch, right after the Adobe acquisition) — i.e. the catalogue has not been re-registered since 2015. | High for "frozen/unsupported"; Medium for the "no new clips at all" inference |
| **Outages / reliability** | Adobe Community "Mixamo Down" (18 Jun 2025): site down from 16 Jun 2025, "Too many requests" / "Something went wrong with this request", uploads and downloads failing; users reported a support agent saying "Mixamo is not supported anymore" (hearsay); one user: "Mine was down for about a month too, but it's back online now" (30 Jun 2025). A later community reply (23 Apr 2026): "mixamo is down today". Third-party incident trackers list a 24 Jul 2026 Mixamo degradation (~15–60 min). A 2026 uptime page claims several "down" readings in Dec 2026 (23/19/17 Dec) — unreliable (bot blocking; our own request succeeded on 25 Dec 2026). | High that outages occur; Medium on frequency/severity |
| **Adobe may discontinue the service at any time** | Adobe General Terms of Use (published/effective 3 Oct 2025) §16.1: "We may modify, update, or discontinue the Services and Software (including any portions or features), which… may be detrimental… at any time, without liability…". | High |

**Practical status read:** Mixamo in Dec 2026 is a live, free, Adobe-owned legacy service in maintenance-only mode: no recent feature work, an FAQ untouched since 2021, a catalogue registered in 2015, and a habit of multi-hour-to-multi-week outages. It works today; anything built on it should be downloaded and archived **locally, immediately**, and the plan should not assume new clips, new characters or long-term support.

### 1.2 Licence — what you can and cannot do

Three Adobe-level sources apply, plus one pinned community FAQ:

1. **Official Mixamo FAQ** (last updated 14 Sep 2021) — the plain grant of use.
2. **Adobe General Terms of Use** (published and effective 3 Oct 2025) §3.6 "Content Files" — the general licence to modify and embed Adobe content in an End Use.
3. **Mixamo Additional Terms** (effective 23 Jun 2021, "Replaces all prior versions", incorporated into the General Terms) — the AI/ML restriction.
4. **Adobe Community pinned FAQ "Mixamo FAQ - Licensing, Royalties, Ownership, EULA and TOS"** (posted 29 Sep 2022 by "TylerG 3D"; 46k views; still the link Adobe community experts point to in 2026; a reply on 8 Nov 2026: "Yes, no rules are changed till now"). **This is a community post, not an official legal page** — treat it as the de-facto interpretation, not as contract text.

**Quotes (verbatim):**

- Official Mixamo FAQ — *"What type of projects can I create with Mixamo?"*
  > "You can use both characters and animations royalty free for personal, commercial, and non-profit projects including:
  > • Incorporate characters into illustrations and graphic art.
  > • 3D print characters.
  > • Create films.
  > • Create video games."

- Adobe General Terms of Use §3.6 Content Files (effective 3 Oct 2025, https://www.adobe.com/legal/terms.html):
  > "You have the right to use the content or assets that we make available to you. You can even change or modify this content in your work."
  > "…we grant you a personal, non-exclusive, non-sublicensable… and non-transferable license to use the Content Files to create your end use (i.e., the derivative application or product authored by you) into which the Content Files, or derivations thereof, are embedded for your use… **You may modify the Content Files prior to embedding them in the End Use. You may reproduce and distribute Content Files only in connection with your End Use, however, under no circumstances can you distribute the Content Files on a stand-alone basis, outside of the End Use.**"

- Mixamo Additional Terms §1 (effective 23 Jun 2021, https://wwwimages2.adobe.com/content/dam/cc/en/legal/servicetou/Mixamo-Addl-Terms-en_US-20210623.pdf):
  > "**1. Restriction on AI/ML.** You will not, and will not instruct or allow third parties to, use the Services or Software (or any content, data, output, or other information received or derived from the Services or Software) to directly or indirectly create, train, test, or otherwise improve any machine learning algorithms or artificial intelligence systems, including, but not limited to, any architectures, models, or weights."

- Adobe Community pinned FAQ (29 Sep 2022, https://community.adobe.com/t5/mixamo-discussions/mixamo-faq-licensing-royalties-ownership-eula-and-tos/td-p/13234775):
  > "YES, you can create… Video Games · DLC or Addon Content for Games · Movies/Videos · Illustrations and Prints · 3D Prints · Merchandise"
  > "NO, you cannot create… Blueprints, templates, or asset packages for video game engines which redistribute character or animation raw files as the product · Packages for 3D stock or asset store websites where character or animation raw files will be sold or distrubuted · Any type of free distribution of character or animation raw files"
  > "As you can see above, really the only thing you can't do is distribute the raw character and animation files. To be clear this does not include collaborating on team-based projects. If you download an asset for a team then all members of that project team may access and use the file. You may not distribute the files to customers or non-team members however."
  > "**Do I have to give Adobe, Mixamo, or Fuse credit in my project?** No. That is up to you, and you're certainly welcome to, but are not required to give credit to Adobe, Mixamo, or Fuse in any way."
  > "Your use of Mixamo and its content is covered under the terms at the time you use it. If any changes are made to the pricing structure this would not have any effect on projects made during the free period."

**Answering the specific questions:**

| Use | Allowed? | Basis / caveat |
|---|---|---|
| Monetised YouTube video (ads, sponsorships, client work) containing rendered Mixamo characters/animations | **Yes** | FAQ: "royalty free for personal, commercial, and non-profit projects including… Create films." Community FAQ lists "Movies/Videos" and "Merchandise" as YES. YouTube's Partner Programme is commercial use. |
| Modify characters/animations (recolour clothes, edit meshes/materials, trim/retime/blend clips, composite into our Three.js sets) | **Yes** | General Terms §3.6: "You can even change or modify this content in your work… You may modify the Content Files prior to embedding them in the End Use." Community FAQ and School of Motion (Jul 2026) confirm editing once exported. |
| Combine Mixamo characters with Mixamo animations and with our own hand-coded assets, voice, graphics | **Yes** | Same §3.6 embedding grant; Mixamo motion library is built to drive its own rig (all clips share the 65-joint rig). |
| Distribute the result inside a video (MP4 rendered by Remotion, uploaded to YouTube) | **Yes** | §3.6: "You may reproduce and distribute Content Files only in connection with your End Use." The rendered video is the End Use; the FBX/GLB is not shipped. |
| **Ship or commit the raw FBX/GLB** (public GitHub repo, release zip, asset pack, template, stock site, "free downloads" section, sending files to non-team members) | **No** | Community FAQ: "really the only thing you can't do is distribute the raw character and animation files"; "Any type of free distribution of character or animation raw files" is a NO. §3.6: "under no circumstances can you distribute the Content Files on a stand-alone basis, outside of the End Use." |
| Use in a competing animation library, game-engine template/blueprint, or resell as asset | **No** | Community FAQ "NO" list (blueprints, templates, asset packages, 3D stock sites). |
| Use to train, test or improve any AI/ML model (motion datasets, pose estimators, generative video, embeddings) | **No** | Mixamo Additional Terms §1. Mixamo's output must not feed any AI pipeline, even for "testing". |
| Credit / attribution | **Not required** (community FAQ); recommended as a courtesy note in the video description / project record, not as an on-screen credit | Community FAQ; official FAQ does not require it either. |
| Team members on the project using the files | **Allowed** (project team only; not customers/non-team members) | Community FAQ. |
| Age / region | Account must be an eligible personal Adobe ID (not Enterprise/Federated; not China country code). No Mixamo-specific age rule found. | Official FAQ. |

**Licence verdict for Film 003: clean.** A monetised, modified, combined, rendered YouTube film is exactly the permitted use. Two operational rules follow:

1. **Raw-asset hygiene.** Keep downloaded `.fbx`/`.glb` files in a local, git-ignored folder (e.g. `power-bill/assets-licensed/mixamo/`, outside any public repo, never in `public/` or a release zip). If the Filmcraft/remotion repo is public, committing Mixamo meshes (or converted GLBs, or a `three.js` example model such as `Soldier.glb`/`Xbot.glb`/`Michelle.glb`, which are Mixamo-derived — see §5) would itself be raw-file redistribution. Render only to MP4; record the licence URL + fetch date in the project log.
2. **No AI contact.** The film's "no AI generation" rule is compatible with Mixamo (its library is mocap, its auto-rigger is a conventional algorithmic rigger, not a generative model). Do not feed Mixamo output into any model-training or evaluation step.

*Not legal advice; confidence High on the in-film permission, Medium-High on the §3.6 "modification" reading because Adobe's Mixamo FAQ does not itself use the word "modify" and the mapping of Mixamo content to General Terms "Content Files" is supported by Adobe community experts (Dec 2026) rather than by an explicit Mixamo-labelled licence clause.*

---

## 2. What is on offer (catalogue as of Dec 2026)

### 2.1 Headline numbers

| Item | Number | Source / note |
|---|---|---|
| Built-in characters | **114** (37–112 bones each) | `characters.csv` of the 2026 mirror (metadata only). |
| Characters covering the standard 65-joint animation rig | **97 / 114** | Same. The other 17 use reduced rigs (43–67 bones, usually fewer finger joints) or non-standard names: Aciana, Aiden, Alexis, Alpha, Castle Guard 01, Castle Guard 02, Doozy, Maw J Laygo, Mousey, Mremireh O Desbiens, Mutant, Peasant Man, Prisoner B Styperek, Timmy, Wizard, Zlorp, Zombiegirl W Kurniawan. |
| Characters with a numbered bone namespace in the raw export (`mixamorig1:` instead of `mixamorig:`) | 27 of 114 in the mirror; 4 with non-standard prefixes | Mirror README; retargeting pitfall — the mirror's `character_refined/` fixes it by rewriting the prefix. |
| Animation files | **2,446** = **2,317 moving clips** + **129 single-pose / static clips** | Mirror README (computed by decoding curves; largest static range 0.024, smallest moving 1.115). |
| Live list entries, 30 Nov 2026 | **2,484** "including motion packs" | SHIFT magazine, 2026-12-01 (counted on mixamo.com). Consistent with 2,446 files + MotionPack bundle entries. |
| Skeleton | One uniform **65-joint `mixamorig` rig** in every clip (hips/spine/neck/head; both arms with four-joint fingers; both legs with toes) | Mirror README; `animation_bones.json`. |
| Clip length | **8–1,884 keyframes** at 30 fps (≈0.27 s to ≈62.8 s); most acting clips 1.5–45 s | `metadata.csv` frames column. |
| Motion-ID batch date | All **2,117** UUIDv1 motion IDs = **2015-02-21 01:56:02 UTC** | Decoded by me from `metadata.csv`; indicates a single 2015 registration batch. |
| Facial / blendshape / lip-sync clips | **0** clips labelled facial/blendshape/expression/morph | Keyword scan of all 2,446 descriptions; corroborated by Adobe Community (Oct 2020): "Adobe removed the blendshape work flow from Fuse when they split the Mixamo server" and `FaceShapeDrivers` README: "As of late 2020, Mixamo's servers no longer export blendshapes with characters". |
| Format of library exports | Binary FBX (mirror: FBX 7.7 / `fbx7_2019`), 30 fps, animation clips = skeleton + curves, no mesh | Mirror README (export API `format=fbx7_2019`, `skin=false` for animations, `skin=true` for characters). |

### 2.2 Characters

The built-in set is a fixed back-catalogue, not a character creator. The 2026 mirror lists 114 names; they fall into four groups:

- **Semi-realistic human sample characters** (the ones relevant to Film 003): Remy, Michelle, Amy, Maria (and "Maria W/Prop"), Sophie, Josh, Aj, Alex, Shannon, Megan, Kate, Louise, Roth, Romero, Steve, David, Olivia, Elizabeth, James, Leonard, Abe, Ortiz, Jolleen, Jennifer, etc. They are game-style humans of mixed age/gender, each a single skinned mesh with textures and a standard rig. **Remy** (67 bones, covers the 65-joint rig) is tagged "Male / Human / Realistic" on a 2023 mod.io listing (https://mod.io/g/bonelab/m/remy-from-mixamo) and was picked in a 2021 Maya tutorial as "the most human-looking" of the built-ins; a Sketchfab mirror lists it at **35.2k triangles / 19.4k vertices** (https://sketchfab.com/3d-models/remy-f3699e40ec9c4b85b8e5aa7f38603a51). The Mixamo landing page itself pitches the range as "From realistic to cartoon, fantasy to sci-fi".
- **Mannequins / test rigs**: X Bot, Y Bot, Mannequin, Dummy, Passive Marker Man — clean, untextured or flat-coloured; useful for motion tests, not for Zack-style shots.
- **Game / fantasy / sci-fi / horror characters**: Paladin J Nordstrom (and w/Prop), Knight D Pelegrini, Wizard, Ninja, Pirate By P. Konstantinov, Swat, Swat Guy, Gas Mask, Alien Soldier, Crypto, Exo Gray/Red, The Boss, Racer, Vanguard By T. Choonyung, Brute, Big Vegas, Sporty Granny, Peasant Man/Peasant Girl, Goblin D Shareyko, Zombie/Zombiegirl/Skeletonzombie/Warzombie, Vampire A Lusth, Mutant, and cartoon/creature characters such as Morak, Zlorp, Maynard, Doozy, Mousey, Timmy, Warrok W Kurniawan.
- **Community-era authored characters**: names carry the original author, e.g. "Kaya", "Akai E Espiritu", "Erika Archer", "Ely By K.Atienza", "Dreyar By M.Aure", "Ganfaul M Aure", "Medea By M. Arrebola", "Paladin J Nordstrom", "Pumpkinhulk L Shaw", "Warrok W Kurniawan", "Vanguard By T. Choonyung". These date from Mixamo's pre-Adobe community marketplace.

**Are uploads still accepted?** Two different things:

- **Uploading your own character for auto-rigging: yes, still the documented workflow.** The Adobe help page "Upload and rig 3D characters with Mixamo" (last updated 2021, still linked from mixamo.com) has you log in, click **Upload Character**, upload FBX / OBJ / ZIP (FBX with "embed media" for textures; OBJ needs `.obj` + `.mtl` + textures zipped), place markers, then auto-rig and download. 2026 guides (TerryL 10 Dec 2026; Merustack 10 Dec 2026; TURNA 28 Oct 2026; SHIFT 1 Dec 2026) describe the same flow as current. Constraints from the official FAQ: bipedal humanoid only, distinguishable head/body/arms/legs, no large extra appendages/props/wings/tails, neutral pose, no helper objects/cameras, no floating parts, centred at origin, clean mesh. Formats: FBX, OBJ, ZIP; already-rigged characters FBX only. Only the last character is kept on the server. Confidence High for the documented workflow, Medium that every step works flawlessly today given the 2025–26 outage history.
- **Adding new characters to the public built-in library: no evidence this is possible in 2026.** The library is a fixed set of 114 with many 2010–2014 author credits and no new additions reported; Adobe's upload flow is for rigging your own character for your own use. Treat the built-in 114 as final. Confidence Medium-High.

**Are they all Adobe-original?** No. Many are credited to individual artists (see above) from the community era and are now offered under Adobe's Mixamo terms; some (X Bot/Y Bot/Mannequin) are Mixamo's own test rigs. Whoever authored them, **the licence that matters today is Adobe's Mixamo terms** (see §1.2). Confidence High.

### 2.3 Animation library — size, strengths, gaps

Counting `metadata.csv` rows whose prompt+description contains each keyword (one clip can match several; this is a keyword census, not a category taxonomy):

| Theme | Clips | Examples relevant to Film 003 (frames at 30 fps → seconds) |
|---|---:|---|
| Locomotion (walk / run / jog / sprint) | walk **318**, run **224**, jog 19, sprint 20 | `Walking`-family, `Walking While Texting` (121 f, 4.0 s), `Texting And Walking` (100 f, 3.3 s), `Ascending Stairs` (42 f), `Stand Up — Standing Up From Seated Position` (146 f, 4.9 s) |
| Idle / standing / sitting | idle **308** (210 with "idle" in the title), sit **185** | `Idle — Standing Idle` (251/251/301 f), `Unarmed Idle — Standing Idle - Loop` (58 f, 1.9 s), `Unarmed Idle 01 — Standing Idle Unarmed` (154 f, 5.1 s), `Sitting Idle — Sitting Still In A Chair` (90 f, 3.0 s), `Sitting Idle — Sitting In Chair Hands Resting On Thighs` (193 f, 6.4 s), `Sitting Idle — Sitting With Breathing Idle` (130 f), `Standing W/Briefcase Idle — Standing Idle Holding Suitcase` (419/431 f), `Bored — Standing Around Bored Idle` (321 f, 10.7 s), `Leaning — Leaning Square Against A Wall With One Leg Up` (101 f) |
| Desk / phone / modern daily activity | phone **11**, text **4**, typing 3, tablet 1, writing 1, drink 4 | **`Typing — Sitting At A Computer And Typing` (495 f, 16.5 s)**, `Sit To Type` (37 f), `Type To Sit` (29 f), `Texting — Standing Texting On Phone` (557 f, 18.6 s), **`Texting While Standing — Texting On A Smart Phone While Standing` (708 f, 23.6 s)**, `Talking — Male Talking On The Cell Phone` (145 f, 4.8 s), `Talking On Phone — Female Standing Talking On Phone` (1166 f, 38.9 s), `Talking On A Cell Phone — Male Standing…` (1118 f), `Pacing And Talking On A Phone` (1186 f), `Standing Using Touchscreen Tablet — Female Using Touchscreen Tablet` (995 f, 33.2 s), `Writing — Male Writing While Seated` (151 f, 5.0 s), `Drinking — Male Drinking` (267 f, 8.9 s), `Bartending — Pouring And Serving Drinks` (408 f) |
| Conversation gestures (body only) | talk **15** | `Talking — General Conversation` (309 f, 10.3 s), `Talking — Asking A Question` (156 f, 5.2 s), `…Asking A Question With One Hand` (114 f), `…With Two Hands` (140 f), `Talking — Talking Finding Something Funny` (179 f), `Talking — Male Talking While Seated` (151 f), `Sitting Talking — Sitting And Talking To Another Person` (1323 f, 44.1 s), `Talking At Watercooler — Having A Chat At The Watercooler` (1338 f) — **no lip-sync/visemes; body and head only** |
| Pointing / shrugs / nods / head shakes | point **12**, shrug **3**, nod **7**, head-shake 5 | `Pointing — Pointing With Arm Bent` (84 f, 2.8 s), `Pointing — Pointing While Seated` (104 f), `Pointing — Pointing Behind With Thumb` (109 f), `Pointing Forward — Looking Down Then Pointing Forward` (142 f, 4.7 s), `Sitting And Pointing — Sitting And Pointing Forward` (91 f, 3.0 s), `Angry Point` (74 f), `Shrugging — Shoulder Shrug` (61 f, 2.0 s), `Head Nod Yes — Nodding Head Yes` (79 f), `Thoughtful Head Nod` (89 f), `Sarcastic Head Nod` (71 f), `Annoyed Head Shake — Shaking Head No Annoyed` (78 f, 2.6 s), `Thoughtful Head Shake` (93 f) |
| Broad "Zack-style" reactions (body acting) | laugh 2, cry 2, angry 8, sad 12, terrified 1, surprise 5, think 1, frustrated 1 | **`Sitting Laughing — Sitting While Laughing` (251 f, 8.4 s)**, `Laughing — Laughing Standing` (294 f, 9.8 s), `Sitting Disbelief — Sitting Disbelief With Hands On Head` (159 f, 5.3 s), `Sitting Disbelief — Sitting In Disbelief With Head Back` (144 f, 4.8 s), `…Head Forward` (140 f), **`Agony — Agony Holding The Head` (112 f, 3.7 s)**, `Defeated — Showing Frustration After A Loss` (203 f, 6.8 s), `Defeat — Covering Face In Shame After Defeat` (220 f), `Scared — Surprised Jumping Out Of Seat` (303 f, 10.1 s), `Reacting — Being Surprised And Looking Right` (111 f, 3.7 s), `Surprised — Finding Something And Wiggling Fingers` (121 f), `Terrified — Being Terrified While Standing` (601 f, 20.0 s), `Thinking — Thinking While Standing` (128 f, 4.3 s), `Angry — Standing Angrily` (576 f, 19.2 s), `Sitting Angry — Sitting Slightly Aggravated` (105 f) / `Sitting Highly Aggravated` (84 f, 101 f), `Sitting Yell — Short Yell Sitting Back / Forward / Up` (60–72 f), `Yelling While Standing` (122–166 f), `Relieved Sigh — Sighing In Relief` (91 f, 3.0 s), `Yawn — Big Yawn While Standing` (251 f), `Crying — Crying And Rubbing Eyes` (222 f), `Sad Idle` (81–121 f), `Cheering — Male Cheering With Two Fists Pump` (427 f) |
| Combat / weapons / fantasy / dance / sport (filler) | sword 113, rifle 223, pistol 37, punch 58, kick 79, dance 96, jump 116, crouch 165, fall 68 | — e.g. `Shoved Reaction With Spin — Reaction To Getting Clipped While Walking Unaware` (268 f, 8.9 s) is real, as are `Shove Reaction`, `Standing Reaction To Shove` — but most of this group is unusable for a power-bill film |
| **Not present** | facial 0, blendshape 0, morph 0, expression 0, kitchen 0, cook 0, bill/money/cash 0, pay 0, paper 0 | No facial animation, no lip-sync, no prop-driven choreography (using a kettle, opening a bill, holding a pen with IK to paper). Props such as the phone, laptop, chair, desk, glass or bill must be added by us and aligned by hand to the body pose. |

**Quality of the motion:** third-party 2026 assessments are consistent: the mocap is genuinely good for standard actions — School of Motion (24 Jul 2026): "The motion capture data holds up well in explainer videos, broadcast work, and even some commercial use cases… curated for practical use rather than padding numbers"; "Clean FBX export"; but also "Mixamo characters and animations are recognizable to anyone who uses the platform regularly… Best used as a starting point… rather than final high-end commercial work", "Animation blending and transitioning require additional work in your 3D software", "hasn't seen significant expansion in recent years." The elapsed-time caveat: it is 2014–15 mocap, baked at 30 fps, with no facial layer and no modern thumb-typing precision.

### 2.4 Download formats, settings and retargeting

Per Adobe's "Upload and rig 3D characters" help page as quoted by multiple independent 2026 guides (TerryL 10 Dec 2026; teachmefirstcomic 25 Sep 2026; UINIGE docs; Kybernetik Animancer docs; glbviewer 11 Nov 2026). *I could not fetch the Adobe help page body directly (403 from this machine); the settings are corroborated by 5+ independent sources.*

| Setting | Options | Recommended for Film 003 |
|---|---|---|
| **Format** | FBX Binary (`.fbx`); FBX for Unity; FBX for Unreal Engine; Collada (`.dae`). **No glTF/GLB export** (several 2026 SEO pages claim "glTF", which is wrong) | **FBX Binary** |
| **Skin** | With Skin / Without Skin | Character once, **With Skin**; each animation **Without Skin** (skeleton + curves only) |
| **Pose** (character only) | T-pose / current pose | **T-Pose** for the base character |
| **Frames per second** | 24 / 30 / 60 | **30** (matches Remotion; 60 only if slow-motion is ever needed) |
| **Keyframe Reduction** | none / uniform / non-uniform (linear/adaptive) | **none** (keep all baked keys; clips are short) |
| **In Place** (on locomotion clips) | off = root travels; on = on-the-spot | On for anything we place in a set; off only if the character must walk across frame with root motion and we align the camera to it |
| **Trim / Mirror / Overdrive / Character Arm-Space / Head Turn / Target Height** | Interactive sliders before download | Trim to the acting beat (1.5–4 s); Mirror for variety; Arm-Space up if arms clip a torso; Overdrive slightly for energy |

**Retargeting:**

- **Inside the Mixamo family** it is essentially automatic: every animation uses the same 65-joint `mixamorig` skeleton, so any clip drives any of the 97 standard-rig characters with no remapping. The 13 reduced-rig characters still accept all clips, with the missing finger joints simply receiving no data.
- **Proportions matter.** `easy-mixamo` (MIT, 2026) warns that animations should be downloaded **with the target character selected** in Mixamo; clips authored on a different character have different bone proportions and the tool refuses to build rather than retarget them. In practice: select Remy, then download Remy's clips; select Michelle, then download Michelle's clips.
- **Outside the family** (MakeHuman, Rocketbox, Quaternius) requires real retargeting (bone mapping or a humanoid retargeter; Blender/Rigify, three.js manual mapping, or commercial tools). Not turnkey.
- **Custom characters** can be uploaded for Mixamo auto-rigging (FBX/OBJ/ZIP), but only bipedal humanoids in neutral pose without large appendages; only the last character is kept on the server.

---

## 3. Integration feasibility in our hand-coded stack

### 3.1 What the local machine and repo actually have (read-only checks, 25 Dec 2026)

| Component | Observed | Consequence |
|---|---|---|
| Node / Python | Node **v22.23.2**, Python **3.11.9** | Fine for Remotion and any Node/Python converter. |
| GPU | NVIDIA GeForce RTX 3060 Laptop GPU, **6144 MiB**, driver 610.47 (0 MiB in use at check) | Ample for 1–2 skinned characters; 6 GB is the budget ceiling. |
| Chrome | Installed (`C:\Program Files\Google\Chrome\Application\chrome.exe`) | Headless rendering already works for the project. |
| Blender | **Not installed** (`Get-Command blender` empty) | Blender-headless conversion needs an install (~1 GB). Not needed for the Three.js runtime. |
| FFmpeg | **Not on PATH** | Pre-existing shared blocker (already flagged in T4); Remotion's bundled binary must be exposed. |
| Free disk on C: | **10,284,883,968 bytes (≈9.6 GiB / 10.3 GB)** at check (T4 measured 9.8 GB earlier the same day) | Tight: a Blender install (~1 GB+), raw FBX/GLB assets, caches and renders must be managed; keep Mixamo assets small (a character + 8 clips ≈ 60–120 MB raw; GLB similar). |
| `projects/remotion/package.json` | `three@0.178.0`, `@remotion/three@4.0.536`, `@react-three/fiber@9.2.0`, `@react-three/drei@10.7.9`, `@react-three/postprocessing@3.0.4`, `postprocessing@6.39.5`, `remotion@^4.0.536` | **The whole 3D/Remotion stack is already installed.** |
| `node_modules/three/examples/jsm` | `GLTFLoader.js` and `SkeletonUtils.js` present (three r178) | No new runtime dependency needed for GLB loading + skinned cloning. |
| Existing code | `src/compositions/AssetStage.tsx` already imports `useGLTF`, `SkeletonUtils.clone`, creates a `THREE.AnimationMixer` per cloned instance and drives it; `ModelSetStage.tsx`, `StreetStage.tsx`, `KitInstances.tsx` also reference `GLTFLoader`/`SkinnedMesh` | A working "clone skinned GLB → per-instance mixer → deterministic frame time" pattern already exists in the codebase to copy. |

### 3.2 Download → convert → GLB pipeline

Mixamo hands out **one FBX per animation** (plus one skinned character FBX). Three.js wants GLB (or FBX via `FBXLoader`, which exists but is the less-travelled path for Mixamo binary FBX 7.7). Two realistic conversion routes on this laptop:

| | **Option A — Blender headless (recommended)** | **Option B — no Blender (`fbx2gltf` + merge)** |
|---|---|---|
| Tooling | Blender **4.2 LTS or newer** (not installed; ~1 GB; `winget` or portable zip) + a script. Two ready-made MIT scripts exist: `ard0x10/easy-mixamo` (2026; folder in → one GLB out; auto-detects the skinned FBX; merges clips; scales to target height; strips horizontal root motion; verifies every bone/frame to 0.1 mm; runs `blender --background`) and `m-danya/godot-mixamo-glb-generator` (2025; `blender --background --python main.py -- --model character.fbx --animations … --output out.glb`). For our use, either can be adapted (or a ~60-line `bpy` script written) and the `mixamorig:` prefix kept. | `npm i fbx2gltf` (wraps the prebuilt Windows `FBX2glTF.exe`, version **0.9.7**, last release ~2020, BSD-3; repo `facebookincubator/FBX2glTF` still online but not actively developed) → `FBX2glTF --binary -i clip.fbx -o clip.glb` per file; then either (a) merge clips with `gltf-transform animation-merge --base char.glb --sources clip1.glb clip2.glb … -o merged.glb`, or (b) load `char.glb` + each `clip.glb` in three.js and play the clip from the second GLB on the first character's mixer (tracks bind by matching `mixamorig…` node names). |
| Fits our "Three.js/Remotion/Python/numpy" stack? | Blender is used **only as an offline converter**, never in the render path — but it is an extra tool outside the stated stack and needs owner sign-off (same question T5 raised for the MakeHuman/MPFB engine). | Fully Node/Python; no new GUI tool. |
| Maturity / risk | Blender's glTF exporter is the reference implementation; handles 4.4+ slotted actions, NLA tracks, scale and action naming. Pitfalls are known and documented (see §3.6). | FBX2glTF is 5+ years old (FBX SDK 2019.2); handles skeletal animation and baking; needs validation on Mixamo "FBX Binary" files; can produce huge uncompressed animation tracks unless pruned; no material fix-up. |
| Disk / time cost | ~1–1.5 GB install; seconds per build; deterministic. | ~30–80 MB npm package; seconds per file. |
| Recommendation | **First choice if the owner allows a conversion-only tool.** | **Fallback / first spike** to prove the pipeline in 1–2 hours without installing anything large. |

**What the conversion must produce (either route):** a single GLB per character containing the skinned mesh, embedded textures and **all needed animation clips as separately named AnimationClips**; metric scale (character ≈1.70–1.80 m); feet at y=0; facing +Z or −Z consistently; node names matching across any companion clips; `mixamorig` bone names preserved.

**Blender pitfalls documented by `easy-mixamo` (read from its README, 2026) — expect these in any Blender path:**

1. Mixamo FBX carries a 0.01 unit scale; imported characters come out **~4.6 m tall** in Blender units — scale to ~1.75 m and apply transforms.
2. Autogenerated action names look like `Armature|mixamo.com|Base Layer` (`|` and `:` are illegal in Windows filenames) — rename actions before export.
3. Blender 4.4+ **slotted actions**: assigning `animation_data.action` is not enough; `action_slot` must be set or the action drives nothing.
4. Renaming bones (e.g. stripping `mixamorig:`) detaches animation channels except on the currently assigned action — sample/export before renaming, or keep the prefix for three.js.
5. Mixamo wires the diffuse texture into the alpha input as well → exporters mark the material `alphaMode: BLEND` even when the texture is fully opaque (transparent pass, sorting artefacts). Fix in post or in three.js.
6. Mixamo materials are **double-sided**; switching to single-sided produces holes in hair/cloth cards.
7. Mixamo exports 15–20 *connected* bones; the animation rig's joints sit fractions of a millimetre from the skinned rig's, so naive re-solving fails. Leaf/tip bones (`HeadTop_End`, `*Index4`, `*ToeBase_End`) are re-derived on each download and can differ by up to 50 % between two downloads of the same character — never compare skeletons by those.
8. `--rest auto` (bind to the animation FBX rest pose) is the safe default; shape-keyed custom meshes must keep the bind pose.

### 3.3 Three.js / Remotion runtime recipe

The runtime is straightforward with the packages already installed:

- Load the character GLB once with `GLTFLoader` / `useGLTF` (drei) and cache it. Add `gltf.scene` to the stage.
- Create **one `THREE.AnimationMixer` per character instance**; for duplicates (not needed for 2 characters) use `SkeletonUtils.clone(gltf.scene)` — plain `.clone()` leaves the copy pointing at the original skeleton and it will not animate (three.js docs; paprika3d 2026; the existing `AssetStage.tsx` already does `skeletonClone` + per-instance mixer).
- **Make animation a pure function of the Remotion frame.** Do not use `useFrame`/wall-clock delta. Per frame: choose the clip, compute `t = (frame - clipStartFrame)/fps`, then `action.time = t; mixer.setTime(t)` (or `mixer.update(dt)` inside an R3F `useFrame`/`useLayoutEffect` that runs once per rendered frame with a fixed dt of `frame/fps`). Remotion's `<ThreeCanvas>` sets R3F's `frameloop="never"`, draws after children commit each Remotion frame and uses `useCurrentFrame()` as the clock; animate everything from `frame`. Children `<Sequence>` inside the canvas need `layout="none"`.
- Set `frustumCulled = false` on skinned meshes (their rest-pose bounding box can be outside the animated pose, making the mesh vanish when the bone root moves), or recompute the bounding sphere.
- Clip switching: `action.reset().play()`, `crossFadeTo(next, 0.15–0.25, true)` or simply hard-cut on the snap-zoom (Zack cuts hide the pose change). For a one-shot reaction, `setLoop(THREE.LoopOnce)` and `clampWhenFinished = true`.
- Render with **`--gl=angle`** (Remotion 4.0.536; GPU is not enabled by default in headless Chromium — Remotion docs "Using the GPU": "in headless mode, Chromium disables the GPU"; Remotion 5.0 makes `angle` the default, we are on 4.x). Chrome on this machine is a desktop Chrome install, so ANGLE/D3D11 can be used.
- Keep `ThreeCanvas width={width} height={height}` from `useVideoConfig()`.

Minimal shape (pseudo-code, to be adapted to the repo's R3F style):

```tsx
const gltf = useGLTF(staticFile('_licensed/mixamo/remy.glb')); // git-ignored folder
const mixer = useMemo(() => new THREE.AnimationMixer(gltf.scene), [gltf.scene]);
const action = useMemo(() => mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, 'Sitting Disbelief')), [mixer]);
useLayoutEffect(() => {
  gltf.scene.traverse(o => { if ((o as THREE.SkinnedMesh).isSkinnedMesh) o.frustumCulled = false; });
  action.setLoop(THREE.LoopOnce, 1); action.clampWhenFinished = true; action.play();
}, []);
// inside a component under <ThreeCanvas>, called once per Remotion frame:
const t = Math.max(0, Math.min(action.getClip().duration, (frame - shotStart) / fps));
mixer.setTime(t); // deterministic seek — no wall-clock
```

### 3.4 Making Mixamo characters read "cinematic", not plastic / 2014-game

Mixamo store characters ship as **diffuse + normal + specular** maps (per a 2024 Blender write-up of "Megan"/Ch22: two materials — body and hair — each with Diffuse, Glossiness/Specular and Normal; metallic should be 0; the gloss is often "unnaturally intense" and has to be reduced by darkening the specular map; a 2017 Unity thread notes Fuse exports AO/BaseColor/Metallic/Normal/Roughness while **"the Mixamo store only exports Diffuse, Normal and Specular"**). The store assets also have known quirks: eyelashes/eyebrows/hair need alpha-cutout rather than opaque rendering (Unity threads 2016–2022), and the eyes are not a separate material on some characters, so they inherit body roughness and look dead. Concretely, in three.js:

| Problem | Fix in our renderer | Effort |
|---|---|---|
| Plastic sheen / wet-looking skin | Replace imported `MeshStandardMaterial` with `MeshPhysicalMaterial`: `metalness = 0`; cloth roughness 0.65–0.85; skin roughness ≈0.45–0.6 (not 0.2–0.3); `specularIntensity` 0.35–0.5; optional low `sheen` (0.2–0.4, roughness 0.6) on cloth for fabric edge glow; add fine noise to roughnessMap so highlights break up | Low (one `traverse` + material factory) |
| Dead or overly glossy eyes | Separate eye material: roughness 0.05–0.15, `envMapIntensity` 1–1.5, clearcoat 1 if geometry allows; otherwise accept medium shots only | Medium (needs mesh/material split or UV mask) |
| Hair / eyelash cards render as solid slabs or holes | `alphaTest ≈ 0.35–0.5`, `transparent: false` (cutout, not blend), `side: DoubleSide` for hair cards, `FrontSide` for body; strip bogus alpha link where texture is opaque | Low |
| Alpha `BLEND` on whole character (transparent sort issues, overdraw) | Post-process the GLB (gltf-transform) or override `material.transparent=false; material.depthWrite=true` in code after checking the texture's alpha range | Low |
| Recognisably "default Mixamo" wardrobe | Recolour the diffuse texture (shirt → Zack-friendly saturated red/teal/yellow, neutral trousers) with a canvas/Python pass; optionally print the in-world brand ("ZACK D FILMS"-style) on the tee via a texture decal, matching 03 §2.5 item 9 | Medium (one-off per character) |
| "Same lighting as the game" look | IBL environment (`RoomEnvironment`/PMREM or a small procedural HDRI) + large soft key (area/rect light or shadow-casting directional, 1 shadow light max) + **warm rim from behind-left** + cool low fill; ACESFilmic or AgX tone mapping, sRGB output; put the character in one of 03 §4.2's lighting families — high-key clean kitchen (brightness 130–160) for the hook, low-key warm practical + cool night window for the landing | Medium (reuses existing stage lights) |
| Flat/clean face in close-up | **Do not shoot close-ups.** Frame waist-up or knees-up (35–50 mm equivalent, phone-like); put captions across the chest at 77.5–78.4 % H; keep the face in the upper ~60 % of frame; let the 2–3 s duration and moving camera hide the static face | Low (framing rule) |
| Emotion that the face cannot act | Carry the beat with body clips (`Agony — Agony Holding The Head`, `Sitting Disbelief With Hands On Head`, `Defeated`, `Shrugging`), a snap zoom (FOV or dolly 1.0→1.10 in 6–8 frames), and Zack's in-world graphics (red down-arrow, "$29.4B" counter, lightning/spark icon, dark-impact flash) synced to the beat — the reference already does this over real faces | Low–Medium |
| "Doll" mismatch with Zack's caricature style | Accept it, or lean into it: push saturation, soften contrast in shadow with a warm grade, bloom threshold ~0.8/strength ~0.35–0.6 + halation 0.15–0.25, DOF bokeh 2–4, vignette 0.12–0.22, fine grain (03 P1.1 starting values, all unmeasured) | Low (existing post chain) |

### 3.5 Performance with motion blur at 1080×1920 in headless Chrome

- **Geometry/rig cost is negligible here.** Remy is ~35k triangles and 67 bones. Independent 2026 benchmarking (Dariusz Parys, 13 Nov 2026) shows three.js skinned-mesh CPU cost scales with **bones × characters** (48-bone rigs at 400 characters ≈ 16.6 ms/frame; 12-bone at 400 ≈ 5 ms) — i.e. a 65-bone character at 1–2 copies is low-single-digit milliseconds of mixer/skeleton work per sub-frame. The three.js forum's 100–1000 skinned-mesh thread (2023) agrees: CPU (`AnimationMixer.update`, `updateMatrixWorld`, `projectObject`), not triangles, is the bottleneck at scale; at our scale it is noise.
- **Shadow-casting point lights are the hidden multiplier.** The same benchmark: a shadow-casting point light took draw calls from ~425 to ~2,915 at 400 characters (six cube faces). Rule: **≤1 shadow-casting light**, prefer one directional shadow (or baked contact-shadow blob under feet), instancing only for set props.
- **Motion blur must be accumulated inside the canvas, not by extra Chrome screenshots.** In Remotion 4.x each rendered frame costs one headless-Chrome screenshot (typ. hundreds of ms); 4–6 sub-frames via extra Remotion frames would multiply that. Instead, on fast-reframe/impact frames only, render the WebGL scene N=3–6 times at `t − k·(shutter/30)` and accumulate into a float/half-res buffer or blend with weights in a full-screen pass before the single screenshot. The 05 plan already budgets "4 sub-frames only on the few snap-reframe windows (~1.5–2.5 s total) and velocity-blur/draft elsewhere". For a single character this is a handful of extra WebGL draws (each a few ms on the RTX 3060), not extra screenshots.
- **Headless GPU:** pass `--gl=angle` to `remotion render` on Remotion 4.0.536 so ANGLE/D3D11 uses the RTX 3060 instead of SwiftShader; verify the renderer string once (`WEBGL_debug_renderer_info`) in a probe composition. (T4 already notes ANGLE `d3d11` is the Windows default for GPU-enabled Puppeteer stacks.)
- **VRAM/RAM:** the character with a few 1–2K textures is tens of MB of VRAM; the 6 GB / 16 GB budget is dominated by the rest of the stage (post chain, textures, other assets), not by 1–2 Mixamo characters. Do not run VoxCPM2 while rendering (05 #14).
- **Status:** **no benchmark was run** (no assets downloaded). Confidence **Low/unverified** on absolute s/frame; **Medium-High** (from scaling data) that the character layer adds negligible cost relative to the existing scene if the shadow-light rule is respected.

### 3.6 Known issues checklist (Mixamo → GLB → three.js/Remotion)

| Symptom / issue | Cause | Fix |
|---|---|---|
| Character frozen in **T-pose** | No action playing / mixer not updated / using `useFrame` with Remotion's `frameloop="never"` / clip not found by name | Play an action; call `mixer.setTime(t)` (or `mixer.update(0)`) once per Remotion frame; log `gltf.animations.map(a => a.name + ' ' + a.duration)` — Blender-exported names may not equal the downloaded file names |
| Character **~100× too big / tiny** | Mixamo is in cm (Blender armature scale 0.01); "characters are around 4.6 m tall in Blender units" (easy-mixamo) | Scale to 1.70–1.80 m at conversion or wrap in a group with `scale.setScalar(...)`; verify with a 1.8 m reference box |
| Character **snaps back / slides** after a locomotion clip | Root motion in the Hips track vs `In Place` off; Bay root at origin | Tick **In Place** before download, or strip horizontal Hips translation in Blender; keep vertical Hips motion |
| **Bones don't bind** / clip plays but mesh does not deform | Bone namespace mismatch (`mixamorig1:` vs `mixamorig:` — 27 of 114 characters in the mirror; 4 non-standard), or GLTFLoader name sanitisation (`:` stripped) between separately converted files | Convert character and clips with the same tool and keep names consistent; use characters from the 97 standard-rig set; merge into one GLB so tracks bind by node index/name within one file |
| **Missing fingers motion** on a character | 13 characters have reduced rigs (43–64 bones) | Pick standard-rig characters for hero shots; fine for far shots |
| **Transparent / sorting artefacts** or wrong alpha | `alphaMode: BLEND` from Mixamo's diffuse-alpha wiring | Cutout (`alphaTest`) or strip alpha connection; post-process GLB |
| **Holes in hair/cloth** | Single-sided rendering of double-sided Mixamo materials | `DoubleSide` on hair/cloth; or leave double-sided |
| **Glossy/plastic** skin and clothes | Specular/gloss map too hot; metallic left non-zero; eyes sharing body material | See §3.4: metallic 0, roughness remap, separate eyes |
| **No facial expressions / mouth does not move** | Mixamo has no blendshapes since late 2020 and no facial clips | Do not write lip-sync or face-acting shots; use body reactions + graphics; or add visemes manually in Blender (expensive, not budgeted) |
| **Download fails** "Too many requests" / "Something went wrong" | Service outages (Jun 2025 etc.), rate limiting | Retry later; download early; keep local archive; never depend on live downloads during render week |
| Large texturing/memory spike on a heavy custom upload | Mixamo preview is WebGL; dense meshes freeze Chrome (TerryL 2026) | Not relevant unless uploading custom characters; decimate/resize first |
| **Blender**: action silently empty after export | 4.4+ slotted action not assigned; bones renamed before sampling | Use a maintained script (`easy-mixamo`) or follow its pitfalls list |

---

## 4. Honest quality assessment vs the 2026 Zack reference

### 4.1 What Zack's characters actually look like (viewed directly this session)

I inspected four 2026 contact sheets tile by tile: `l6wc3_g3phc` (airplane lavatory / "No Smoking" / ashtray), `8H_kI3jisUc` ("Take Home Test"), `2n5x7gSqNYE` (lunch queue / "93% would get lunch"), and `zHEC3ojOCA0` (beaver game / "Five Nights at Freddy's" — includes human characters in the 2026 style alongside the animatronic animals).

- **Style:** smooth, clean, **stylised 3D-cartoon people with doll-like, slightly waxy skin**, big readable eyes, sculpted hair clumps, caricatured faces (the moustached man in the orange tee in `l6wc3_g3phc`; the thin, bespectacled man in `zHEC3ojOCA0` at 20–21 s; the boy/girl leads in `2n5x7gSqNYE`). Wardrobes are simple, saturated and colour-coded (red tee, light-blue shirt, purple top); sets are high-key clean (bright white lavatory; saturated blue classroom/lunchroom; warm low-key desk scene).
- **Faces act.** In `l6wc3_g3phc` the man at 2 s and 10–14 s / 23–26 s has a hand on his chin thinking, talks with open mouth, raises eyebrows, looks sideways, holds a cigarette. In `zHEC3ojOCA0` the glasses man at 20–21 s points upward mid-idea with mouth open; at 8 s a woman gestures with both hands, mouth open; at 14–15 s a man has his hands pressed to his head. In `8H_kI3jisUc`, 2 s shows a woman in a pink top with a finger to her temple; 33 s a male teacher in a light-blue shirt gesturing. These are **expressive, caricatured, doll-like characters with animated faces and broad, legible poses**.
- **Framing:** medium and medium-close shots dominate — chest-up or waist-up, 1–4 s, shallow DOF in several, captions across the chest. Reaction faces are cut to as their own setup.
- **Implication:** the reference's human bar is not "photoreal humans"; it is **"appealing, clean, smooth, expressive 3D-cartoon people"**. That is a *style* bar rather than a polygon bar — and it is precisely the part Mixamo does not supply (neither the caricature/doll proportions nor the animated face).

### 4.2 What Mixamo supplies against that bar

| | 2026 Zack reference (viewed sheets) | Mixamo built-in realistic humans (Remy, Michelle, …) |
|---|---|---|
| Style | Stylised 3D-cartoon "doll" caricature; oversized readable eyes, sculpted hair, waxy-smooth skin | 2014–15 semi-realistic game characters; realistic proportions, normal-sized eyes, hair cards, diffuse/normal/spec textures (Remy ≈35.2k tris) |
| Face | Actively expressive: mouth shapes, brows, eye direction, thinking/smiling/shock | **Static mesh face. No blendshapes, no visemes, no facial animation clips.** Expression comes only from head bone pose and head-in-hands-type body clips |
| Body motion | Broad poses, snappy 1–4 s beats, cut on reaction | Competent 2014 mocap, full-body + fingers; good broad poses if you cherry-pick: `Agony (Holding The Head)`, `Sitting Disbelief (Hands On Head)`, `Defeated (Frustration After A Loss)`, `Scared (Surprised Jumping Out Of Seat)`, `Sitting Laughing`, `Shrugging`, `Sitting Angry`, `Sitting Yell`, `Pointing`, `Talking` gestures, `Typing`, `Texting While Standing` |
| Material read | Clean high-key surfaces, glossy cartoon skin, strong colour coding | Neutral diffuse realism that needs re-lighting/re-grading; raw import tends to look hot/glossy or flat depending on engine — "plastic 2014 game asset" if lit and framed carelessly |
| Wardrobe / identity | Designed characters, branded tees | Generic everyday clothes, several look "game NPC" / dated; recolouring the diffuse texture helps a lot |
| Crowds | Tinted duplicates, distant | `SkeletonUtils.clone` + tinted material works identically (one mixer per clone) — this is one place Mixamo is fully adequate |

### 4.3 Where Mixamo can pass, and where it fails

**Can plausibly pass (after look-dev in §3.4):**

- **Medium or medium-full shots** (waist-up to knees-up) of 1–2 s to 4 s, 1–2 characters, in a clean high-key or warm-practical set that we build, with a moving camera, captions at 77.5–78.4 % H, and the reaction carried by a body clip + snap zoom + in-world graphic.
- **Silent "witness" roles**: a homeowner sitting at the kitchen table looking at the bill/phone; an analyst typing at a desk who throws his hands to his head when the $29.4B / $337.83 figure lands; a commuter or operator standing, shrugging, shaking their head.
- **Back-of-head / over-the-shoulder / hands-and-forearm** shots (works with any character, hides the face).
- **Crowd duplicates / background figures** at distance, tinted to a single colour (as `DCfIq_FtpbE`, `rQ64SjmogKg`, `ubVMxzXaCcY` do).

**Will fail or look wrong:**

- **Tight close-ups of the face** (anything where the head fills more than ~35 % of the frame). The static, dated mesh face and realistic-but-not-photoreal shading will read as "2014 game cutscene" next to Zack's sculpted, expressive doll faces. This is exactly the failure 03 §6.6 predicted ("very low" for close-up face/skin/acting).
- **Characters who speak on screen** (no lip-sync, no visemes; mouth won't move).
- **Nuanced acting** (micro-expressions, crying, smirking, eye-line acting, "smug" or "shocked" looks) — the face is a mask; everything must be body pose + graphics.
- **Character-drama showcase** as in `bxVmMexAjII`, `IqXzCiuX2ck`, `l6wc3_g3phc` where faces carry half the runtime. Mixamo cannot be the centre of a film like that.
- **Style continuity with any stylised/cartoon elements** we build (e.g. a glowing cartoon bill or a lightning mascot next to a semi-realistic Remy) — visual language clash. Keep characters as the only "realistic" thing, or keep them rare.

### 4.4 Updated capability-ceiling estimate (compare 03 §6.6 / 05 §6.6)

| Element | 03/05 forecast without assets | With Mixamo (this review, untested) | Why |
|---|---|---|---|
| Stylised human characters, medium shot, broad poses, reaction | Low-medium ("doll/mannequin/primitive will read as toy/CG"); close-ups very low; overall "low" | **Medium for waist-up / medium-full 1–4 s silent beats after look-dev; still Low for chest-up or closer; unproven until a Stage 3 look test** | Real rigged, textured, mocap-driven humans with good body-reaction clips exist for free; the face and the 2014 style remain the ceiling |
| Crowd duplicates / distant people | Not separately rated | **Medium-High** | `SkeletonUtils.clone` + tinted material + shared skeleton is exactly what the reference's tinted crowd duplicates are |
| Close-up face acting | Very low | **Very low** (unchanged) | No blendshapes, no facial clips, dated face mesh |
| "Overall reads as a 2026 Zack frame in feed" | Moderate-high (no-character technical); low-moderate if characters attempted | **Slightly higher than "characters attempted with primitives"**: the film moves from "no humans at all" to "humans present in 2–3 supporting shots like 24/25 references"; still below a character-led Zack film | 2–3 good medium shots remove the "humans absent" format deviation at low cost; they do not make it a character drama |

**Bottom line on quality:** Mixamo moves the likely outcome for *medium supporting character shots* from "do not attempt" to "worth a one-day look test", and leaves *close-up face acting* exactly where it was. Whether that counts as "solving the biggest gap" depends on what the gap means: if it means "no human-like characters appear on screen at all, unlike 24/25 2026 references", Mixamo can plausibly fix that with 2–3 shots. If it means "match Zack's expressive, doll-like character craft", it does not.

---

## 5. Alternatives (and why they are second choice, or dead)

Checked 25 Dec 2026. Only options compatible with "no AI / no paid tools" are marked; paid ones are flagged.

| Source | Licence / cost | What you get | Fit for Film 003 / Three.js | Verdict |
|---|---|---|---|---|
| **Adobe Mixamo** | Free with personal Adobe ID; royalty-free commercial use; **no raw redistribution**; no AI/ML use (see §1) | 114 characters (≈20–25 usable semi-realistic humans, 97 on the standard 65-bone rig) + ≈2,317 motion clips (30 fps FBX, 65-joint rig): excellent body mocap, zero facial animation | FBX → GLB; works with `GLTFLoader` + `AnimationMixer`; needs look-dev | **Best available free character + mocap source; Partially useful overall (see §6)** |
| **Microsoft Rocketbox** | **MIT** (copyright notice must be kept; no attribution required beyond that; commercial OK; animations also MIT per the repo root and the first author's Nov 2026 statement) — free | **115 rigged avatars** (adults, children, 73 professions; 4 poly LODs, e.g. ~9.2k tris measured on one), **417 animations**, **facial blendshapes** (15 visemes, 48 FACS, ARKit-compatible since 2022); FBX + TGA (~10 GB source) | Repo archived Oct 2022 (read-only, still downloadable). `ch-bas/rocketbox-threejs` (12 Dec 2026) publishes optimised **GLB conversions + a three.js loader** for all 115 avatars (face shapes, animation, LODs). Look is "more than a decade old" (2010–15); textures need work; skeleton is library-specific for retargeting | **Best licence-clean fallback**: MIT, redistributable (with notice), facial blendshapes, ready three.js conversion — but older look and heavier download than Mixamo. https://github.com/microsoft/Microsoft-Rocketbox |
| **MakeHuman / MPFB2** | CC0 data/assets; GPL tools; free; AI-free | Parametric human generator; asset packs; expressions via targets; the reviewed `zack-history-short` skill (`code3d/bake.py`, `char.js`, see T5) already bakes MakeHuman → three.js skinned JSON with morph expressions and IK hands | Pure JS/Python baker fits the stack; Windows setup + MakeHuman data download are heavy; look is cartoon-realistic / PS3-era (T5's read of its contact sheet) | **Worth a test only if Mixamo is blocked**; more control (expressions, diverse bodies), more setup work; T5 already covers it |
| **Ready Player Me** | Was free for website avatars under **CC BY-NC-SA 4.0** (non-commercial); commercial required registered partner terms | Avatar creator + GLB avatars | **Service shut down 31 Jan 2026** after the Netflix acquisition (announced 19 Dec 2025); creator, PlayerZero and developer API ended; existing GLBs remain usable, no new avatars | **Not viable (dead service)** |
| **Quaternius — Universal Base Characters + Universal Animation Library** | **CC0** (free Standard editions; Pro/Source sold on the author's site — paid, optional) | Universal Base Characters (Aug 2025): 6 base models (male/female, 3 proportions), 20 hairstyles, ~13k tris, humanoid rig, FBX/glTF. Universal Animation Library (Mar 2025): 120+ animations total, **45 in the free Standard download**; FBX/GLB/.blend; "compatible with other common rigs (Mixamo for example)" | Trivially clean licence, glTF-native, light; **stylised low-poly look** (toy-like, not Zack's sculpted doll nor realistic) | **Good licence-clean stylised fallback**; look is further from Zack's 2026 humans than Mixamo; free tier has only 45 clips |
| **three.js examples** | `RobotExpressive.glb` **CC0** (Tomás Laulhé / Quaternius, mods Don McCurdy); `Xbot.glb`, `Soldier.glb`, `Michelle.glb` are **Mixamo-derived** — *not* CC0 (see sceneview issue #4586, Oct 2026) | RobotExpressive: cartoon robot with facial morph targets and clips; Xbot/Soldier/Michelle: Mixamo characters + a few clips | RobotExpressive is a robot, not a human, but it is CC0, expressive and already GLB; Xbot/Soldier/Michelle may be used for in-video rendering under Mixamo terms but should not be redistributed or treated as CC0 | **Useful as a CC0 "mascot"/graphics test, not as human characters**; get Mixamo assets under the owner's own account instead of copying these |
| **Blender Studio characters** (Einar, Rain, Snow, Security Bot, …) | CC-BY 4.0 (credit line required, commercial OK); free downloads | High-quality rigged film characters (Einar: realistic male, 553 MB, Blender 3.5+; Rain: 64 MB; Snow 2026) | Blender-only rigs (CloudRig), no mocap attached, no game-ready export path; Einar is CC-BY so usable in commercial work, but it is a Blender rig for animation, not a three.js asset | **Not suitable for the hand-coded Three.js path** (needs Blender animation by hand) |
| **Sketchfab CC0 / CC-BY models** | Per-asset; many "Mixamo" uploads mislabelled as CC-BY or "free to use" (e.g. Remy mirror; "CC0" lists of Mixamo models) | Wide range, quality varies wildly | Licence hygiene is poor: a re-uploaded Mixamo model is still Adobe's, not the uploader's to license; authentic CC0 humans are rare | **Avoid**; if ever used, verify the original author and licence on the asset page |
| **Kenney / KayKit characters** | CC0; free | Blocky / mini / low-poly fantasy characters | Toy-like, far from 2026 Zack humans | **Not suitable for the human role** (fine for tiny background icons) |
| **Reallusion Character Creator 4 / iClone / ActorCore / AccuRIG** | **Paid**: CC4 listed at **$299** on Reallusion's own comparison table; iClone perpetual listed at **$599** (tekenza review, 23 Dec 2026) with subscriptions from ~$99–$399/yr on Reallusion's store page; ActorCore motion packs sold separately; **AccuRIG 2 auto-rigger is free** | Realistic, facial-rigged, lip-sync-capable digital humans; 4,500+ paid ActorCore motions; AccuRIG exports FBX/USD | Technically strong (solves the face problem) but violates **no paid tools**; Windows-only; needs its own pipeline | **Rejected on cost**; note only if the owner ever reopens the "paid tools" constraint (CC4 + iClone + motion packs would cost several hundred dollars) |
| **CMU Motion Capture BVH** (mocap, no meshes) | Free for any use (per the `zack-history-short` skill's notes in T5) | Body mocap BVH | Paired with MakeHuman/Quaternius characters via retargeting; no characters | Motion-only fallback; not needed while Mixamo works |

**Alternative verdict:** Rocketbox is the only alternative that matches Mixamo on "free + commercial + real humans + mocap + facial shapes" while being **more permissive (MIT)** and already converted to GLB for three.js — at the cost of an older look and a ~10 GB source (or downloading only the converted GLBs). Quaternius is the cleanest licence for a *stylised* look but is toy-like. Ready Player Me is dead. Reallusion is the only real fix for expressive faces via a facial rig, and it is paid — out of scope.

---

## 6. Final verdict, recommended workflow and fallback

### 6.1 Verdict

**Partially useful.**

- **As a licence:** clean for a monetised YouTube film; no attribution required; only two hard rules — no raw-file redistribution, no AI/ML use.
- **As a source of human characters and motion:** genuinely useful — 1 download gives a rigged, textured, mocap-animated human; the body-reaction clips (`Sitting Disbelief With Hands On Head`, `Agony Holding The Head`, `Defeated`, `Surprised Jumping Out Of Seat`, `Sitting Laughing`, `Shrugging`, `Typing`, `Texting While Standing`, `Talking`, `Pointing`) map well onto the beats of "Your power bill is paying for AI."
- **As a fix for the character-quality gap:** only partially — it gives **medium-shot supporting humans** with work, not Zack's expressive close-up doll-people. It will not make Film 003 a character-drama clone; it can move it from "no humans at all" to "humans present in a few supporting shots", which is the specific format deviation 03/05 flagged (24/25 refs contain human-like characters).
- **As an engineering task:** feasible in the existing stack with a conversion-only tool (Blender headless) or a no-Blender FBX→GLB spike; runtime cost negligible; the real work is look-dev and art direction, not plumbing.

### 6.2 Recommended workflow (only if the owner wants the modal "humans present" property)

**Time-box: one day (≈6–8 h) end-to-end to a go/no-go look test; stop after the look test if it does not pass.** Requires owner to log in to Mixamo (password never shared with agents) and to accept a conversion-only Blender install (or an `fbx2gltf` spike).

**Step 0 — owner decisions (before any download):**
1. Accept that Film 003 would move from the pure no-character variant to a "mostly technical + 2–3 character beats" film (the 05 §10 acceptance item 5 changes).
2. Approve Blender as an offline conversion-only tool, or choose the no-Blender `fbx2gltf` route.
3. Confirm the repo's public/private status and a git-ignored local folder for licensed raw assets (e.g. `power-bill/_licensed/mixamo/`).

**Step 1 — pick 1–2 characters (owner, visually, on mixamo.com).**
- First choice: **Remy** (male, 67 bones, covers the standard rig, realistic, ~35k tris) as the "homeowner / everyman". Pick a second only if needed: **Michelle** (female, 65 bones, standard rig) or one of Amy / Maria / Sophie / Josh / Alex / Ortiz / Olivia / David (older/analyst/operator types) — verify visually; prefer the 97 standard-rig characters; avoid the 17 that are not on the 65-bone rig.
- Download each chosen character: **Pose T-pose, FBX Binary, With Skin**.

**Step 2 — download clips with that character selected (FBX Binary, Without Skin, 30 fps, Keyframe Reduction none, In Place on for anything placed in a set).** Minimum set (8 clips; ≈35–70 MB):

| Role / beat in Film 003 | Character | Clip(s) | Frames → length | Use |
|---|---|---|---|---|
| Hook / kitchen, homeowner looking at the bill | Remy | `Sitting Idle — Sitting In Chair Hands Resting On Thighs` (193 f, 6.4 s) | 6.4 s | Stage 1–2 medium shot at the kitchen table; head/torso alive |
| Hook alternative / reading bill on phone | Remy | `Texting While Standing` (708 f, 23.6 s) or `Writing — Male Writing While Seated` (151 f, 5.0 s) | 23.6 s / 5.0 s | If standing at a counter/kitchen island |
| The cap / estimate lands (s6–s7, ≈20–31 s) | Remy or analyst | `Typing — Sitting At A Computer And Typing` (495 f, 16.5 s) | 16.5 s | Analyst at desk before the number hits |
| Reaction shot to $29.4B / cap | same character | **`Sitting Disbelief — Sitting Disbelief With Hands On Head` (159 f, 5.3 s)** or **`Agony — Agony Holding The Head` (112 f, 3.7 s)**; alternative `Defeated — Showing Frustration After A Loss` (203 f, 6.8 s) | 3.7–6.8 s | Snap-zoom to medium shot + red down-arrow / "$29.4B" pop, 1.5–2.5 s excerpt |
| Spokesperson / operator explaining (body gesture only, no lip-sync) | Remy or second character | `Talking — General Conversation` (309 f, 10.3 s), `Talking — Asking A Question With One Hand` (114 f), `Pointing Forward — Looking Down Then Pointing Forward` (142 f, 4.7 s), `Shrugging — Shoulder Shrug` (61 f, 2.0 s), `Annoyed Head Shake` (78 f) | 2–10 s | Operator at a control-room wall or analyst beside the ledger gauge; an OTS or side framing hides the static face |
| Landing (s10, ≈37.5–44.9 s) | Remy | `Sitting Idle` or `Sitting Angry — Sitting Slightly Aggravated` (105 f, 3.5 s) or `Relieved Sigh` (91 f, 3.0 s) | 3–3.5 s | Back at the kitchen table at night, bill in foreground, window to night street |
| Optional surprise insert | — | `Reacting — Being Surprised And Looking Right` (111 f, 3.7 s) or `Sitting Yell — Short Yell Sitting Back` (72 f) | 2.4–3.7 s | Only if a beat needs it; keep total character screen time ≤7 s |

*If a clip you want is not listed here, search the prompt/description in Mixamo (e.g. "Sitting", "Talking", "Pointing", "Texting", "Typing") and check the preview; the frame counts above are from the 2026 metadata snapshot, not from the live site.*

**Step 3 — convert to GLB (pick one route).**
- **A (Blender 4.2+ headless):** install Blender; put the character FBX + clip FBXs for one character in a folder; run `easy-mixamo`-style build (or a minimal `bpy` script) → one `Remy.glb` with all clips, height 1.75–1.8 m, `mixamorig` names kept, `--in-place` for locomotion. Validate: clip names preserved, 10 s of playback, no T-pose at frame 0.
- **B (no Blender):** `npm i fbx2gltf` → `FBX2glTF --binary -i Remy.fbx -o Remy` + per-clip GLBs; merge with `gltf-transform animation-merge` (or load clips from separate GLBs and bind by bone name). Validate the same.
- Put the outputs under the git-ignored licensed folder; add `*.fbx`/`*.glb` there to `.gitignore`; record the licence URLs + date in the project log.

**Step 4 — look-dev (in the existing Remotion/R3F project, reusing `AssetStage.tsx`'s clone+mixer pattern).**
1. Load `Remy.glb` via `useGLTF`; `traverse`: set `frustumCulled = false` on the `SkinnedMesh`; replace materials with `MeshPhysicalMaterial` per §3.4 (metalness 0; cloth roughness 0.65–0.85; skin 0.45–0.6; specularIntensity 0.35–0.5; separate eyes if feasible; `alphaTest` for lashes/hair; `DoubleSide` for hair).
2. Recolour the shirt to a saturated identity colour (red or teal) and optionally paint the in-world brand on the tee (UI texture / canvas); keep trousers neutral.
3. Build the two character stages from the existing film's set language: (a) **kitchen table, high-key warm**, bill in foreground; (b) **night kitchen or analyst desk, low-key warm practical + cool window/monitor** — matching 03 §4.2 lighting bands.
4. Light: PMREM/RoomEnvironment fill + one soft shadow-casting key + warm rim behind-left + cool low fill; ACESFilmic/AgX tone mapping; 35–50 mm-equivalent camera, waist-up/knees-up, face ≤ ~30 % of frame width, face in upper 60 % (captions at 77.5–78.4 % H cross the chest).
5. Add the existing post stack (bloom/halation/DOF/vignette/grain as per 03 P1.1 starting values) and the caption layer; make animation deterministic via `mixer.setTime(t)` per frame.
6. Render the two hardest character shots as 2–3 s 1080×1920 30 fps clips with `--gl=angle`; time them (frames/s, RAM, VRAM); optionally render one with in-canvas 4-subframe accumulation for motion blur.

**Step 5 — go/no-go look test (before touching the 17-stage plan).**
- Compare side by side at phone scale (144×256 / 480×854) with `l6wc3_g3phc` (14 s), `2n5x7gSqNYE` (13–15 s), `zHEC3ojOCA0` (20–21 s) contact tiles: does the character shot read as "a 2026 Zack-frame-style 3D illustration" or as "a 2014 game cutscene"? Is the face dead? Is the grade/light clean? Do captions sit right over the chest?
- Quantitative sanity: stage brightness/saturation inside 2026 bands (median brightness ~101.6, saturation ~100.1, contrast ~47.1; or low-key 58–93 for night), motion/gross-flow and tile-jump targets unaffected, ≤2.0 s/frame hard, ≤1.5 s/frame average.
- **Pass criteria (proposal):** at least one medium character beat that a reviewer would accept as a supporting shot in the 2026 format, with no visible plastic/hot-specular artefacts and a live-looking body pose; no shot tighter than waist-up passes review; if the reaction relies on a dead face to do the acting, fail.
- **If pass:** rewrite 2–3 of the 17 stages to include the human beats (e.g. stage 1 hook = kitchen table with Remy + bill; stage 7/8 = analyst desk typing→hands-on-head reaction at the $29.4B / cap line; stage 17 landing = night kitchen with Remy), keeping the 17-stage / 25-change count, the 0–1 hard-cut rule, captions and timing unchanged. Character screen time ≈4–7 s (9–16 % of 44.9 s). No lip-sync; narrator voice-over only.
- **If fail:** stop; revert to the 05 no-character plan; do not sink more days into character work.

### 6.3 Integration checklist (compact)

1. Owner creates/uses a **personal** Adobe ID (not Enterprise/Federated; not a China country-code account) → logs in at mixamo.com → downloads character + clips per §6.2 → saves in git-ignored `_licensed/mixamo/`.
2. Convert FBX → GLB (Blender headless or `fbx2gltf` + merge); verify height ≈1.75 m, feet at y=0, clip names, no T-pose, no `alphaMode: BLEND`.
3. Put `Remy.glb` under a git-ignored static folder; confirm `grep` of the repo finds no `.fbx`/`.glb` from Mixamo before any push; add the licence note (`Mixamo FAQ`, `Additional Terms`, `General Terms §3.6`, fetch date) to the project record.
4. In Remotion: `useGLTF` → material override → `AnimationMixer` per instance → `mixer.setTime(t)` per frame → `frustumCulled = false` → captions overlay → `render --gl=angle`.
5. Time the 2–3 look-test shots; run the side-by-side review; go/no-go.

### 6.4 Risks and mitigations

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Look reads as "dated 2014 game characters" / plastic | Medium-High | High (could make the film look cheaper than no characters) | Time-boxed look test; medium/waist-up only; no face close-ups; material/lighting/recolour work; graphics carry emotion; if fail → no characters |
| Style clash with Zack's doll-cartoon look | High | Medium | Keep characters rare and silent; saturate/re-grade; avoid mixing cartoon props in the same frame; judge on the look test |
| Raw Mixamo files leak into the public repo / build artefacts | Medium if careless | Licence breach (raw redistribution) | Git-ignored `_licensed/` folder, `.gitignore` entries, pre-push grep, no zips in releases, Remotion `public/` never contains them; render to MP4 only |
| Mixamo outage / service retirement mid-project | Medium | Medium | Download and archive all needed FBX on day 1; converted GLBs stay local; no live dependency at render time |
| Blender install / disk pressure (≈10 GB free) | Medium | Medium | Use no-Blender `fbx2gltf` spike first; Blender portable on an external/secondary drive if available; clean old renders; character GLB only a few MB |
| No Blender = conversion tooling fails (FBX2glTF old, no validation) | Medium | Medium | Budget 2–3 h spike; fall back to Blender or Rocketbox GLBs (MIT, already converted) |
| Skinning/mixer bugs (T-pose, vanishing mesh, wrong scale) | Low-Medium | Low-Medium | Use the existing `AssetStage` pattern; checklist §3.6; `mixer.setTime` not wall clock |
| Material work (eyes/hair/alpha) eats time | Medium | Medium | Restrict to medium framing where eyes/hair artefacts are small; cutout alpha; defer eye material if needed |
| Render budget blowout (motion blur, shadows) | Low | Medium | 1–2 characters, ≤1 shadow light, in-canvas sub-frame accumulation only on snap beats, measure with `--gl=angle` |
| AI/ML clause breach (e.g. accidentally feeding Mixamo renders to a model/metric) | Low | High (licence) | Never include Mixamo-derived frames in any AI training/testing pipeline; keep the film's QA purely analytical (FFmpeg/OpenCV/numpy metrics are fine) |

### 6.5 Fallback if Mixamo is unsuitable, blocked, or the look test fails

1. **Keep the 05 no-character technical-explainer variant** — the currently approved plan (17 stages, objects/infrastructure/paper/maps/UI, no faces). This remains the lowest-risk path; the deviation from 24/25 references is documented in 05 §10 item 5.
2. **Add "implied humans" without character meshes** — silhouette in a doorway/window, hands/forearms in gloves holding the bill or a phone (already allowed at ≤5 % frame), a coat on a chair, a steaming mug, a child's drawing on the fridge — so the kitchen landing feels inhabited without a Mixamo face.
3. **Rocketbox (MIT) fallback** — if the blocker is licensing/redistribution (public repo needs redistributable assets) or Mixamo's account/outage, use the MIT Rocketbox avatars via `ch-bas/rocketbox-threejs` GLBs (115 avatars, 417 animations, facial blendshapes) — older look, bigger download, but MIT and already GLB for three.js.
4. **Quaternius (CC0) stylised fallback** — if a fully CC0, toy-stylised look is acceptable (6 base characters, ~13k tris, 45 free clips), it is the cleanest licence and glTF-native.
5. **Do not** fall back to Sketchfab "CC0" Mixamo re-uploads (licence laundering), Ready Player Me (dead), Blender-only Einar/Rain rigs (hand animation only), or Reallusion (paid).

### 6.6 Open questions for the owner

1. Does the owner accept the modal-format change (2–3 supporting character beats, 2 characters, ≈4–7 s on screen) if the look test passes — or is the no-character technical variant a deliberate creative choice to keep?
2. Is the `projects/remotion` repo public? (Determines whether raw Mixamo files could ever be committed and needs the git-ignore guard.)
3. Does the owner allow a **conversion-only** Blender install (not used in the render path) or should conversion stay Node/Python (`fbx2gltf`)?
4. Can the owner download the Mixamo FBX set manually (Adobe login) on day 1, given the outage history and the one-day time-box?
5. If Mixamo's style does not pass, is Rocketbox (MIT, facial blendshapes, older look) worth a second look test, or do we close the character question with the no-character variant?

---

## 7. Evidence index (all checked 2026-12-25 unless dated otherwise)

| # | Source | What it establishes | Confidence |
|---:|---|---|---|
| 1 | Adobe Mixamo FAQ, https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html (fetched via r.jina.ai; page "Last updated on Sep 14, 2021") | Free with Adobe ID, no CC subscription; not for Enterprise/Federated IDs or China country code; royalty-free for personal/commercial/non-profit incl. films and games; bipedal humanoids only; only last character stored; upload requirements; no third-party troubleshooting support | High |
| 2 | Adobe General Terms of Use, https://www.adobe.com/legal/terms.html (published/effective 3 Oct 2025; fetched via r.jina.ai) | §3.6 Content Files: right to use, modify, embed in End Use, distribute only in connection with End Use, never stand-alone; §16.1 may discontinue services | High (text); Medium-High (application to Mixamo content) |
| 3 | Mixamo Additional Terms, https://wwwimages2.adobe.com/content/dam/cc/en/legal/servicetou/Mixamo-Addl-Terms-en_US-20210623.pdf (effective 23 Jun 2021; fetched via r.jina.ai) | §1 Restriction on AI/ML: no use of services/content/output/derived data to create, train, test or improve any ML/AI system | High |
| 4 | Adobe Community pinned "Mixamo FAQ - Licensing, Royalties, Ownership, EULA and TOS", 29 Sep 2022, https://community.adobe.com/t5/mixamo-discussions/mixamo-faq-licensing-royalties-ownership-eula-and-tos/td-p/13234775 (with 2026 replies, e.g. 8 Nov 2026 "Yes, no rules are changed till now") | Community/de-facto interpretation: YES list (games, DLC, movies, illustrations, prints, merchandise), NO list (templates/blueprints/asset packs/stock sites/free raw-file distribution), team use allowed, no credit required, terms at time of use | Medium-High (community post, not official legal page) |
| 5 | Adobe blog, 1 Jun 2015, https://blog.adobe.com/en/publish/2015/06/01/unlocking-the-power-of-3d-for-the-creative-community; Adobe blog 13 Sep 2019, https://blog.adobe.com/en/publish/2019/09/13/an-update-on-adobe-fuse-as-adobe-moves-to-the-future-of-3d-ar-development | Adobe acquired Mixamo (2015); Fuse development stopped (2019) | High |
| 6 | mixamo.com live fetch 2026-12-25; landing copy via search index (2026) | HTTP 200; WebGL app; "Ready to Use Characters… realistic to cartoon, fantasy to sci-fi"; "thousands of full-body character animations"; "multiple formats" | High |
| 7 | SHIFT magazine, 1 Dec 2026, https://shiftaimagazine.com/tutorial/mixamo-free-motion | 2,484 animation list entries incl. packs on 30 Nov 2026; free with Adobe ID; Enterprise/Federated/China restrictions; list and previews viewable without login; Korean FAQ last updated 28 Nov 2022 | Medium (secondary, dated) |
| 8 | Hugging Face dataset `Linzhan/Mixamo-Animations-Characters` README + `metadata.csv` + `characters.csv` (metadata only; no assets downloaded), https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters | 114 characters (97 on the 65-bone rig; bone counts 37–112); 2,446 animation files = 2,317 moving + 129 static; 65-joint `mixamorig` rig; 30 fps FBX 7.7; 8–1,884 keyframes; 27 characters with `mixamorig1:` namespace; 4 non-standard; descriptions/frames for all clips | High for snapshot metadata; Medium that it matches the live site exactly (cross-checked against #7) |
| 9 | My analysis of #8 metadata (scripts in temp only; not committed) | Keyword census (walk 318, run 224, sit 185, idle 308, sword 113, rifle 223, phone 11, text 4, typ 3, point 12, shrug 3, laugh 2, terrified 1, etc.); **0** facial/blendshape/expression/morph clips; all 2,117 UUIDv1 motion IDs = 2015-02-21 01:56 UTC | High (arithmetic on snapshot) |
| 10 | Adobe Community "Can I add facial expressions with mixamo?" (Oct 2020), https://community.adobe.com/t5/mixamo-discussions/can-i-add-facial-expressions-with-mixamo/td-p/11479675; `jasonrsadler/FaceShapeDrivers` README ("DEPRECATED — As of late 2020, Mixamo's servers no longer export blendshapes with characters") | No facial blendshapes exported since late 2020 | High |
| 11 | School of Motion, 24 Jul 2026, https://schoolofmotion.com/blog/why-mixamo-is-still-one-of-the-best-animation-resources | Free, 2,000+ mocap animations; quality holds up for explainers; recognisable; blending needs work; no significant expansion recently; best as a starting point | Medium (editorial) |
| 12 | Sorceress blog, 4 May 2026, https://sorceress.games/blog/mixamo-alternative-auto-rig-3d-characters-in-the-browser (via search result) | "still works most days, it is still free"; "stopped getting new animations, new rig types, or interface updates"; mentions June 2025 breakage | Medium-Low (secondary) |
| 13 | Adobe Community "Mixamo Down" (18 Jun 2025), https://community.adobe.com/t5/mixamo-discussions/mixamo-down/td-p/15376281; "Mixamo Website not working" (18 Jun 2025); Apr 2026 reply in the same thread; Pingoru/IsDown 24 Jul 2026 incident entries | Outage/rate-limit history; unsupported-service anecdotes | Medium (user reports) |
| 14 | Adobe help "Upload and rig 3D characters with Mixamo", https://helpx.adobe.com/creative-cloud/help/mixamo-rigging-animation.html (search-indexed text; direct fetch 403, r.jina.ai truncated); TerryL 10 Dec 2026 https://terryl.in/en/blog/mixamo-tutorial; teachmefirstcomic 25 Sep 2026; UINIGE docs; Kybernetik Animancer docs; glbviewer 11 Nov 2026; TURNA 8 Dec 2026; Merustack 10 Dec 2026 | Upload formats FBX/OBJ/ZIP, embed media, marker workflow; download settings (FBX Binary/Unity/Unreal, Collada; With/Without Skin; 24/30/60 fps; keyframe reduction none/uniform; T-pose/current pose; In Place, Trim, Mirror, Overdrive, Arm-Space, Head Turn, Target Height); upload = own character, not public library | Medium-High (corroborated by many; Adobe page body not directly readable) |
| 15 | `ard0x10/easy-mixamo` README, https://github.com/ard0x10/easy-mixamo (MIT; 2026) | Blender-headless merge pipeline; 4.6 m default height; pitfalls list (scale, slotted actions, `Armature\|mixamo.com\|Base Layer`, alpha BLEND, double-sided, connected bones, leaf bones, bone proportions, download-with-character-selected rule, 30 fps, keyframe none) | High (read from README; tool not run) |
| 16 | `facebookincubator/FBX2glTF` README, https://github.com/facebookincubator/FBX2glTF; npm `fbx2gltf`; `gltf-transform animation-merge` via masterallarts s3-08 and glTF-Transform docs | Prebuilt Windows binary 0.9.7 (BSD-3); bakes FBX animation to glTF; PBR issues (Lambert/Phong → metallic-roughness); no-Blender conversion option; `gltf-transform` merge option | High (docs); Medium (not executed on Mixamo files) |
| 17 | `m-danya/godot-mixamo-glb-generator` (2025), `matthewjberger/mixamo-to-gltf`, `geowarin/mixamo-cli` (2020) | Alternative scripts: Blender or ufbx-based merge of character + clips into one GLB | Medium (not tested) |
| 18 | Three.js docs: `SkeletonUtils.clone` https://threejs.org/docs/pages/module-SkeletonUtils.html; `AnimationMixer.setTime` https://threejs.org/docs/api/en/animation/AnimationMixer; Manual "Animation System" https://threejs.org/manual/pages/animation-system.html; paprika3d 21 Dec 2026; three.js forum skinned-mesh CPU thread (Dec 2023); Dariusz Parys 13 Nov 2026 https://www.dariuszparys.com/notes/threejs-skinned-mesh-crowds-bound-by-bone-count | Clone semantics (bones cloned, geometry/material shared by reference; one mixer per clone); `setTime` for exact seek; CPU scales with bones × characters; shadow point lights multiply draw calls | High |
| 19 | Remotion docs: `<ThreeCanvas>` https://www.remotion.dev/docs/three-canvas; `--gl` options https://www.remotion.dev/docs/gl-options; "Using the GPU" https://www.remotion.dev/docs/gpu; Three.js/R3F guide (9 Dec 2026) https://shortsblink.com/blog/3d-video-threejs-remotion | Remotion 4.x: headless Chromium disables GPU unless `--gl=angle`; ThreeCanvas sets `frameloop="never"`, draws per Remotion frame; use `useCurrentFrame()`, not `useFrame`; `width`/`height` required; `Sequence layout="none"` | High |
| 20 | Mixamo materials: note.com/kitaniosam 24 Jul 2024 (Megan/Ch22: body & hair materials, Diffuse/Specular/Normal, gloss too strong, metallic 0); Unity Discussions 2017 ("Mixamo store only exports Diffuse, Normal and Specular"; eyes need own material); Unreal forum 2018 (alpha in body texture); gamedev.tv 2022 (hair cards, cutout, eyelashes in body diffuse); Unity threads 2016/2020 (textures import; BLEND/cutout) | Material structure and common fixes for Mixamo characters | Medium-High |
| 21 | Remy mirrors: Sketchfab `lanternnn` (35.2k tris, 19.4k verts, "Credits: Adobe Mixamo"), https://sketchfab.com/3d-models/remy-f3699e40ec9c4b85b8e5aa7f38603a51; 2023 mod.io listing tags Remy "Male/Human/Realistic"; 2021 Maya tutorial (Remy "most human-like"); HF characters.csv (67 bones) | Remy's rough scale/rig facts and "realistic" classification | Medium |
| 22 | Ready Player Me: developer forum "An Important Update from Ready Player Me" 19 Dec 2025 https://forum.readyplayer.me/t/an-important-update-from-ready-player-me/3706 ("services will become unavailable starting January 31, 2026"); TechCrunch 19 Dec 2025 https://techcrunch.com/2025/12/19/netflix-acquires-gaming-avatar-maker-ready-player-me; docs terms-of-use (CC BY-NC-SA 4.0 for website avatars; commercial only as registered partner) https://docs.readyplayer.me/ready-player-me/support/terms-of-use | RPM is dead as a service; prior licence non-commercial for website avatars | High |
| 23 | Microsoft Rocketbox: https://github.com/microsoft/Microsoft-Rocketbox (115 avatars, 417 animations, facial blendshapes, MIT since Dec 2020, archived Oct 2022); Javier Ledesma blog 21 Nov 2026 (9,208 tris on one avatar; "look more than a decade old"; animations MIT per Mar Gonzalez-Franco); `ch-bas/rocketbox-threejs` 12 Dec 2026 https://github.com/ch-bas/rocketbox-threejs (optimised GLBs + three.js loader) | MIT fallback with mocap + blendshapes and ready GLB conversion; older look | High for licence/contents; Medium for quality of conversion |
| 24 | Quaternius: https://quaternius.com/packs/universalbasecharacters.html (Aug 2025; 6 base models, 20 hairstyles, ~13k tris, CC0, FBX/glTF); https://quaternius.com/packs/universalanimationlibrary.html (Mar 2025; 120+ animations; CC0; compatible with Mixamo); 80.lv 20 Mar 2025 (free Standard has 45 animations; Pro/Source include all) | CC0 stylised characters + animations, glTF-native; free tier 45 clips; toy-like style | High for licence; Medium for style judgement |
| 25 | three.js examples: `RobotExpressive` README (CC0, Tomás Laulhé, mods Don McCurdy, converted with FBX2GLTF); `sceneview/sceneview` issue #4586 (16 Oct 2026: `Soldier.glb` is Mixamo, not CC0); three.js `webgl_animation_skinning_blending.html` "model from mixamo.com"; marcosmodly README ("Michelle and X Bot are Mixamo characters… not redistributing the model files") | Xbot/Soldier/Michelle are Mixamo-derived; RobotExpressive is CC0 (robot) | High |
| 26 | Blender Studio: https://studio.blender.org/characters ; Einar page (CC-BY, 553 MB, Blender 3.5+, credit "Einar Rig (CC-BY) Blender Foundation"); Rain v4 (CC-BY, 64.2 MB, Blender 5.2) | CC-BY Blender-only film rigs; not game-ready/mocap | High |
| 27 | Reallusion: CC4 vs CC3 table http://reallusion.com/character-creator (CC4 $299); store page https://www.reallusion.com/store/ (iClone perpetual $599; subscriptions); AccuRIG https://actorcore.reallusion.com/auto-rig/accurig (free); awesome-ai / tekenza Dec 2026 (AccuRIG 2 free; ActorCore motions sold separately) | Paid tier prices; free AccuRIG; facial rig only in paid stack | Medium-High (prices change; treated as indicative) |
| 28 | Reference contact sheets viewed: `contact/l6wc3_g3phc.jpg`, `contact/8H_kI3jisUc.jpg`, `contact/2n5x7gSqNYE.jpg`, `contact/zHEC3ojOCA0.jpg`; `03-zack-picture-motion.md` §2.5, §3.1, §6.6; `05-synthesis-film003-rebuild-spec.md` TL;DR #6/#14/#15, §6.6 | Zack's character look (smooth doll-like, expressive faces, hands-on-head / thinking / gesture poses), framing, lighting; our prior no-character plan and ceilings | High (direct visual) |
| 29 | Local read-only checks 2026-12-25 (this session): `node -v`, `python --version`, `Get-Command blender/ffmpeg`, Chrome path test, `nvidia-smi`, `Get-PSDrive C`, `projects/remotion/package.json`, `node_modules/three/package.json`, presence of `GLTFLoader.js`/`SkeletonUtils.js`, grep of `src/compositions/AssetStage.tsx` etc. | Node 22.23.2; Python 3.11.9; Blender absent; FFmpeg not on PATH; Chrome present; RTX 3060 6 GB, driver 610.47; ~10.3 GB free; three 0.178.0 + @remotion/three 4.0.536 + R3F 9.2 + postprocessing + GLTFLoader + SkeletonUtils installed; existing `skeletonClone` + per-instance `AnimationMixer` code | High |

### What I could not verify (and how it limits the verdict)

- **Owner's Mixamo screenshots** were not available as files; character appearance (Remy et al.) is described from metadata, mirrors and third-party descriptions, not from the owner's own screenshots.
- **No asset was downloaded or rendered**, so conversion success, look-dev results, s/frame timings and RAM/VRAM figures are **untested**. The look verdict is a judgement, not a rendered frame.
- **Adobe's help pages** (FAQ, rigging help) returned 403 on direct fetch; the FAQ was read in full via r.jina.ai, the rigging page only partially (download-settings details are from 5+ independent second-hand quotes).
- **Live Mixamo API** requires authentication; the catalogue counts rely on the 2026 metadata snapshot cross-checked with a 30 Nov 2026 live count (2,484 vs 2,446 files + pack entries), not on my own live query.
- **Adobe Community pinned FAQ** is a community post, not a contract document; legal certainty beyond the official FAQ + Additional Terms + General Terms §3.6 would need Adobe's written confirmation (not available without contacting Adobe).
- **Adobe General Terms** page fetched is the US English version; regional variants may differ in wording.
- **Character counts / skinning quality** of the 97-vs-17 rig split come from the mirror's scripts and metadata, not from an independent audit of all 114 files.
