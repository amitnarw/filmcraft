"""S5 round-2 — structural check for the illustrative Film 003 rebuild draft (v2) in 05-synthesis-film003-rebuild-spec.md.

Read-only analysis of a DRAFT (requires claim-owner signature; not a fact source).
Tokenisation matches scripts/extract.py: tokens = re.findall(r"[A-Za-z0-9']+", text),
so hyphenated compounds count as two tokens. Contractions follow 01's published list
(i'm|i've|i'll|i'd|you're|you've|you'll|you'd|we're|we've|we'll|we'd|they're|they've|they'll|they'd|
isn't|aren't|wasn't|weren't|don't|doesn't|didn't|haven't|hasn't|hadn't|won't|wouldn't|can't|couldn't|
shouldn't|let's|that's|there's|what's|who's|here's|gonna|wanna|kinda|sorta), NOT any 's.

Run from the study root: python scripts/s5_draft_check.py
"""
import re

DRAFT = [
    ("s1", "Your power bill is rising, and AI is part of why.", "C1"),
    ("s2", "AI data centers use enormous power, paying for it.", "C2 + C3"),
    ("s3", "So why does yours go up?", "C3 -> C4 question"),
    ("s4", "Because the grid stays ready, pays power plants to sit ready and spreads costs across the grid, including your bill.", "C4"),
    ("s5", "PJM's reserve power cost twenty-nine dollars a megawatt-day for the year starting June 2024.", "C5 name + C6"),
    ("s6", "But the latest auction capped at three hundred thirty-seven dollars, eighty-three cents a megawatt-day.", "C7"),
    ("s7", "PJM's independent monitor estimates data centers added twenty-nine point four billion dollars to capacity costs.", "C8 + C5 name"),
    ("s8", "Then a law made new data centers pay for their own grid upgrades.", "C9"),
    ("s9", "Existing bill costs stay there.", "C9 existing costs"),
    ("s10", "AI isn't the only reason your bill is rising, but it's part of it now, and you're paying for it monthly.", "C10"),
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


def tokens(text):
    return TOKEN.findall(text)


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.?!])\s+", text.strip()) if s.strip()]


def main():
    all_text = " ".join(t for _, t, _ in DRAFT)
    toks = tokens(all_text)
    sents = [(sid, s) for sid, text, _ in DRAFT for s in sentences(text)]
    counts = [len(tokens(s)) for _, s in sents]
    print("DRAFT v2 (illustrative only; claim-owner signature required)")
    for sid, text, claim in DRAFT:
        print(f"{sid:>4}  {len(tokens(text)):>2}w  [{claim}]  {text}")
    print("\nTOTAL words (study tokenizer):", len(toks))
    counts_sorted = sorted(counts)
    med = counts_sorted[len(counts_sorted) // 2] if len(counts_sorted) % 2 else (counts_sorted[len(counts_sorted)//2 - 1] + counts_sorted[len(counts_sorted)//2]) / 2
    print("Sentences:", len(sents), "| mean:", round(sum(counts) / len(counts), 2),
          "| median:", med, "| min/max:", min(counts), max(counts))
    print("Sentence lengths:", counts)

    turns = []
    for sid, s in sents:
        first = tokens(s)[0].lower()
        if first in TURNS:
            turns.append((sid, first, s))
    print("\nSentence-initial core turns:", len(turns), f"({len(turns)}/{len(sents)} = {round(100*len(turns)/len(sents),1)}% of sentences)")
    for t in turns:
        print("  ", t[0], t[1], "|", t[2])

    run = best = 0
    for _, s in sents:
        if tokens(s)[0].lower() in TURNS:
            run = 0
        else:
            run += 1
            best = max(best, run)
    print("Longest turn-free sentence run:", best)

    low = all_text.lower()
    print("Question marks:", all_text.count("?"))
    contractions = CONTRACTION.findall(all_text)
    print("Contractions (01 published list; possessives excluded):", len(contractions), contractions,
          f"| {100*len(contractions)/len(toks):.2f} per 100 words")
    print("you/your/yours/you're tokens:", len(re.findall(r"\byou\b|\byour\b|\byours\b|\byou're\b", low)))
    print("i/me/my tokens:", len(re.findall(r"\bi\b|\bme\b|\bmy\b", low)))
    print("Colons / semicolons / em dashes:", all_text.count(":"), all_text.count(";"), all_text.count("\u2014"))

    # coarse numeric-sentence check (sentences with a number word or year)
    num_pat = re.compile(r"\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|"
                         r"twenty-nine|thirty-seven|eighty-three|point|billion|million|2024|2026)\b", re.I)
    num_sents = [(sid, s) for sid, s in sents if num_pat.search(s)]
    print("\nNumeric sentences (coarse regex):", len(num_sents))
    for sid, s in num_sents:
        print("  ", sid, "|", s)

    print("\nTiming model (134 tokens, two 0.4 s pauses, 0.6 s tail):")
    for art_wps in (3.10, 3.08, 3.05, 3.00):
        art = len(toks) / art_wps
        speech_span = art + 0.8
        total = speech_span + 0.6
        delivered_wps = len(toks) / speech_span
        print(f"  articulation {art_wps:.2f} wps -> {art:.2f} s; speech span {speech_span:.2f} s; "
              f"total {total:.2f} s; delivered wps {delivered_wps:.2f}")


if __name__ == "__main__":
    main()
