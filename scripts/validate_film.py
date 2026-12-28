#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Preflight validator for new-standard Contact Sheet short-form films.

Validates the project brief JSON, sound licence ledger CSV and (with
``--project``) the project artefacts against docs/18-new-film-playbook.md,
docs/19-scene-by-scene-review.md, docs/20-music-selection-and-review.md and
docs/21-craft-rules.md.

New-standard films use one consistent human narrator. Synthetic narration
and AI audio are not valid paths for new films.

Usage:
    python scripts/validate_film.py --brief <film-brief.json> --ledger <sound-licence-ledger.csv> --project <project>
    python scripts/validate_film.py --brief ... --ledger ... --json

Exit codes: 0 = PASS/WARN, 1 = FAIL, 2 = usage/file error.
This checks the brief and project artefacts, not artistic quality; human
watching and listening remain the final gates.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any

FINAL_LEVELS = {"PASS": 0, "WARN": 1, "FAIL": 2}
REQUIRED_LEDGER_COLS = [
    "asset_id", "type", "title_or_description", "file_path", "source_url",
    "creator", "licence", "commercial_use", "attribution_required",
    "attribution_text", "downloaded_date", "used_in", "notes",
]
ALLOWED_ENGINES = {"three.js", "threejs", "three.js + remotion"}
ALLOWED_BLENDER_ROLES = {"none", "asset_converter", "hero_plate"}
ALLOWED_NARRATOR_TYPES = {"human"}
ALLOWED_WINK_MOTIFS = ("amber", "cs.", "cs ")  # loose check; brief must name the motif
DISALLOWED_TAGS = {"#shorts", "#fyp", "#foryou", "#trending", "#viral"}
COUNTRY_PRIORITY = ["US", "AU", "UK", "CA", "NZ", "IE"]
HIGH_RPM_OPTIONAL = {"CH", "DE", "NL", "SE", "NO", "DK", "AT"}


class Report:
    def __init__(self) -> None:
        self.items: list[dict[str, Any]] = []

    def add(self, level: str, name: str, detail: str) -> None:
        self.items.append({"level": level, "check": name, "detail": detail})

    def check(self, cond: bool, name: str, ok_detail: str, fail_detail: str,
              level: str = "FAIL", warn_if_false: bool = False) -> None:
        if cond:
            self.add("PASS", name, ok_detail)
        else:
            self.add(level if not warn_if_false else "WARN", name, fail_detail)

    def warn(self, cond: bool, name: str, detail: str) -> None:
        if not cond:
            self.add("WARN", name, detail)

    def fail(self, name: str, detail: str) -> None:
        self.add("FAIL", name, detail)

    def pass_(self, name: str, detail: str) -> None:
        self.add("PASS", name, detail)

    def overall(self) -> str:
        levels = {x["level"] for x in self.items}
        if "FAIL" in levels:
            return "FAIL"
        if "WARN" in levels:
            return "WARN"
        return "PASS"


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8-sig") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("Brief JSON must be an object")
    return data


def as_dict(v: Any, name: str, r: Report) -> dict[str, Any]:
    if isinstance(v, dict):
        return v
    r.fail(name, "missing or not an object")
    return {}


def bool_true(d: dict[str, Any], key: str, prefix: str, r: Report, label: str | None = None) -> None:
    label = label or f"{prefix}.{key}"
    r.check(d.get(key) is True, label, "true", "must be true")


def bool_false(d: dict[str, Any], key: str, prefix: str, r: Report, label: str | None = None) -> None:
    label = label or f"{prefix}.{key}"
    r.check(d.get(key) is False, label, "false", "must be false")


def num_between(v: Any, lo: float, hi: float, name: str, r: Report, unit: str = "") -> bool:
    try:
        x = float(v)
    except (TypeError, ValueError):
        r.fail(name, f"missing/non-numeric (need {lo}–{hi}{unit})")
        return False
    ok = lo <= x <= hi
    r.check(ok, name, f"{x:g}{unit} within {lo:g}–{hi:g}{unit}",
            f"{x:g}{unit} outside {lo:g}–{hi:g}{unit}")
    return ok


