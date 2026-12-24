# 01 - Claim ledger: five-second rule

*Every film line maps to a claim. Facts checked 24 Dec 2026.*

| # | Claim in the film | Evidence | Source | Status / wording guard |
|---|---|---|---|---|
| C1 | People commonly pick up dropped food and eat it after counting a few seconds. | "Widely accepted notion"; the rule is common enough that Rutgers, NYT, Smithsonian and Consumer Reports all covered its debunking. | Rutgers release (8 Sep 2016); NYT (19 Sep 2016); Smithsonian (13 Sep 2016); Consumer Reports (17 May 2023) | Common practice, not a measured prevalence claim. Script says "your toast slips..." not "everyone does it". |
| C2 | Bacteria can transfer from floor to food in under one second. | 128 surface-food-time combinations, 2,560 data points; "some transfer takes place 'instantaneously', at times of <1 s, disproving the five-second rule." | Miranda & Schaffner, *Appl Environ Microbiol* 82(18), Sep 2016. doi:10.1128/AEM.01838-16 | Verified. Film line: "bacteria climb aboard in under a second". |
| C3 | Longer floor contact means more bacteria. | "Longer contact times increase cross-contamination"; contact time effects found, but other factors equal or greater. | Miranda & Schaffner 2016; Dawson et al. 2007 (*J Appl Microbiol* 102:945-953): >99% of cells transferred from tile to bologna after 5 s | Verified with nuance: time is not the only variable. Film does not deny time matters, only that 5 s is safe. |
| C4 | Wet food picks up far more bacteria than dry candy. | Watermelon had the most contamination; gummy candy the least. Moisture drives transfer: "Bacteria don't have legs, they move with the moisture." | Rutgers release 2016; Miranda & Schaffner 2016; Live Science 2016 | Verified. Script line: "wet food, like watermelon, picks up far more than dry candy". |
| C5 | Carpet transfers less than steel or tile. | Tile and stainless steel showed highest transfer rates; carpet lowest (with caveats: food/surface dependent). | Miranda & Schaffner 2016; Smithsonian 2016; Live Science 2016 | Verified. Script says "carpet hands over less than steel or tile". Do not say carpet is safe. |
| C6 | The "five-second rule" is not a real safety timer. | Study concludes the rule is a "significant oversimplification"; some contamination happens at <1 s regardless of the count. | Miranda & Schaffner 2016; Consumer Reports 2023 | Verified. Script: "the five-second rule was never a timer." |
| C7 | Risk of illness is conditional, not automatic. | Inoculum, organism, food moisture, surface topology and contact time all shape risk. The study used *Enterobacter aerogenes*, a harmless *Salmonella* surrogate. | Miranda & Schaffner 2016; Consumer Reports 2023; Science Friday 2018 | Do not claim eating dropped food always makes you sick. Not stated in the film; keep in publish notes/description. |

## Study design notes (for accuracy if asked)

- Rutgers 2016: four surfaces (stainless steel, ceramic tile, wood, carpet), four foods (watermelon, bread, bread with butter, gummy candy), contact times <1 s, 5 s, 30 s, 300 s; 20 replicates per condition. Dropped from 12.5 cm onto surfaces inoculated with dried *E. aerogenes* B199A.
- Dawson et al. 2007 tested *Salmonella Typhimurium* on tile, wood and carpet with bologna; carpet transfer was very low (<0.5%) versus wood/tile (5-68%) after 5 s.
- Limitations: lab conditions do not equal every kitchen; bacterial load on a typical home floor varies; the surrogate is not a pathogen. The false part in the film is the guaranteed 5-second safety window, not the existence of any risk.

## Line-to-claim map (script.json)

| Line | Text | Backs claim |
|---|---|---|
| L1 | Your toast slips off the plate, and your hand is already moving. | setup / C1 |
| L2 | And one, two, your fingers close around it before three, and you take a bite. | setup / C1 |
| L3 | But the floor had already made its move. | turn to C2 |
| L4 | The moment bread touches tile, moisture bridges the gap, and bacteria climb aboard in under a second. | C2, C3, C4 mechanism |
| L5 | And wet food, like watermelon, picks up far more than dry candy. | C4 |
| L6 | Yet carpet hands over less than steel or tile. | C5 |
| L7 | But the five-second rule was never a timer. | C6 |
| L8 | The bacteria don't count. | C2, C6 punchline |
