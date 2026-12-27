#!/usr/bin/env python3
import json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
Z = {json.load(open(p, encoding="utf-8"))["id"]: json.load(open(p, encoding="utf-8")) for p in (ROOT / "data" / "zack").glob("*.json")}
QUOTES = [
    ("28tsWUtJP7U", "I kid you not."),
    ("hBiMvvdaE8I", "An 800-pound boulder fell on a man's forearm while exploring a canyon in Utah."),
    ("KloG4RLSVkY", "An arrow lodged six inches into the boy's cheek."),
    ("ltCg_3LlvkU", "He cut open a giant tank, dumped her body inside, and welded it shut."),
    ("nPMfBDL6FN8", "The cheetah moved toward a baby antelope, but then a lioness stepped between them and chased the predator away."),
    ("aMG9oMNiRXg", "But the swordfish had died, so the crew ate it for dinner."),
    ("2n5x7gSqNYE", "even when it doesn't make any sense."),
    ("2n5x7gSqNYE", "simply giving a reason can make the request feel justified"),
    ("5Ep5tfzJpIg", "Imagine you had a hundred germs on your hand."),
    ("a7_aQ8KqbVQ", "You see, these punctures are called bleed holes."),
    ("5jx8XwEGAGU", "You see, our brains produce a neurotransmitter called adenosine that signals fatigue."),
    ("DCfIq_FtpbE", "which is enough energy to cook a full batch of pizza rolls in an air fryer."),
    ("ku7gilLtrM8", "But multiply that by all the houses he visits, and that's 280 billion calories."),
    ("ku7gilLtrM8", "Enough to gain 80 million pounds of fat."),
    ("l6wc3_g3phc", "But don't light one up, unless you've got thousands of dollars to burn."),
    ("GwgYkoaKcGI", "So if you catch this ball during a game, they probably aren't gonna let you keep it."),
    ("GwgYkoaKcGI", "You see, the leather is stiff in a brand new NBA ball."),
    ("bxVmMexAjII", "And the strangest part was, they had been living only a few streets apart."),
    ("8H_kI3jisUc", "So anyone who got an A had cheated, which meant she was the only one who truly passed."),
    ("aqI-PuWGJi0", "But when they actually tried this, strong winds made it too unruly."),
    ("mCQOfy300tw", "meaning the tip wouldn't move until nearly a year later."),
    ("5hmhXdPHfW8", "So he put $25 on Christmas Day and the horse won, meaning a 60-year-old note had just made him over $200."),
    ("zHEC3ojOCA0", "If people already thought his characters were scary, why not make them terrifying on purpose?"),
    ("Wan3zZ2efH0", "You charge, tackle him, take the knife from his coat, and stab him."),
    ("IqXzCiuX2ck", "Then he let himself into the house, stole the man's ID, and moved in."),
    ("ExVUZoMcpqM", "Instead, you should look for a maintenance alcove, a cutout in the tunnel walls."),
    ("U1v32XT2zWg", "which is enough to fill the Statue of Liberty ten times."),
    ("U1v32XT2zWg", "Your heart generates enough force to squirt blood 30 feet across a room."),
    ("EKbsfF8uo54", "When the ship was finally salvaged months later, the remains of the men were found with a calendar that had 16 days marked off."),
    ("ubVMxzXaCcY", "meaning Everest was never shortened"),
    ("ubVMxzXaCcY", "And the whole thing was a test to see what people would believe."),
    ("IqXzCiuX2ck", "but since he'd already died, the cop got an idea."),
    ("28tsWUtJP7U", "This is Bucky's, it's the largest gas station in the world."),
    ("hBiMvvdaE8I", "He was pinned against the rock wall, unable to move."),
    ("CHhpBoFGRx4", "When you lose a tooth, tiny buds grow into your permanent adult teeth."),
    ("tZMSO9Im3f0", "But have you ever wondered what a brain freeze actually is?"),
    ("l5sMyR89wBE", "Hours later, police dragged his body from the river and found the tooth plate lodged deep in his throat."),
    ("a7_aQ8KqbVQ", "And without these tiny holes, well, let's just say you really don't want a window to break."),
    ("5Ep5tfzJpIg", "Do hand sanitizers really kill 99.9% of germs?"),
    ("GNCFMontiCA", "There is a secret about Disneyland the company doesn't want you to know."),
    ("qKP5dQVvCfA", "Let's pretend this equals Jeff Bezos' net worth of $186 billion."),
]
ok = 0
for vid, q in QUOTES:
    txt = Z[vid]["language"]["full_text"]
    found = q in txt
    ok += found
    if not found:
        print("MISSING", vid, repr(q))
        for s in Z[vid]["language"]["sentences"]:
            if any(w.lower() in s.lower() for w in q.split()[:3]):
                print("   near:", repr(s))
print(f"{ok}/{len(QUOTES)} quotes verified as exact substrings")