def validate_brief(b: dict[str, Any], r: Report) -> None:
    # Identity / lane
    title = str(b.get("title", "")).strip()
    working = str(b.get("working_title", "")).strip()
    ok_title = bool(title) and bool(working)
    r.check(ok_title, "identity.title", "title and working_title present", "title/working_title missing")
    r.check(0 < len(title) <= 100, "identity.title_length", f"{len(title)} chars (≤100)",
            f"title is {len(title)} chars; must be 1–100")
    r.check("#" not in title, "identity.title_clean", "no hashtags in title",
            "hashtags must not be in the title field")
    fn = b.get("film_number")
    fn_ok = isinstance(fn, int) and not isinstance(fn, bool) and fn >= 1
    r.check(fn_ok, "identity.film_number", f"Film {int(fn):03d}" if fn_ok else "",
            "film_number must be a positive integer")
    r.check(b.get("lane") == "ordinary_thing_behaving_strangely", "format.lane",
            "ordinary_thing_behaving_strangely", "lane must be ordinary_thing_behaving_strangely")
    r.check(not str(b.get("status", "")).lower().startswith("draft"),
            "identity.status", f"status={b.get('status')!r} (not draft)",
            "status is draft; preflight is for production-ready briefs")

    # One-idea / structure
    bool_true(b, "one_idea", "format", r, "format.one_idea")
    r.check(bool(str(b.get("idea_sentence", "")).strip()), "format.idea_sentence",
            "idea sentence present", "idea_sentence missing")
    runtime_ok = num_between(b.get("runtime_sec"), 45, 60, "format.runtime_sec", r, "s")
    r.warn((not runtime_ok) or float(b.get("runtime_sec", 0)) <= 55,
           "format.runtime_target", "runtime is above the 55s default; allowed to 60s only if the story earns it")
    stages = b.get("visual_stages")
    r.check(isinstance(stages, int) and 3 <= stages <= 5, "format.visual_stages",
            f"{stages} visual stages (3–5)", "visual_stages must be an integer 3–5")
    q = b.get("questions_count")
    r.check(isinstance(q, int) and 0 <= q <= 2, "format.questions_count",
            f"{q} questions (≤2)", "questions_count must be 0–2")
    try:
        left = float(b.get("runtime_sec")) - float(b.get("reveal_start_sec"))
        r.check(10.0 <= left <= 15.0, "format.reveal_timing",
                f"reveal leaves {left:.1f}s (10–15s required)",
                f"reveal leaves {left:.1f}s; must leave 10–15s")
    except (TypeError, ValueError):
        r.fail("format.reveal_timing", "runtime_sec and reveal_start_sec must be numeric")

    script = as_dict(b.get("script"), "script", r)
    if script:
        words = script.get("words")
        try:
            w = int(words)
            r.check(130 <= w <= 210, "script.word_range", f"{w} words (soft target 150–190)",
                    f"{w} words outside 130–210")
            r.warn(150 <= w <= 190, "script.word_target", f"{w} words is outside the 150–190 default; confirm the read aloud")
        except (TypeError, ValueError):
            r.fail("script.words", "script.words must be an integer")
        r.check(script.get("primary_sources") is not None and int(script.get("primary_sources", 0)) >= 2,
                "script.primary_sources", f"{script.get('primary_sources')} primary sources (≥2)",
                "need at least 2 primary/official sources")
        bool_true(script, "claim_ledger", "script", r, "script.claim_ledger")
        caveats = script.get("caveat_count")
        r.check(isinstance(caveats, int) and 0 <= caveats <= 1, "script.caveat_count",
                f"{caveats} caveat(s) (≤1)", "caveat_count must be 0 or 1; more than one caveat belongs in another lane")
        bool_false(script, "policy_estimate_chain", "script", r, "script.policy_estimate_chain")
        bool_false(script, "legal_caveat", "script", r, "script.legal_caveat")

    # Narrator (new standard: one consistent, consented human narrator)
    n = as_dict(b.get("narrator"), "narrator", r)
    if n:
        ntype = n.get("type")
        r.check(ntype == "human", "narrator.type", f"type={ntype!r}",
                "narrator.type must be 'human'; synthetic or AI narration is not a new-standard path")
        r.check(bool(str(n.get("name", "")).strip()), "narrator.name", "name present", "narrator.name missing")
        bool_true(n, "consistent_channel_voice", "narrator", r)
        bool_true(n, "approved", "narrator", r)
        bool_false(n, "placeholder", "narrator", r)
        r.check(bool(str(n.get("licence", "")).strip()), "narrator.licence", "consent/licence recorded",
                "narrator.licence missing (record consent/usage rights)")

    # Visual wink
    w = as_dict(b.get("visual_wink"), "visual_wink", r)
    if w:
        bool_true(w, "present", "visual_wink", r)
        num_between(w.get("duration_sec"), 0.5, 1.5, "visual_wink.duration_sec", r, "s")
        for key in ("pg", "deadpan", "tied_to_mechanism", "claim_safe"):
            bool_true(w, key, "visual_wink", r)
        motif = str(w.get("motif", "")).strip()
        r.check(bool(motif) and any(m in motif.lower() for m in ALLOWED_WINK_MOTIFS), "visual_wink.recurring_motif",
                f"motif={motif!r} names the amber-dot/cs. house motif",
                "motif must name the recurring amber-dot / cs. motif")

    # Loop
    loop = as_dict(b.get("loop"), "loop", r)
    if loop:
        for key in ("designed", "first_last_frame_match", "re_frames_opening_line", "no_cta"):
            bool_true(loop, key, "loop", r)

    # Sound
    s = as_dict(b.get("sound"), "sound", r)
    if s:
        bool_true(s, "licensed_recorded", "sound", r)
        bool_false(s, "synth_only", "sound", r)
        r.check(s.get("ai_audio") is False, "sound.ai_audio", "false",
                "must be false: new-standard films use a human narrator and licensed/recorded music, ambience and foley")
        au = as_dict(s.get("audition"), "sound.audition", r)
        for key in ("music", "ambience", "foley", "mix", "voice"):
            r.check(isinstance(au.get(key), (int, float)) and 7 <= float(au.get(key, 0)) <= 10,
                    f"sound.audition.{key}", f"score={au.get(key)!r} (≥7/10 required)",
                    "audition score must be 7–10")
        for key in ("phone_speaker", "earbuds", "laptop", "owner_signoff"):
            bool_true(au, key, "sound.audition", r)
        num_between(s.get("target_lufs"), -15.5, -13.0, "sound.target_lufs", r, " LUFS")
        try:
            tp = float(s.get("true_peak_dbtp"))
            r.check(tp <= -1.0, "sound.true_peak_dbtp", f"{tp:g} dBTP (≤−1)",
                    f"{tp:g} dBTP; must be ≤ −1.0 dBTP")
        except (TypeError, ValueError):
            r.fail("sound.true_peak_dbtp", "true_peak_dbtp must be numeric")

    # Visuals
    v = as_dict(b.get("visuals"), "visuals", r)
    if v:
        r.check(str(v.get("engine", "")).lower() in ALLOWED_ENGINES, "visuals.engine",
                f"engine={v.get('engine')!r}", "engine must be Three.js (+ Remotion)")
        bool_false(v, "ai_generated_assets", "visuals", r)
        bool_true(v, "free_licensed_assets", "visuals", r)
        bool_true(v, "asset_ledger", "visuals", r)
        r.check(v.get("blender_role") in ALLOWED_BLENDER_ROLES, "visuals.blender_role",
                f"blender_role={v.get('blender_role')!r}",
                "blender_role must be none / asset_converter / hero_plate (not a pipeline switch)")

    # Metadata
    m = as_dict(b.get("metadata"), "metadata", r)
    if m:
        bool_true(m, "clean_title", "metadata", r)
        hashtags = m.get("hashtags")
        if isinstance(hashtags, list):
            h = [str(x).strip() for x in hashtags]
            r.check(2 <= len(h) <= 3, "metadata.hashtags_count", f"{len(h)} hashtags (2–3)", "hashtags must be 2–3")
            r.check(all(x.startswith("#") and len(x) > 1 for x in h), "metadata.hashtags_format",
                    "hashtags start with #", "each hashtag must start with #")
            r.check(not any(x.lower() in DISALLOWED_TAGS for x in h), "metadata.hashtags_clean",
                    "no #Shorts/#fyp/#trending", "disallowed generic hashtag present")
        else:
            r.fail("metadata.hashtags", "hashtags must be a list of 2–3 strings")
        bool_false(m, "hashtags_in_title", "metadata", r)
        bool_false(m, "description_placeholder_note", "metadata", r)
        r.check(isinstance(m.get("source_count"), int) and int(m.get("source_count", 0)) >= 2,
                "metadata.source_count", f"{m.get('source_count')} sources (≥2)",
                "description needs at least 2 primary/official sources")
        r.check(m.get("primary_country") == "US", "metadata.primary_country",
                "primary_country=US", "primary_country must be US for the high-RPM priority")
        r.check(bool(str(m.get("upload_window", "")).strip()), "metadata.upload_window",
                f"upload_window={m.get('upload_window')!r}", "upload_window missing")
        ac = m.get("audience_countries")
        r.check(isinstance(ac, list) and len(ac) >= 2 and all(str(c) in COUNTRY_PRIORITY + list(HIGH_RPM_OPTIONAL) for c in ac),
                "metadata.audience_countries", f"audience_countries={ac!r}",
                "audience_countries must list at least 2 priority/optional country codes")


