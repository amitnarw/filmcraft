# Claim ledger — Film 001 (verified 2026-12-30)

Sources per claim (≥2). Safe narration wording is what Script v2 uses.

| # | Claim | Verdict | Sources |
|---|---|---|---|
| 1 | Heavy wet item clumps/plasters unevenly to one side of drum as spin builds (after ~80 rpm clothes stick to drum wall) | Supported; avoid “balls up” | Samsung UK support (single heavy item causes noise/vibration): https://www.samsung.com/uk/support/home-appliances/my-washing-machine-is-noisy-vibrating-how-can-i-make-it-quieter · LG UE error (laundry piled on one side): https://www.lg.com/us/support/help-library/lg-front-load-washer-how-to-resolve-a-ue-error--20154453962404 · IEEE 5230027 |
| 2 | Rotating off-centre weight tugs drum + suspended tub off-centre once per revolution; force grows with speed² | Supported; peak displacement is at resonance crossing, not top speed | HSM University APP-220 lesson 3 (tub swings in circle at drum speed): https://hsmuniversity.org/us/course/app-220-laundry-appliances-washers-and-dryers/lesson-3-front-load-washers-bearings-and-suspensions · MDPI Sensors 2009: https://www.mdpi.com/1424-8220/9/12/9559 |
| 3 | Resonance when tug frequency matches tub suspension natural frequency; peak shake during ramp-up through the band | Supported; band is machine-specific ~100–250 rpm (MDPI test machine ~250; IEEE 180; Applied Sciences 2020 / Springer 2014 ~100–200) | MDPI Sensors 2009 · MDPI Applied Sciences 2020: https://www.mdpi.com/2076-3417/10/12/4099 · Springer 2014: https://link.springer.com/article/10.1186/2196-1166-1-3 |
| 4 | Cabinet rocks, unloads feet in turn; horizontal force overcoming foot friction creeps the machine (“walking”) | Supported as rocking+friction-slip simplification (not literal hopping) | GE Appliances front-load walking/vibrating support: https://products.geappliances.com/appliance/gea-support-search-content?contentId=17446 · Whirlpool front-load walking support: https://producthelp.whirlpool.com/Laundry/Washers/Front_Load_Washers/Noise_and_Vibration/Vibration/Vibration%2C_Walking_or_Off_Balance_-_Front_Load_Washer · Consumer Reports stress-test notes |
| 5 | Pause/open/redistribute load is the maker-prescribed fix; empty-spin-quiet test isolates load vs machine fault | Supported conditionally — unlevel feet/shipping bolts/worn dampers also cause vibration, so script says “culprit was the load” only with the empty-quiet condition | GE (redistribute + empty spin test) · Samsung US shaking support: https://www.samsung.com/us/support/troubleshoot/TSG10007111 · LG vibration troubleshooting |

## Cutaway anatomy (draw accurately)

- Perforated stainless drum with 3 lifters, inside a sealed **plastic** outer tub (not steel).
- Concrete (or cast-iron) counterweight bolted to tub front/top, moves with tub.
- Front-loader suspension: **2 top coil springs + 2 lower friction dampers** (counts vary) — NOT 4 hanging rods (that is top-loader HE design; do not draw).
- Rear 3-arm spider + shaft through 2 bearings/seal in rear tub hub (cutaway behind drum).
- Rubber door bellows folds seal tub front to cabinet while letting tub move independently of cabinet.
