import json, glob, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
TOP=set("uxPdPpi5W4o 4Wrc4fHSCpw AeJ9q45PfD0 AF8d72mA41M pir_muTzYM8 094y1Z2wpJg IV3dnLzthDA GcdB5bFwio4 6akmv1bsz1M OxGsU8oIWjY ZMByI4s-D-Y qevIIQHrJZg".split())
NEW=set("JsBZOcqZerk NiCgcUTL9_Q WbM7GP7QoEM A_5xGnBny0k eyZEqSPeMwg uXuQF_PPg5U ONAuUyml0yI KfODG5REyss".split())
recs=[json.load(open(f,encoding="utf-8")) for f in glob.glob("data/ver/*.json")]
def grp(i): return "TOP" if i in TOP else ("NEW" if i in NEW else "LOW")
recs.sort(key=lambda r:(grp(r["id"]), -(r.get("view_count") or 0)))
out=[]
for r in recs:
    L=r["language"]; a=r["audio"]
    out.append(f"### [{grp(r['id'])}] {r['id']} | {r.get('view_count')} views | {r.get('upload_date')} | full {r.get('duration_full_s')}s | {r['title']}")
    out.append(f"first_sentence: {L['first_sentence']}")
    out.append(f"sentence_wc: {L['sentence_word_counts']}")
    out.append(f"counts: {json.dumps(L['counts'])}")
    out.append("TEXT: "+L["full_text"])
    out.append("")
open("s4/condensed.txt","w",encoding="utf-8").write("\n".join(out))
print(len(out), "lines", sum(len(x) for x in out), "chars")