def is_true_cell(x: Any) -> bool:
    return str(x).strip().lower() in {"true", "yes", "y", "1"}


def validate_ledger(path: Path, r: Report) -> None:
    if not path.exists():
        r.fail("ledger.exists", f"ledger file not found: {path}")
        return
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            cols = reader.fieldnames or []
            missing = [c for c in REQUIRED_LEDGER_COLS if c not in cols]
            if missing:
                r.fail("ledger.columns", f"missing columns: {', '.join(missing)}")
                return
            rows = list(reader)
    except Exception as e:
        r.fail("ledger.read", f"could not read ledger: {e}")
        return

    if len(rows) < 3:
        r.fail("ledger.rows", f"{len(rows)} data rows; need at least 3 (music, ambience, foley)")
    else:
        r.pass_("ledger.rows", f"{len(rows)} data rows")

    by_type: dict[str, list[dict[str, str]]] = {"music": [], "ambience": [], "foley": []}
    bad_rows = 0
    bad_reasons: list[str] = []
    for i, row in enumerate(rows, 2):
        rid = (row.get("asset_id") or f"row{i}").strip()
        typ = (row.get("type") or "").strip().lower()
        issues: list[str] = []
        if typ not in by_type:
            issues.append("type must be music/ambience/foley")
        else:
            by_type[typ].append(row)
        for c in ("asset_id", "title_or_description", "file_path", "source_url", "creator", "licence", "downloaded_date", "used_in"):
            if not (row.get(c) or "").strip():
                issues.append(f"missing {c}")
        if not is_true_cell(row.get("commercial_use")):
            issues.append("commercial_use must be true/yes")
        lic = (row.get("licence") or "").strip().lower()
        if any(bad in lic for bad in ("non-commercial", "noncommercial", "educational only", "personal use", "personal-use", " cc-nc", "by-nc")):
            issues.append("licence looks non-commercial/personal-only")
        if "cc-by" in lic and "cc-by-nc" not in lic and "cc-by-nd" not in lic:
            if not (row.get("attribution_text") or "").strip() or not is_true_cell(row.get("attribution_required")):
                issues.append("CC-BY needs attribution_required=true and attribution_text")
        if issues:
            bad_rows += 1
            bad_reasons.append(f"{rid}: " + "; ".join(issues))
    if bad_rows:
        r.fail("ledger.row_validity", f"{bad_rows} row(s) invalid: " + " | ".join(bad_reasons[:6]))
    else:
        r.pass_("ledger.row_validity", f"all {len(rows)} rows have source/licence/commercial-use fields")
    for typ, items in by_type.items():
        r.check(len(items) >= 1, f"ledger.has_{typ}", f"{len(items)} {typ} asset(s)",
                f"need at least one {typ} asset in ledger")


