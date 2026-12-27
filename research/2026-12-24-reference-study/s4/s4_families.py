#!/usr/bin/env python3
"""Phrase-family counts over Ver and Zack 150-s / full-Shorts ASR transcripts (traceable basis for the phrase tables)."""
import json, glob, re, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
S4 = Path(__file__).resolve().parent
ROOT = S4.parent

FAMILIES = {
    "expectation_break": r"\b(?:you might (?:think|be thinking)|you'd expect|you may have heard|contrary to|might seem|a lot of people (?:think|would say)|you'd think|you probably|you'd never guess)\b",
    "this_is_a_video_about": r"\b(?:this is a video about|in this video)\b",
    "heres_how_why": r"\bhere(?:'s| is) (?:how|why)\b",
    "imagine_picture": r"\b(?:imagine|picture this)\b",
    "what_if": r"\bwhat if\b",
    "so_what_what_if_what_about": r"\b(?:so what|what if|what about)\b",
    "like_a_kind_of_like": r"\b(?:like a|kind of like|sort of like)\b",
    "as_tall_as_the_size_of_about_the_same": r"\b(?:as tall as|the size of|about the same|same (?:impact|amount) as)\b",
    "not_just_not_only": r"\bnot (?:just|only)\b",
    "actually": r"\bactually\b",
    "just_simply_basically": r"\b(?:just|simply|basically)\b",
    "sentence_initial_okay_well_so": r"(?:^|[.!?]\s+)(?:okay|well|so)\b",
    "probably_maybe_might": r"\b(?:probably|maybe|might)\b",
    "lets_were_going_to": r"\b(?:let's|we're going to|we are going to|i'm going to)\b",
    "you_might_think_literal": r"\byou might think\b",
    "but_heres_the_thing": r"\bbut here's the thing\b|\bhere's the thing\b",
    "kind_of_sort_of": r"\b(?:kind of|sort of)\b",
    "i_mean": r"\bi mean\b",
}

out = {}
for name, plat in (("ver", "ver"), ("zack", "zack")):
    recs = [json.loads(Path(f).read_text(encoding="utf-8")) for f in sorted(glob.glob(str(ROOT / "data" / plat / "*.json")))]
    words = sum(r["language"]["n_words"] for r in recs)
    res = {"n": len(recs), "words": words, "families": {}}
    for k, pat in FAMILIES.items():
        hits = sum(len(re.findall(pat, r["language"]["full_text"], re.I)) for r in recs)
        clips = sum(1 for r in recs if re.search(pat, r["language"]["full_text"], re.I))
        res["families"][k] = {"hits": hits, "clips": clips, "pct_clips": round(100 * clips / len(recs), 1),
                              "per_1000_words": round(1000 * hits / words, 2)}
    # you/your in first 15 s and first 30 s (word timings)
    n15 = n30 = 0
    for r in recs:
        w = r["audio"]["word_timings"]
        n15 += any(re.match(r"(?i)^you(?:r|'re|'ll|'ve)?\b", x["word"]) for x in w if x["start"] < 15)
        n30 += any(re.match(r"(?i)^you(?:r|'re|'ll|'ve)?\b", x["word"]) for x in w if x["start"] < 30)
    res["you_in_first15s_clips"] = n15
    res["you_in_first30s_clips"] = n30
    res["you_in_first_sentence_clips"] = sum(1 for r in recs if re.search(r"\b(?:you|your|you're|you'll|you've)\b", r["language"]["first_sentence"], re.I))
    res["i_me_my_in_first_sentence_clips"] = sum(1 for r in recs if re.search(r"\b(?:I|I'm|I've|I'd|me|my)\b", r["language"]["first_sentence"]))
    # narrated-only sensitivity (Zack: excludes the ASR-failed fRB508Qj3eQ, whose hallucinated line contains "you")
    nar = [r for r in recs if r["id"] != "fRB508Qj3eQ"]
    res["narrated_n"] = len(nar)
    res["you_in_first15s_clips_narrated"] = sum(1 for r in nar if any(re.match(r"(?i)^you(?:r|'re|'ll|'ve)?\b", x["word"]) for x in r["audio"]["word_timings"] if x["start"] < 15))
    res["you_in_first30s_clips_narrated"] = sum(1 for r in nar if any(re.match(r"(?i)^you(?:r|'re|'ll|'ve)?\b", x["word"]) for x in r["audio"]["word_timings"] if x["start"] < 30))
    out[name] = res

(S4 / "s4_families.json").write_text(json.dumps(out, indent=1), encoding="utf-8")

print("| Pattern (regex family) | Ver hits | Ver clips | Ver /1k words | Zack hits | Zack clips | Zack /1k words |")
print("|---|---|---|---|---|---|---|")
for k in FAMILIES:
    v = out["ver"]["families"][k]; z = out["zack"]["families"][k]
    print(f"| {k} | {v['hits']} | {v['clips']}/{out['ver']['n']} | {v['per_1000_words']} | {z['hits']} | {z['clips']}/{out['zack']['n']} | {z['per_1000_words']} |")
print("ver you first15/30:", out["ver"]["you_in_first15s_clips"], out["ver"]["you_in_first30s_clips"], "| zack:", out["zack"]["you_in_first15s_clips"], out["zack"]["you_in_first30s_clips"])
