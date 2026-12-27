import json, glob, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
recs=[json.load(open(f,encoding="utf-8")) for f in glob.glob("data/ver/*.json")]
pats = [
 ("contrary", r"contrary to"),
 ("may_have_heard", r"you may have heard"),
 ("you_might_think", r"you (?:might|may) think"),
 ("youd_expect", r"you'd expect"),
 ("but_not_what", r"but that is not what|but that's not actually|but that is not"),
 ("heres", r"here's|here is"),
 ("turns_out", r"turns out"),
 ("truth_is", r"truth is"),
 ("imagine", r"\bimagine\b"),
 ("if_only", r"if only"),
 ("almost_impossible", r"almost impossible"),
 ("billions", r"billions"),
 ("not_only_that", r"not only that"),
 ("including_himself", r"including himself"),
 ("comparison", r"as tall as|about the same|as hot as|the size of|same impact"),
 ("chances", r"chances that|what could we do"),
 ("what_do_you_do", r"what (?:should|can|do) you do"),
 ("how_can", r"how can |how is it that|how could "),
 ("why_do", r"\bwhy do\b|\bwhy would\b|\bwhy is\b"),
 ("lets_say", r"let's say|pick a number|lets say"),
 ("that_is_shocking", r"that is shocking|shocking"),
 ("no_answer", r"don't have an answer|we don't have|unanswered"),
 ("probably_maybe", r"\b(?:probably|maybe)\b"),
 ("kind_of", r"kind of|sort of"),
 ("i_mean", r"\bi mean\b"),
 ("actually", r"\bactually\b"),
 ("but_here", r"but here"),
 ("sponsor", r"sponsor|morning brew|kiwico|more about them at the end"),
]
for label,p in pats:
    hits=[]
    for r in recs:
        for s in r["audio"]["segments"]:
            if re.search(p, s["text"], re.I):
                hits.append((r["id"], round(s["start"],2), round(s["end"],2), s["text"].strip()))
    print(f"\n## {label} ({len(hits)} segment hits, {len(set(h[0] for h in hits))} videos)")
    for h in hits[:14]:
        print(f"  {h[0]} {h[1]:>6}-{h[2]:<6} | {h[3][:170]}")