def _load_json_artifact(path: Path, label: str, r: Report) -> dict[str, Any] | None:
    if not path.exists():
        r.fail(label + ".exists", f"missing: {path}")
        return None
    try:
        with path.open("r", encoding="utf-8-sig") as f:
            data = json.load(f)
    except Exception as e:
        r.fail(label + ".parse", f"could not parse {path}: {e}")
        return None
    if not isinstance(data, dict):
        r.fail(label + ".type", f"{path}: must be a JSON object")
        return None
    r.pass_(label + ".exists", str(path))
    return data


def _first_existing(paths: list[Path]) -> Path:
    for p in paths:
        if p.exists():
            return p
    return paths[0]


def _is_placeholder_cell(text: str) -> bool:
    s = text.strip()
    if not s:
        return True
    up = s.upper()
    if "REPLACE" in up or "TBD" in up or "TODO" in up:
        return True
    return s.startswith("<") and s.endswith(">")


def validate_craft_review(project: Path, r: Report) -> None:
    """Validate the review packet produced by scripts/craft_review.py.

    Missing or malformed artefacts FAIL. Hook/loop/dip/flash findings are
    advisory (WARN): they come from uncalibrated starting thresholds and the
    owner's eye decides.
    """
    base = _first_existing([project / "qa" / "craft-review", project / "qa" / "review"])
    metrics = _load_json_artifact(base / "metrics.json", "craft_review.metrics", r)
    if metrics is not None:
        hook = metrics.get("hook") if isinstance(metrics.get("hook"), dict) else {}
        for key in ("lit", "moving", "readable"):
            r.check(hook.get(key) is True, f"craft_review.hook.{key}", f"{key}=true (advisory)",
                    f"hook {key} is not true (advisory starting threshold; owner eye decides)", level="WARN")
        hflags = hook.get("flags") if isinstance(hook.get("flags"), list) else []
        r.warn(not hflags, "craft_review.hook.flags", f"hook advisory flags: {hflags}")
        seam = metrics.get("seam") if isinstance(metrics.get("seam"), dict) else {}
        r.warn(seam.get("within_normal_motion") is True, "craft_review.seam",
               "loop seam outside normal frame motion range (advisory; test the loop on a phone)")
        dips = metrics.get("dips") if isinstance(metrics.get("dips"), dict) else {}
        for key, label in (("dips_count", "brightness dips"), ("flashes_count", "brightness flashes")):
            val = dips.get(key, 0)
            r.warn(val == 0, f"craft_review.{key}", f"{val} {label} flagged (advisory; eye check decides)")
        shots = metrics.get("shots")
        r.warn(isinstance(shots, list) and len(shots) >= 1, "craft_review.shots",
               "no per-shot metrics found; re-run craft_review.py with --shots <timeline.json>")
        packet = metrics.get("packet") if isinstance(metrics.get("packet"), dict) else {}
        count = packet.get("image_count")
        r.check(isinstance(count, int) and count >= 1, "craft_review.packet_images",
                f"{count} packet image(s)", "craft_review metrics report no packet images")
        r.warn(isinstance(count, int) and count <= 8, "craft_review.packet_cap",
               f"packet has {count} images; the review packet cap is 8 (4 blind A/B rows)")
    pkt = base / "packet.png"
    r.check(pkt.exists() and pkt.stat().st_size > 0, "craft_review.packet_png",
            f"{pkt.name} present ({pkt.stat().st_size} B)" if pkt.exists() else "",
            f"packet.png missing or empty at {pkt}")
    rep = base / "report.md"
    r.check(rep.exists() and rep.stat().st_size > 0, "craft_review.report_md",
            f"{rep.name} present", f"report.md missing or empty at {rep}")


