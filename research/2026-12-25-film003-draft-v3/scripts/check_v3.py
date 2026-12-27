"""Film 003 draft v3 checker (25 Dec 2026).

Tokenisation matches research/2026-12-24-reference-study/scripts/s5_draft_check.py:
    TOKEN = re.compile(r"[A-Za-z0-9']+")
so HYPHENATED COMPOUNDS COUNT AS TWO TOKENS (twenty-nine, megawatt-day,
thirty-seven, eighty-three).  Contractions use 01's published list;
possessives (PJM's) excluded.

Run from this directory:  python scripts/check_v3.py
Writes timing.json and caption-schedule.json next to this directory.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DRAFT = [
    ("s1", "Your bill is rising, and AI is part of why.", "C1"),
    ("s2", "AI data centers use enormous power, paying for it.", "C2 + C3"),
    ("s3", "So why is yours up?", "C3 -> C4 question"),
    ("s4", "Because the grid stays ready, pays plants to sit ready, spreading costs, including your bill.", "C4"),
    ("s5", "PJM's reserve power cost twenty-nine dollars a megawatt-day starting June 2024.", "C5 name + C6"),
    ("s6", "But the latest auction capped at three hundred thirty-seven dollars, eighty-three cents a megawatt-day.", "C7"),
    ("s7", "PJM's independent monitor estimates data centers added twenty-nine point four billion in capacity costs.", "C8 + C5 name"),
    ("s8", "Then a law made new data centers pay their own grid upgrades.", "C9"),
    ("s9", "Existing bill costs stay.", "C9 existing costs"),
    ("s10", "AI isn't the only reason your bill is rising, but it's part of it now, you're paying for it monthly.", "C10"),
]

# Trivial alternative variant: restore "every month" for "monthly" (s10 +1 token -> 121).
ALT_A = [(sid, text.replace("monthly.", "every month.") if sid == "s10" else text, claim)
         for sid, text, claim in DRAFT]

V2_LENGTHS = [11, 9, 6, 20, 16, 17, 16, 13, 5, 21]  # 05 section 4.7, 134 tokens

# 50 direct-swap chunks for the primary 120-token draft.  Each entry is the
# intended on-screen text (numbers spelled as the narrator says them).
CHUNKS = [
    ("s1", "Your bill is"),
    ("s1", "rising, and"),
    ("s1", "AI is part"),
    ("s1", "of why"),
    ("s2", "AI data centers"),
    ("s2", "use enormous"),
    ("s2", "power, paying"),
    ("s2", "for it"),
    ("s3", "So why"),
    ("s3", "is yours up"),
    ("s4", "Because the grid"),
    ("s4", "stays ready"),
    ("s4", "pays plants to"),
    ("s4", "sit ready"),
    ("s4", "spreading costs"),
    ("s4", "including your bill"),
    ("s5", "PJM's reserve"),
    ("s5", "power cost"),
    ("s5", "twenty-nine dollars"),
    ("s5", "a megawatt-day"),
    ("s5", "starting June"),
    ("s5", "2024"),
    ("s6", "But the latest"),
    ("s6", "auction capped at"),
    ("s6", "three hundred"),
    ("s6", "thirty-seven dollars"),
    ("s6", "eighty-three cents"),
    ("s6", "a megawatt-day"),
    ("s7", "PJM's independent"),
    ("s7", "monitor estimates"),
    ("s7", "data centers added"),
    ("s7", "twenty-nine"),
    ("s7", "point four billion"),
    ("s7", "in capacity costs"),
    ("s8", "Then a law"),
    ("s8", "made new"),
    ("s8", "data centers pay"),
    ("s8", "their own grid"),
    ("s8", "upgrades"),
    ("s9", "Existing"),
    ("s9", "bill costs"),
    ("s9", "stay"),
    ("s10", "AI isn't the"),
    ("s10", "only reason"),
    ("s10", "your bill is"),
    ("s10", "rising, but it's"),
    ("s10", "part of it"),
    ("s10", "now, you're paying"),
    ("s10", "for it"),
    ("s10", "monthly"),
]

TOKEN = re.compile(r"[A-Za-z0-9']+")
TURNS = ("but", "so", "then", "now", "well", "because")
CONTRACTION = re.compile(
    r"\b(?:i'm|i've|i'll|i'd|you're|you've|you'll|you'd|we're|we've|we'll|we'd|"
    r"they're|they've|they'll|they'd|isn't|aren't|wasn't|weren't|don't|doesn't|didn't|"
    r"haven't|hasn't|hadn't|won't|wouldn't|can't|couldn't|shouldn't|let's|that's|there's|"
    r"what's|who's|here's|it's|gonna|wanna|kinda|sorta)\b",
    re.I,
)
FORMAL = re.compile(r"\b(?:moreover|furthermore|additionally|however|therefore|thus|hence|consequently|nevertheless|nonetheless|in addition|in conclusion|firstly|secondly|finally)\b", re.I)
NEWS_TS = re.compile(r"\b(?:this week|this month|today|yesterday|tomorrow|last week|last month|recently|earlier this year)\b", re.I)

PAUSE1 = 0.4  # after s2, before s3
PAUSE2 = 0.4  # after s9, before s10
PAUSES_TOTAL = PAUSE1 + PAUSE2
TAIL = 0.6
TOTAL_S = PAUSES_TOTAL + TAIL  # 1.40
GATE_LO, GATE_HI = 44.4, 45.0
PACES = {"base_2.735": 2.735, "retry_2.784": 2.784, "target_3.09": 3.09}


def toks(text):
    return TOKEN.findall(text)


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.?!])\s+", text.strip()) if s.strip()]


def status(total):
    if GATE_LO <= total <= GATE_HI:
        return "PASS"
    return "FAIL-high" if total > GATE_HI else "FAIL-low"


def check_draft(draft, name):
    all_text = " ".join(t for _, t, _ in draft)
    counts = [len(toks(t)) for _, t, _ in draft]
    total = sum(counts)
    n_sents = sum(len(sentences(t)) for _, t, _ in draft)
    mean = total / len(counts)
    srt = sorted(counts)
    median = (srt[4] + srt[5]) / 2 if len(srt) % 2 == 0 else srt[len(srt) // 2]
    turns = [(sid, toks(t)[0].lower()) for sid, t, _ in draft if toks(t)[0].lower() in TURNS]
    run = best = 0
    for _, t, _ in draft:
        if toks(t)[0].lower() in TURNS:
            run = 0
        else:
            run += 1
            best = max(best, run)
    contractions = CONTRACTION.findall(all_text)
    you = len(re.findall(r"\byou\b|\byour\b|\byours\b|\byou're\b", all_text, re.I))
    first_person = len(re.findall(r"\bi\b|\bme\b|\bmy\b", all_text, re.I))
    numeric = [sid for sid, t, _ in draft
               if re.search(r"\b(one|two|three|four|five|six|seven|eight|nine|ten|twenty-nine|thirty-seven|eighty-three|point|billion|2024)\b", t, re.I)]
    gates = {
        "sentences_10_to_12": 10 <= n_sents <= 12,
        "mean_10_to_14": 10 <= mean <= 14,
        "carriers_ge15_at_least_3": sum(1 for c in counts if c >= 15) >= 3,
        "short_le8_at_least_2": sum(1 for c in counts if c <= 8) >= 2,
        "final_16_to_22": 16 <= counts[-1] <= 22,
        "final_unique_longest": counts[-1] > max(counts[:-1]),
        "max_le_22": max(counts) <= 22,
        "core_turns_ge3": len(turns) >= 3,
        "core_turns_expected_So_Because_But_Then": [x[1] for x in turns] == ["so", "because", "but", "then"],
        "turn_free_run_le3": best <= 3,
        "exactly_1_question": all_text.count("?") == 1,
        "question_not_opening": "?" not in draft[0][1],
        "contractions_eq_3": len(contractions) == 3,
        "first_person_0": first_person == 0,
        "no_colon_semicolon_emdash": all_text.count(":") == 0 and all_text.count(";") == 0 and all_text.count("\u2014") == 0,
        "formal_connectives_0": not FORMAL.search(all_text),
        "news_timestamps_0": not NEWS_TS.search(all_text),
        "numeric_sentences_le4": len(numeric) <= 4,
    }
    runtimes = {}
    for label, p in PACES.items():
        speech = total / p
        span = speech + PAUSES_TOTAL
        tot = span + TAIL
        runtimes[label] = {
            "profile_wps": p,
            "speech_s": round(speech, 4),
            "speech_span_with_pauses_s": round(span, 4),
            "total_s": round(tot, 4),
            "delivered_wps": round(total / span, 4),
            "gate_status": status(tot),
        }
    print(f"\n=== {name} ===")
    for sid, text, claim in draft:
        print(f"{sid:>4} {len(toks(text)):>2}w [{claim}] {text}")
    print("tokens:", total, "lengths:", counts, "mean:", round(mean, 2), "median:", median,
          "min/max:", min(counts), max(counts))
    print("turns:", turns, "longest turn-free run:", best)
    print("contractions:", len(contractions), contractions, f"({100*len(contractions)/total:.2f}/100w)",
          "| you-family:", you, "| first-person:", first_person, "| numeric sents:", numeric)
    for k, v in gates.items():
        print(("PASS " if v else "FAIL ") + k)
    print("all shape/language gates:", "PASS" if all(gates.values()) else "FAIL")
    for label, r in runtimes.items():
        print(f"  {label}: speech {r['speech_s']:.2f}s span {r['speech_span_with_pauses_s']:.2f}s "
              f"total {r['total_s']:.2f}s delivered_wps {r['delivered_wps']:.3f} -> {r['gate_status']}")
    return counts, total, runtimes, gates


def build_timing(draft, counts, total):
    sentences_out = []
    for label, p in (("target_3.09", 3.09), ("retry_2.784", 2.784), ("base_2.735", 2.735)):
        pass
    for i, ((sid, text, claim), n) in enumerate(zip(draft, counts)):
        pauses_before = PAUSE1 if sid == "s3" else (PAUSE2 if sid == "s10" else 0.0)
        sentences_out.append({
            "id": sid, "tokens": n, "claim": claim, "text": text,
            "target_duration_3.09_s": round(n / 3.09, 4),
            "target_duration_2.784_s": round(n / 2.784, 4),
            "target_duration_2.735_s": round(n / 2.735, 4),
            "pause_before_s": pauses_before,
        })
    for label, p in (("target_3.09", 3.09), ("retry_2.784", 2.784), ("base_2.735", 2.735)):
        t = 0.0
        for i, row in enumerate(sentences_out):
            t += row["pause_before_s"]
            row[f"start_{label}_s"] = round(t, 4)
            d = row["tokens"] / p
            row[f"dur_{label}_s"] = round(d, 4)
            t += d
        # t = last word end (speech + 0.8 pauses)
        total_s = t + TAIL
        sentences_out_meta = None
    timing = {
        "status": "DRAFT v3 - projected arithmetic only; NOT voiced; claim-owner sign-off + clean human anchor test required",
        "tokenizer": "re.findall(r\"[A-Za-z0-9']+\") - hyphenated compounds count as 2 tokens (same as study s5_draft_check.py)",
        "draft": "draft-v3 primary 120 tokens", "total_tokens": total,
        "pause_1_before_s3_s": PAUSE1, "pause_2_before_s10_s": PAUSE2,
        "pauses_total_s": PAUSES_TOTAL, "tail_s": TAIL,
        "head_s": 0.0,
        "sentences": sentences_out,
        "totals": {},
    }
    for label, p in (("target_3.09", 3.09), ("retry_2.784", 2.784), ("base_2.735", 2.735)):
        speech = total / p
        span = speech + PAUSES_TOTAL
        tot = span + TAIL
        last_start = sentences_out[-1][f"start_{label}_s"]
        timing["totals"][label] = {
            "profile_wps": p,
            "speech_s": round(speech, 4),
            "speech_span_with_pauses_s": round(span, 4),
            "total_s": round(tot, 4),
            "delivered_wps": round(total / span, 4),
            "last_word_end_s": round(span, 4),
            "landing_start_s": last_start,
            "landing_start_fraction": round(last_start / tot, 4),
            "pace_gate_44.4_45.0": status(tot),
            "density": round(span / tot, 4),
        }
    timing["note_137"] = ("At 2.735 wps total 45.276 s is 0.276 s over 45.0; at 2.784 wps total 44.503 s PASSES. "
                           "No single N=118-121 passes BOTH 2.735 and 2.784 under N/p + 1.40 in 44.4-45.0. "
                           "At 3.09 wps this 120-token fallback under-runs (40.24 s); if a clean human anchor reaches "
                           "3.08-3.10 wps use the 134-token v2 script instead.")
    return timing


def build_caption_schedule(draft, counts):
    # verify chunk coverage in order
    idx = 0
    per_sentence = {sid: toks(text) for sid, text, _ in draft}
    flat = [(sid, tok) for sid, text, _ in draft for tok in toks(text)]
    flat_chunks = []
    for sid, text in CHUNKS:
        ct = toks(text)
        flat_chunks.extend((sid, t) for t in ct)
    coverage_ok = flat_chunks == flat
    # per-sentence chunk token sums
    sent_chunk_tokens = {}
    for sid, text in CHUNKS:
        sent_chunk_tokens[sid] = sent_chunk_tokens.get(sid, 0) + len(toks(text))
    sum_ok = all(sent_chunk_tokens.get(sid, 0) == len(per_sentence[sid]) for sid, _, _ in draft)
    counts_dist = {}
    chunks_out = []
    for i, (sid, text) in enumerate(CHUNKS, 1):
        n = len(toks(text))
        counts_dist[n] = counts_dist.get(n, 0) + 1
        chunks_out.append({
            "index": i, "sentence": sid, "text": text,
            "display_words": len(text.replace(",", "").split()),
            "tokens": n,
            "estimated_duration_2.784_s": round(n / 2.784, 3),
            "estimated_duration_3.09_s": round(n / 3.09, 3),
            "swap": "direct (instant, zero gap)",
        })
    total_chunks = len(chunks_out)
    total_tokens = sum(c["tokens"] for c in chunks_out)
    dur_2784 = sum(c["estimated_duration_2.784_s"] for c in chunks_out)
    dur_309 = sum(c["estimated_duration_3.09_s"] for c in chunks_out)
    durs_2784 = sorted(c["estimated_duration_2.784_s"] for c in chunks_out)
    med_2784 = (durs_2784[total_chunks // 2 - 1] + durs_2784[total_chunks // 2]) / 2
    schedule = {
        "status": "DRAFT v3 caption schedule (50 chunks; 120-token primary draft); NOT voiced - swap timings must be rebuilt from faster-whisper word timestamps of the final takes",
        "coverage_all_words_in_order": coverage_ok,
        "per_sentence_token_sum_matches_draft": sum_ok,
        "total_chunks": total_chunks,
        "total_tokens": total_tokens,
        "tokens_per_chunk_distribution": {str(k): v for k, v in sorted(counts_dist.items())},
        "mean_tokens_per_chunk": round(total_tokens / total_chunks, 2),
        "estimated_total_chunk_duration_2.784_s": round(dur_2784, 3),
        "estimated_total_chunk_duration_3.09_s": round(dur_309, 3),
        "median_chunk_duration_2.784_s": round(med_2784, 3),
        "chunks_per_minute_at_2.784_speech_only": round(total_chunks / (dur_2784 / 60), 1),
        "chunks_per_minute_at_3.09_speech_only": round(total_chunks / (dur_309 / 60), 1),
        "rendering_notes": [
            "Numbers are spelled exactly as the narrator says them (twenty-nine, thirty-seven, eighty-three, point four, 2024).",
            "White fill + near-black outline + soft shadow per 05 section 6.4; one line; centre 77.5-78.4% H; no box/karaoke/fades.",
            "Direct swaps only; caption present >=98% (hold previous chunk across the 0.4 s pauses, no gap); first caption <=0.10 s (frame 0-1).",
            "Last caption hold to final frame OR clear 0.30-0.45 s before end (house choice); no end card.",
            "Chunk durations are articulation estimates = tokens / wps and exclude the two 0.4 s pauses and 0.6 s tail."
        ],
        "chunks": chunks_out,
    }
    return schedule


def main():
    counts, total, runtimes, gates = check_draft(DRAFT, "PRIMARY v3 (120 tokens)")
    alt_counts, alt_total, alt_runtimes, alt_gates = check_draft(ALT_A, "ALT-A (121 tokens, 'every month')")
    # Guard-preserving floor arithmetic (no full draft; for report only)
    print("\n=== exact-fit arithmetic N/ p + 1.40 s ===")
    for n in range(118, 122):
        a = n / 2.735 + 1.4
        b = n / 2.784 + 1.4
        c = n / 3.09 + 1.4
        print(f"N={n}: 2.735 -> {a:.3f} {status(a)} | 2.784 -> {b:.3f} {status(b)} | 3.09 -> {c:.3f} {status(c)}")
    v2_120_134 = {p: round(n / p + 1.4, 3) for n, p in ((134, 2.735), (134, 2.784), (134, 3.09))}
    print("v2 134 tokens totals:", v2_120_134)

    # chunk checks
    timing = build_timing(DRAFT, counts, total)
    schedule = build_caption_schedule(DRAFT, counts)
    print("\n=== captions ===")
    print("chunks:", schedule["total_chunks"], "tokens:", schedule["total_tokens"],
          "coverage_ok:", schedule["coverage_all_words_in_order"],
          "sent_sum_ok:", schedule["per_sentence_token_sum_matches_draft"])
    print("distribution:", schedule["tokens_per_chunk_distribution"],
          "mean:", schedule["mean_tokens_per_chunk"],
          "median_dur_2.784:", schedule["median_chunk_duration_2.784_s"],
          "chunks/min @2.784:", schedule["chunks_per_minute_at_2.784_speech_only"],
          "chunks/min @3.09:", schedule["chunks_per_minute_at_3.09_speech_only"])

    (ROOT / "timing.json").write_text(json.dumps(timing, indent=2, ensure_ascii=False), encoding="utf-8")
    (ROOT / "caption-schedule.json").write_text(json.dumps(schedule, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\nwrote timing.json and caption-schedule.json")


if __name__ == "__main__":
    main()
