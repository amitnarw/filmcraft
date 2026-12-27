#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Preflight validator for new-standard Contact Sheet short-form films.

Accepts film_number 2 (the renumbered launch film, formerly Film 004) and
Film 004+, validating the project brief JSON and sound licence ledger CSV
against the working rules in docs/18-film004-shortform-playbook.md.

Narrator types: 'human' (default for future films) or 'synthetic_local'
(Film 002 owner override, 27 Dec 2026: local open-weight synthetic narration
with model/speaker/generation_scope/disclosure recorded). Sound ai_audio may
be true only for a synthetic_local narrator and then requires ai_audio_scope.

Usage:
    python scripts/validate_film004.py --brief <film004-brief.json> --ledger <sound-licence-ledger.csv>
    python scripts/validate_film004.py --brief ... --ledger ... --json

Exit codes: 0 = PASS (warnings allowed), 1 = FAIL, 2 = usage/file error.
This checks the brief and ledger, not artistic quality; human watching and
listening remain the final gates.
"""

from __future__ import annotations

import argparse
import csv
import json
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
ALLOWED_NARRATOR_TYPES = {"human", "synthetic_local"}  # synthetic_local = Film 002 owner override, 27 Dec 2026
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
    fn_ok = isinstance(fn, int) and not isinstance(fn, bool) and (fn == 2 or fn >= 4)
    r.check(fn_ok, "identity.film_number", f"Film {fn} (002 renumbered launch or 004+)",
            "film_number must be 2 (renumbered launch) or an integer ≥ 4 for this playbook")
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

    # Narrator
    n = as_dict(b.get("narrator"), "narrator", r)
    if n:
        ntype = n.get("type")
        r.check(ntype in ALLOWED_NARRATOR_TYPES, "narrator.type", f"type={ntype!r}",
                "narrator.type must be 'human' (default) or 'synthetic_local' "
                "(Film 002 owner override, 27 Dec 2026, local open-weight synthetic narration)")
        r.check(bool(str(n.get("name", "")).strip()), "narrator.name", "name present", "narrator.name missing")
        bool_true(n, "consistent_channel_voice", "narrator", r)
        bool_true(n, "approved", "narrator", r)
        bool_false(n, "placeholder", "narrator", r)
        if ntype == "synthetic_local":
            r.check(bool(str(n.get("licence", "")).strip()), "narrator.licence",
                    "model/output licence recorded", "narrator.licence missing (record model licence/usage terms)")
            r.check(bool(str(n.get("model", "")).strip()), "narrator.model",
                    f"model={n.get('model')!r}", "narrator.model missing for synthetic_local")
            r.check(bool(str(n.get("speaker", "")).strip()), "narrator.speaker",
                    f"speaker={n.get('speaker')!r}", "narrator.speaker missing for synthetic_local")
            scope = str(n.get("generation_scope", "")).strip()
            r.check(bool(scope) and "local" in scope.lower(), "narrator.generation_scope",
                    f"generation_scope={scope!r}",
                    "narrator.generation_scope must be non-empty and state local generation for synthetic_local")
            bool_true(n, "disclosure", "narrator", r)
        else:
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
        if n.get("type") == "synthetic_local":
            # Film 002 owner override (27 Dec 2026): synthetic narration is AI audio;
            # music/ambience/foley remain licensed/recorded.
            r.check(s.get("ai_audio") is True, "sound.ai_audio",
                    "true (synthetic narration only; see sound.ai_audio_scope)",
                    "must be true for synthetic_local narration (owner override, Film 002)")
            scope = s.get("ai_audio_scope")
            r.check(isinstance(scope, str) and bool(scope.strip()), "sound.ai_audio_scope",
                    "ai_audio_scope present", "sound.ai_audio_scope must be a non-empty string when ai_audio is true")
        else:
            r.check(s.get("ai_audio") is False, "sound.ai_audio", "false",
                    "must be false (human-narrator default; ai_audio true only allowed for synthetic_local, Film 002 owner override)")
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


def main(argv: list[str] | None = None) -> int:
    # Windows consoles default to cp1252; keep unicode check labels from crashing.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="Preflight validator for new-standard (Film 002 renumbered launch, Film 004+) short-form briefs and sound licence ledgers.")
    ap.add_argument("--brief", required=True, help="path to film004-brief.json")
    ap.add_argument("--ledger", required=True, help="path to sound-licence-ledger.csv")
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