def validate_audio_master(project: Path, r: Report) -> None:
    """Validate the audio master gate report (scripts/audio_master.py --json)."""
    path = _first_existing([
        project / "audio" / "review" / "audio_master.json",
        project / "qa" / "audio_master.json",
        project / "audio" / "audio_master.json",
    ])
    data = _load_json_artifact(path, "audio_master.report", r)
    if data is None:
        return
    # Allow a full `finish.py --report` file to be saved here; the master block is nested.
    if isinstance(data.get("audioMaster"), dict):
        data = data["audioMaster"]
    r.check(data.get("applied") is True, "audio_master.applied",
            "applied=true", "audio master gate was not applied (no passing AAC candidate)")
    after = data.get("after") if isinstance(data.get("after"), dict) else {}
    try:
        lufs = float(after.get("lufs"))
        r.check(-15.0 <= lufs <= -13.0, "audio_master.lufs",
                f"{lufs:.2f} LUFS within -14 +/-1", f"{lufs:.2f} LUFS outside -14 +/-1")
    except (TypeError, ValueError):
        r.fail("audio_master.lufs", "after.lufs missing/non-numeric")
    try:
        tp = float(after.get("true_peak_dbtp"))
        r.check(tp <= -1.0, "audio_master.true_peak",
                f"{tp:.2f} dBTP <= -1", f"{tp:.2f} dBTP; must be <= -1.0 dBTP")
    except (TypeError, ValueError):
        r.fail("audio_master.true_peak", "after.true_peak_dbtp missing/non-numeric")
    attempts = data.get("attempts")
    r.check(isinstance(attempts, int) and attempts >= 1, "audio_master.attempts",
            f"{attempts} encode attempt(s)", "attempts missing/invalid")


