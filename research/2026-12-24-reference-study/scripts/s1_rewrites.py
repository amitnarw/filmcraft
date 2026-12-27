#!/usr/bin/env python3
"""Word counts for the illustrative rewrites in 01 §7.2 (round-2, claim-ledger compliant)."""
import re
def wc(s): return [len(re.findall(r"[A-Za-z0-9']+", x)) for x in re.split(r"(?<=[.!?])\s+", s.strip())]
items = {
 "L7 orig": "In PJM, reserve power cost twenty-nine dollars a megawatt-day for the year starting June twenty twenty-four.",
 "L7 rewrite (C6: for the year starting June 2024)": "PJM pays power plants just to sit ready. For the year starting June 2024, that price was twenty-nine dollars a megawatt-day.",
 "L8 orig": "This week, the latest auction cleared at the cap: three hundred and thirty-seven dollars, eighty-three cents.",
 "L8 rewrite": "On Tuesday, the auction that sets this price hit its cap. It stopped at three hundred and thirty-seven dollars and eighty-three cents. That's the most the rules allow.",
 "L9 orig": "PJM's independent monitor estimates data centers added twenty-nine billion dollars to capacity costs across four earlier auctions.",
 "L9 rewrite (C8: PJM's ... estimates ... twenty-nine point four billion)": "PJM's independent monitor estimates data centers added twenty-nine point four billion dollars to capacity costs. That's across four earlier auctions.",
 "L10 orig": "This month, a new law says new data centers must pay for their own grid upgrades.",
 "L10 rewrite (C9: a new law says ... must pay)": "This month, a new law says new data centers must pay for their own grid upgrades. That means new wires and substations are on them now, not on you.",
}
for k, v in items.items():
    print(f"{k}: {wc(v)} total {sum(wc(v))}")
