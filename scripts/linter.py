#!/usr/bin/env python3
"""Filmcraft script linter.

Catches the tells that make a script read as machine-written before any voice is
recorded: dashes, stock phrases, "not X but Y", rule-of-three lists, hedging,
inflation, standalone slogan lines (no link to the line before).

Usage:
    python linter.py script.json [--target-words 140] [--json report.json] [--quiet]

script.json:
    {"title": "...", "lines": [{"id": "L1", "text": "..."}, ...]}

Exit code 1 when any ERROR is found, 0 otherwise.
"""
import argparse
import json
import re
import sys

# ---------------------------------------------------------------- rules

DASH_PATTERNS = [
    (r"\u2014", "em dash (U+2014)"),
    (r"\u2013", "en dash (U+2013)"),
    (r"\u2015", "horizontal bar (U+2015)"),
    (r"\s--\s", "double hyphen used as a dash"),
]

# Phrases that read as generated text (case-insensitive, word-boundary aware).
BANNED = [
    # contrast constructions
    (r"\bnot\s+just\b", "AI contrast: 'not just ...'"),
    (r"\bnot\s+only\b", "AI contrast: 'not only ...'"),
    (r"\bit'?s\s+not\s+about\b", "AI contrast: 'it's not about ...'"),
    (r"\bmore\s+than\s+just\b", "AI contrast: 'more than just ...'"),
    (r"\bisn'?t\s+just\b", "AI contrast: 'isn't just ...'"),
    (r"\bnot\s+(?:a|an|the|one|some|your|our|their|about)\s+\w+(?:[\s,]+(?:a|an|the|one|some|your|our|their)?\s*\w+){0,4}\s+but\b", "AI contrast: 'not X but Y'"),
    # stock verbs / adjectives
    (r"\b(?:serves?|stands?)\s+as\b", "stock verb: 'serves/stands as'"),
    (r"\bmarks?\s+(?:a|an|the)\b", "stock verb: 'marks a ...'"),
    (r"\b(?:pivotal|landmark|monumental|iconic|groundbreaking|revolutionary|game[- ]chang\w*|cutting[- ]edge|state[- ]of[- ]the[- ]art|transformative|unprecedented|seamless|meticulous\w*|vibrant|bustling|profound|myriad|plethora|tapestry|testament)\b", "stock adjective/noun"),
    (r"\b(?:delve|dive\s+into|unleash\w*|usher\w*|underscor\w*|showcas\w*|elevate|empower|harness|leverage|revolutioni[sz]e|skyrocket\w*|pave[sd]?\s+the\s+way|reimagin\w*|embark\w*)\b", "stock verb"),
    (r"\b(?:paves?\s+the\s+way|ushers?\s+in|sets?\s+the\s+stage|at\s+the\s+forefront|in\s+the\s+realm|a\s+new\s+era|the\s+dawn\s+of|chang\w*\s+the\s+game|push(?:es|ing)?\s+the\s+boundar\w*|where\s+innovation\s+meets)\b", "stock phrase"),
    (r"\b(?:journey|realm|landscape|narrative|paradigm|synerg\w*)\b", "abstract business word"),
    (r"\bfirst\s+time\s+in\s+history\b", "inflation: 'first time in history' (state the fact plainly)"),
    (r"\b(?:never\s+before\s+seen|history\s+(?:was|is)\s+made|one\s+small\s+step)\b", "inflation"),
    (r"\b(?:in\s+today'?s|in\s+a\s+world\s+where|imagine\s+a|picture\s+this|here'?s\s+the\s+thing|let'?s\s+dive|buckle\s+up|stay\s+tuned|but\s+wait)\b", "stock opener / filler"),
    (r"\bthe\s+result\s*\?|\bwhat\s+happens\s+next\s*\?|\bso\s+what\s+does\s+that\s+mean\s*\?|\bwhy\s+does\s+this\s+matter\s*\?", "fake suspense question"),
    (r"\b(?:in\s+conclusion|ultimately|furthermore|moreover|in\s+summary|at\s+the\s+end\s+of\s+the\s+day|when\s+all\s+is\s+said\s+and\s+done)\b", "recap / filler connective"),
    (r"\b(?:it\s+is\s+worth\s+noting|needless\s+to\s+say|arguably|it\s+could\s+be\s+said|some\s+might\s+say)\b", "hedging"),
    # Briticised/AI-isms
    (r"\b(?:crucial|essential|vital|key)\s+(?:step|role|part|moment|piece)\b", "stock descriptor"),
]

# Words that, if a line starts with them (or the line shares a content word with
# the previous one), count as a link back to the previous line.
LINK_STARTERS = {
    "that", "this", "it", "its", "it's", "they", "them", "their", "there", "these",
    "those", "he", "she", "his", "her", "and", "but", "so", "then", "now", "also",
    "still", "yet", "or", "nor", "the", "that's", "what", "which", "who", "because",
}

STOP = {"the", "a", "an", "and", "or", "but", "to", "of", "in", "on", "at", "for", "with", "is", "are", "was", "were", "be", "been", "it", "its", "this", "that", "they", "them", "their", "we", "our", "you", "your", "he", "she", "his", "her", "as", "by", "from", "into", "up", "out", "about", "what", "which", "who", "will", "would", "can", "could", "has", "have", "had", "do", "does", "did", "not", "no", "so", "if", "than", "then", "there", "here", "like", "more", "one", "all", "just", "too", "very"}


def sentence_split(text: str):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


def words(text: str):
    return re.findall(r"[A-Za-z0-9'\-]+", text)


def content_words(text: str):
    return {w.lower().strip("'-") for w in words(text) if len(w) >= 3 and w.lower() not in STOP}