def validate_sound_craft(project: Path, r: Report) -> None:
    """Validate the sound-craft report (scripts/sound_craft.py --json)."""
    path = _first_existing([
        project / "audio" / "review" / "sound_craft.json",
        project / "qa" / "sound_craft.json",
        project / "audio" / "sound_craft.json",
    ])
    data = _load_json_artifact(path, "sound_craft.report", r)
    if data is None:
        return
    cues = data.get("cues")
    cue_count = data.get("cue_count", len(cues) if isinstance(cues, list) else 0)
    r.check(isinstance(cue_count, int) and cue_count >= 1, "sound_craft.cues",
            f"{cue_count} cue(s) reviewed", "no cues reviewed; fill audio/review/cues.json and run sound_craft.py")
    flagged = data.get("flagged_cues", 0)
    r.warn(flagged == 0, "sound_craft.flagged",
           f"{flagged} sound cue(s) flagged (advisory starting values; ear decides)")
    r.warn(str(data.get("overall", "")).upper() == "PASS", "sound_craft.overall",
           f"sound_craft overall={data.get('overall')!r} (advisory); review flagged cues before finishing")


def validate_candidate_ledger(path: Path, r: Report) -> None:
    if not path.exists():
        r.fail("music_pack.candidate_ledger", f"missing candidate licence ledger: {path}")
        return
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            cols = reader.fieldnames or []
            missing = [c for c in REQUIRED_LEDGER_COLS if c not in cols]
            if missing:
                r.fail("music_pack.candidate_ledger.columns", f"missing columns: {', '.join(missing)}")
                return
            rows = list(reader)
    except Exception as e:
        r.fail("music_pack.candidate_ledger.read", f"could not read candidate ledger: {e}")
        return
    r.check(3 <= len(rows) <= 5, "music_pack.candidate_count",
            f"{len(rows)} candidate(s) (3-5)", f"{len(rows)} candidate(s); docs/20 requires 3-5 licensed candidates")
    bad: list[str] = []
    for i, row in enumerate(rows, 2):
        rid = (row.get("asset_id") or f"row{i}").strip() or f"row{i}"
        issues: list[str] = []
        for c in ("asset_id", "title_or_description", "file_path", "source_url", "creator", "licence", "downloaded_date", "used_in"):
            if _is_placeholder_cell(row.get(c) or ""):
                issues.append(f"{c} placeholder/missing")
        if not is_true_cell(row.get("commercial_use")):
            issues.append("commercial_use must be true/yes")
        lic = (row.get("licence") or "").strip().lower()
        if any(bad_lic in lic for bad_lic in ("non-commercial", "noncommercial", "educational only", "personal use", "personal-use", " cc-nc", "by-nc")):
            issues.append("licence looks non-commercial/personal-only")
        if "cc-by" in lic and "cc-by-nc" not in lic and "cc-by-nd" not in lic:
            if not (row.get("attribution_text") or "").strip() or not is_true_cell(row.get("attribution_required")):
                issues.append("CC-BY needs attribution_required=true and attribution_text")
            elif _is_placeholder_cell(row.get("attribution_text") or ""):
                issues.append("attribution_text is still a placeholder")
        if issues:
            bad.append(f"{rid}: " + "; ".join(issues))
    r.check(not bad, "music_pack.candidate_ledger.rows",
            f"all {len(rows)} candidate row(s) valid",
            f"{len(bad)} invalid candidate row(s): " + " | ".join(bad[:4]))


