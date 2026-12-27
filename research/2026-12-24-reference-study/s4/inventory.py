import json, glob, os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
rows=[]
for f in glob.glob("data/ver/*.json"):
    r=json.load(open(f,encoding="utf-8"))
    a=r["audio"]; v=r["video"]; L=r["language"]
    rows.append(dict(id=r["id"], title=r["title"], views=r.get("view_count"), up=str(r.get("upload_date")), full=r.get("duration_full_s"),
        words=L["n_words"], wps=a["words_per_s"], f0=a["f0_median_hz"], frange=a["f0_range_p10_p90_st"], fstd=a["f0_std_st"],
        rms=a["rms_dynamic_db"], ncuts=v["n_cuts"], medshot=v["median_shot_s"], motion=v["motion_mean_px"], grade=L["flesch_kincaid_grade"],
        first=L["first_sentence"], counts=L["counts"], span=a["speech_span_s"], cpm=v["cuts_per_min"]))
rows.sort(key=lambda x: -(x["views"] or 0))
for i,r in enumerate(rows,1):
    print(f"{i:2d} {r['id']:12s} {str(r['views']):>10s} {r['up'][:8]} full={r['full']:>5} {r['title'][:60]}")