def lint(script: dict, target_words: int = 140):
    errors, warnings = [], []
    lines = script.get("lines", [])
    if not lines:
        return ["no lines in script"], [], {}

    all_text = " ".join(l["text"] for l in lines)
    total_words = len(words(all_text))

    # --- per line checks
    for i, ln in enumerate(lines):
        lid, text = ln.get("id", f"L{i+1}"), ln["text"]

        for pat, name in DASH_PATTERNS:
            if re.search(pat, text):
                errors.append(f"{lid}: {name} found")

        for pat, name in BANNED:
            m = re.search(pat, text, flags=re.I)
            if m:
                errors.append(f"{lid}: {name}: '{m.group(0)}'")

        if "?" in text:
            warnings.append(f"{lid}: question mark, check it is not fake suspense")
        if "!" in text:
            warnings.append(f"{lid}: exclamation mark (reads as ad copy)")
        for w in re.findall(r"\b[A-Z]{3,}\b", text):
            warnings.append(f"{lid}: ALL-CAPS word '{w}'")

        sents = sentence_split(text)
        for s in sents:
            sw = len(words(s))
            if sw > 24:
                warnings.append(f"{lid}: {sw}-word sentence, hard to say in one breath: '{s[:60]}...'")

        # rule of three: "X, Y, and Z" inside one sentence
        for s in sents:
            if re.search(r"\b\w+,\s+\w+,\s+and\s+\w+", s):
                warnings.append(f"{lid}: possible rule-of-three list: '{s[:70]}'")

        # slash-list or too many numbers in one line
        nums = re.findall(r"\b\d[\d,]*\b", text)
        if len(nums) > 2:
            warnings.append(f"{lid}: {len(nums)} numbers in one line ({', '.join(nums)}); viewers cannot hold more than two")

    # --- whole-script checks
    if total_words > target_words:
        warnings.append(f"script is {total_words} words (budget {target_words}); trim before recording")
    speech_sec = total_words / 3.2
    if speech_sec > 62:
        warnings.append(f"estimated speech {speech_sec:.0f}s; sparse narration is the house style")

    sents_all = [s for l in lines for s in sentence_split(l["text"])]
    lens = [len(words(s)) for s in sents_all]
    if lens:
        mean = sum(lens) / len(lens)
        var = sum((x - mean) ** 2 for x in lens) / len(lens)
        std = var ** 0.5
        if std < 2.0 and len(lens) >= 4:
            warnings.append(f"sentence lengths are too uniform (mean {mean:.1f}, sd {std:.1f}); vary short and long")
        if mean > 16:
            warnings.append(f"average sentence is {mean:.1f} words; spoken lines want about 8 to 14")

    # --- linkage: each line must pick up the one before it
    links = []
    for i in range(1, len(lines)):
        prev, cur = lines[i - 1]["text"], lines[i]["text"]
        first = re.sub(r"[^a-z']", "", words(cur)[0].lower()) if words(cur) else ""
        shared = content_words(prev) & content_words(cur)
        # anaphoric adverbs/pronouns count as a link even though they are stop-words
        back_refs = {"there", "that", "this", "it", "its", "they", "them", "their", "one", "here", "then"}
        prev_refs = back_refs & {w.lower() for w in words(prev)}
        cur_refs = back_refs & {w.lower() for w in words(cur)}
        anaphora = prev_refs & cur_refs
        ok = first in LINK_STARTERS or bool(shared) or bool(anaphora)
        shared = sorted(set(shared) | anaphora)
        links.append({"from": lines[i - 1].get("id"), "to": lines[i].get("id"), "ok": ok,
                      "firstWord": first, "shared": sorted(shared)})
        if not ok:
            errors.append(f"{lines[i].get('id', i+1)}: does not pick up the line before (starts with '{first}', shares no content word)")

    # pronoun/reference reuse across the whole piece (cohesion)
    stats = {
        "lines": len(lines), "words": total_words, "sentences": len(sents_all),
        "avgSentenceWords": round(sum(lens) / len(lens), 1) if lens else 0,
        "sentenceSd": round((sum((x - (sum(lens) / len(lens))) ** 2 for x in lens) / len(lens)) ** 0.5, 2) if lens else 0,
        "estimatedSpeechSec": round(speech_sec, 1),
        "shortestSentence": min(lens) if lens else 0, "longestSentence": max(lens) if lens else 0,
        "links": links,
    }
    return errors, warnings, stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--target-words", type=int, default=140)
    ap.add_argument("--json")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    script = json.load(open(a.script, "r", encoding="utf-8"))
    errors, warnings, stats = lint(script, a.target_words)
    if not a.quiet:
        print(f"Filmcraft linter: {script.get('title', '?')}  ({stats['lines']} lines, {stats['words']} words, ~{stats['estimatedSpeechSec']}s speech)")
        print(f"sentences: avg {stats['avgSentenceWords']} words, sd {stats['sentenceSd']}, shortest {stats['shortestSentence']}, longest {stats['longestSentence']}")
        for l in stats["links"]:
            print(f"  link {l['from']} -> {l['to']}: {'ok ' if l['ok'] else 'BROKEN'} (starts '{l['firstWord']}', shared: {', '.join(l['shared']) or 'none'})")
        for w in warnings:
            print("WARN  " + w)
        for e in errors:
            print("ERROR " + e)
        print(f"RESULT {'PASS' if not errors else 'FAIL'}  errors={len(errors)} warnings={len(warnings)}")
    if a.json:
        json.dump({"errors": errors, "warnings": warnings, "stats": stats}, open(a.json, "w", encoding="utf-8"), indent=2)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