def validate_music_pack(project: Path, r: Report) -> None:
    base = project / "audio" / "music-candidates"
    r.check(base.is_dir(), "music_pack.dir", str(base), f"missing music selection pack directory: {base}")
    choice = base / "OWNER-CHOICE.md"
    if not choice.exists():
        r.fail("music_pack.owner_choice", f"missing OWNER-CHOICE.md at {choice}")
    else:
        text = choice.read_text(encoding="utf-8-sig", errors="replace")
        status_open = re.search(
            r"(?im)^\s*(?:[-*]\s*)?(?:\*\*)?(?:owner\s+)?(?:decision|status|choice|chosen\s+candidate)(?:\*\*)?\s*[:=]\s*(?:\*\*)?\s*(OPEN|TBD|PENDING|WAITING)\b",
            text,
        )
        placeholder = re.search(r"<[^>\n]+>", text)
        ok = bool(text.strip()) and not status_open and not placeholder
        r.check(ok, "music_pack.owner_choice",
                "owner choice recorded (not OPEN/placeholder)",
                "OWNER-CHOICE.md is still OPEN/placeholder; owner must listen to the demos and choose before lock")
    validate_candidate_ledger(base / "candidate-licence-ledger.csv", r)


def validate_scene_log(project: Path, r: Report) -> None:
    path = project / "review" / "review-log.csv"
    if not path.exists():
        r.fail("scene_log.exists", f"missing scene review log: {path}")
        return
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            cols = reader.fieldnames or []
            missing = [c for c in ("scene_id", "status", "locked") if c not in cols]
            if missing:
                r.fail("scene_log.columns", f"missing columns: {', '.join(missing)}")
                return
            rows = list(reader)
    except Exception as e:
        r.fail("scene_log.read", f"could not read scene review log: {e}")
        return
    if len(rows) < 1:
        r.fail("scene_log.rows", "no scene rows; list every 5-12s review block in review/review-log.csv")
        return
    r.pass_("scene_log.rows", f"{len(rows)} scene row(s)")
    bad: list[str] = []
    missing_date: list[str] = []
    seen: set[str] = set()
    for i, row in enumerate(rows, 2):
        sid = (row.get("scene_id") or f"row{i}").strip() or f"row{i}"
        if sid in seen:
            bad.append(f"scene {sid}: duplicate scene_id")
        seen.add(sid)
        status = (row.get("status") or "").strip().upper()
        if status != "APPROVED_LOCKED":
            bad.append(f"scene {sid}: status={status or 'missing'} (must be APPROVED_LOCKED)")
        if not is_true_cell(row.get("locked")):
            bad.append(f"scene {sid}: locked is not true")
        if "approved_date" in cols and not (row.get("approved_date") or "").strip():
            missing_date.append(sid)
    r.check(not bad, "scene_log.approved",
            f"all {len(rows)} scene(s) APPROVED_LOCKED + locked",
            f"{len(bad)} scene log issue(s): " + " | ".join(bad[:6]))
    r.warn(not missing_date, "scene_log.approved_date",
           f"approved_date empty for scene(s): {', '.join(missing_date[:8])}")


def validate_review_ui_config(project: Path, r: Report) -> None:
    """Validate the structured Review-UI scene config when present.

    The config is created by scripts/new_film.py and edited through the local
    review-UI. Missing config is advisory; malformed config is a FAIL because
    an invalid file would break preview/render.
    """
    path = project / "review" / "scene-config.json"
    if not path.exists():
        r.warn(False, "review_ui.scene_config", "review/scene-config.json not found (Review-UI Phase 1 config is scaffolded by new_film.py)")
        return
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception as e:
        r.fail("review_ui.scene_config.parse", f"could not parse {path}: {e}")
        return
    if not isinstance(data, dict) or not isinstance(data.get("scenes"), list) or not data["scenes"]:
        r.fail("review_ui.scene_config.shape", "review/scene-config.json must contain a non-empty scenes list")
        return
    ids = set()
    problems: list[str] = []
    for i, scene in enumerate(data["scenes"], 1):
        if not isinstance(scene, dict):
            problems.append(f"scene {i} is not an object")
            continue
        sid = str(scene.get("id", "")).strip()
        if not sid:
            problems.append(f"scene {i} has no id")
        elif sid in ids:
            problems.append(f"duplicate scene id {sid}")
        ids.add(sid)
        for key in ("start_frame", "end_frame"):
            if not isinstance(scene.get(key), int) or scene.get(key, -1) < 0:
                problems.append(f"scene {sid or i}: {key} must be a non-negative integer")
        if isinstance(scene.get("start_frame"), int) and isinstance(scene.get("end_frame"), int) and scene["end_frame"] <= scene["start_frame"]:
            problems.append(f"scene {sid or i}: end_frame must be greater than start_frame")
        for list_key in ("captions", "labels"):
            if list_key in scene and not isinstance(scene[list_key], list):
                problems.append(f"scene {sid or i}: {list_key} must be a list")
    if problems:
        r.fail("review_ui.scene_config.valid", " | ".join(problems[:6]))
    else:
        r.pass_("review_ui.scene_config.valid", f"{len(data['scenes'])} scene(s) with valid ids and frame ranges")


def validate_project(project: Path, r: Report) -> None:
    if not project.is_dir():
        r.fail("project.dir", f"project directory not found: {project}")
        return
    r.pass_("project.dir", str(project))
    validate_craft_review(project, r)
    validate_audio_master(project, r)
    validate_sound_craft(project, r)
    validate_music_pack(project, r)
    validate_scene_log(project, r)
    validate_review_ui_config(project, r)


def main(argv: list[str] | None = None) -> int:
    # Windows consoles default to cp1252; keep unicode check labels from crashing.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="Preflight validator for new-standard short-form briefs, sound licence ledgers and project artefacts.")
    ap.add_argument("--brief", required=True, help="path to film-brief.json")
    ap.add_argument("--ledger", required=True, help="path to sound-licence-ledger.csv")
    ap.add_argument("--project", help="project directory: also validate craft-review packet, audio-master report, sound-craft report, music pack OWNER-CHOICE and scene review log (default check for new films)")
    ap.add_argument("--json", action="store_true", help="emit JSON report")
    args = ap.parse_args(argv)

    r = Report()
    bp = Path(args.brief)
    if not bp.exists():
        print(f"ERROR: brief not found: {bp}", file=sys.stderr)
        return 2
    try:
        brief = load_json(bp)
    except Exception as e:
        print(f"ERROR: could not parse brief JSON: {e}", file=sys.stderr)
        return 2

    validate_brief(brief, r)
    validate_ledger(Path(args.ledger), r)
    if args.project:
        validate_project(Path(args.project), r)
    else:
        r.add("WARN", "project.artefacts",
              "not validated: pass --project <project> to check craft review, audio master, sound craft, music OWNER-CHOICE, scene review log and review-UI config")
    overall = r.overall()
    counts = {k: sum(1 for x in r.items if x["level"] == k) for k in ("PASS", "WARN", "FAIL")}
    if args.json:
        print(json.dumps({"overall": overall, "counts": counts, "checks": r.items}, indent=2, ensure_ascii=False))
    else:
        for x in r.items:
            if x["level"] != "PASS":
                print(f"[{x['level']}] {x['check']}: {x['detail']}")
        print(f"New-standard film preflight: {overall} — {counts['PASS']} PASS / {counts['WARN']} WARN / {counts['FAIL']} FAIL")
        if overall == "FAIL":
            print("Fix FAIL items before production/publish. WARN items need explicit owner acceptance or a fix.")
    return 0 if overall in ("PASS", "WARN") else 1


if __name__ == "__main__":
    raise SystemExit(main())
