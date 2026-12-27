import json, glob, re, math, statistics as st
from collections import Counter

def pct(xs,q):
    xs=sorted(xs)
    if not xs: return None
    if len(xs)==1: return xs[0]
    h=(len(xs)-1)*q; lo=math.floor(h); hi=math.ceil(h)
    return xs[lo]+(xs[hi]-xs[lo])*(h-lo)
med=lambda xs: pct(xs,.5)
def wc(s): return len(re.findall(r"[A-Za-z0-9']+", s))
def sw(s): return re.findall(r"[A-Za-z0-9']+", s)

# ---------- 1. sentence timings from word timings, independent of sentence arrays ----------
print("=== 1. TIMING (own word-level re-split) ===")
for p in sorted(glob.glob('data/zack/*.json')):
    pass

# use stored sentence arrays + word timings aligned on word counts to get first/last word starts
def align(d):
    L=d['language']; wt=d['audio']['word_timings']
    sents=L['sentences']; counts=L.get('sentence_word_counts',[])
    if len(counts)!=len(sents):
        # derive
        counts=[wc(s) for s in sents]
    idx=0; out=[]
    for s,c in zip(sents,counts):
        got=0; start=None; end=None
        while idx<len(wt) and got<c:
            t=sw(wt[idx]['word'])
            if wt[idx]['word'].strip():
                got+=max(1,len(t))
            if start is None: start=wt[idx]['start']
            end=wt[idx]['end']; idx+=1
        out.append(dict(text=s,start=start,end=end,wc=wc(s)))
    return out

recs=[json.load(open(p,encoding='utf-8')) for p in sorted(glob.glob('data/zack/*.json'))]
for d in recs: d['_s']=align(d)

# sentence-1 end times using raw sentence arrays (indices), like doc claims
S='fRB508Qj3eQ'
narr=[d for d in recs if d['id']!=S]
s1e=[d['_s'][0]['end'] for d in narr]
s1p=[d['_s'][0]['end']/d['video']['duration_s']*100 for d in narr]
print("s1 raw-align median/p10/p90 s", round(med(s1e),2), round(pct(s1e,.1),2), round(pct(s1e,.9),2), "pct", round(med(s1p),2), round(pct(s1p,.1),2), round(pct(s1p,.9),2))
print(" sorted s1 %% around median:", [round(x,1) for x in sorted(s1p)][24:31])
# check KpB (collapsed) effect
sub=[(d) for d in narr if d['id']!='KpB_yOJcsmg']
e2=[d['_s'][0]['end'] for d in sub]
print(" excl KpB median", round(med(e2),2), "pct", round(med([d['_s'][0]['end']/d['video']['duration_s']*100 for d in sub]),2))
# final sentence start (first word start of last sentence) using raw align
fs=[]; fp=[]; tail=[]; tail_audio=[]
for d in narr:
    s=d['_s'][-1]
    fs.append(s['start']); fp.append(s['start']/d['video']['duration_s']*100)
    tail.append(d['video']['duration_s']-s['end'])
    tail_audio.append(d['audio']['duration_s']-s['end'])
print("final start med s", round(med(fs),2), "pct med/p10/p90", round(med(fp),1), round(pct(fp,.1),1), round(pct(fp,.9),1))
print("tail(video) med/p10/p90/max", round(med(tail),2), round(pct(tail,.1),2), round(pct(tail,.9),2), round(max(tail),2))
print("tail(audio) med/p10/p90/max", round(med(tail_audio),2), round(pct(tail_audio,.1),2), round(pct(tail_audio,.9),2), round(max(tail_audio),2))

# ---------- 2. turns video-level & marker counts using raw sentence arrays ----------
print("\n=== 2. TURNS (raw sentences, sentence-initial) ===")
CORE={"but","so","then","now","well","because"}
def core_marker(ws):
    if not ws: return None
    if ws[0].lower() in CORE: return ws[0].lower()
    if len(ws)>=2 and ws[0].lower()=="you" and ws[1].lower()=="see": return "you see"
    return None
mv=Counter(); mo=Counter(); mfirst={}
core_vids=0; core_occ=0; first_s=[]; first_p=[]; perclip=[]
allpos=[]
for d in narr:
    vids=set(); cnt=0; first=None
    sents=d['_s']
    for i,s in enumerate(sents):
        if i==0: continue
        ws=sw(s['text'])
        m=core_marker(ws)
        if m:
            cnt+=1; vids.add(m); mo[m]+=1
            start=s['start']; p=start/d['video']['duration_s']*100
            mfirst.setdefault(m,[]).append((start,p))
            allpos.append(p)
            if first is None: first=(m,start,p,i+1)
    for v in vids: mv[v]+=1
    perclip.append(cnt)
    if cnt: core_vids+=1
    if first: first_s.append(first[1]); first_p.append(first[2])
print("core videos", core_vids, "occ", core_occ, sum(perclip))
print("video counts", dict(mv), "occ", dict(mo))
for k,v in mfirst.items():
    print("  first",k,"n",len(v),"med s",round(med([a for a,b in v]),2),"med%",round(med([b for a,b in v]),1),"p10/p90 s",round(pct([a for a,b in v],.1),2),round(pct([a for a,b in v],.9),2))
print("first core median s/pct", round(med(first_s),2), round(med(first_p),1), "p10/p90 s", round(pct(first_s,.1),2), round(pct(first_s,.9),2))
print("all core positions p10/med/p90", round(pct(allpos,.1),1), round(med(allpos),1), round(pct(allpos,.9),1))
# any but
for word in ["but","so","then","now","because","well"]:
    c=sum(1 for d in narr if word in [w.lower() for w in sw(d['language']['full_text'])])
    print(" any",word,"videos",c)
# you see comma form / all
ys=[d['id'] for d in narr if re.search(r"\byou see\b", d['language']['full_text'], re.I)]
print("you see anywhere:", len(ys), ys)

# longest turn-free run
runs=[]
for d in narr:
    cur=0; best=0
    for i,s in enumerate(d['_s']):
        if i>0 and core_marker(sw(s['text'])):
            cur=0
        else:
            cur+=1; best=max(best,cur)
    runs.append(best)
print("longest turn-free run median", med(runs), "p90", pct(runs,.9), "max", max(runs))
for era,lo,hi in [("2022",2022,2022),("2023-25",2023,2025),("2026",2026,2026)]:
    sub=[d for d,r in zip(narr,runs) if lo<=int(d['upload_date'][:4])<=hi]
    print(" ",era,"runs median",med([runs[i] for i,d in enumerate(narr) if d in sub]),"p90",pct([runs[i] for i,d in enumerate(narr) if d in sub],.9))

# ---------- 3. doc 02 checks: audio values 2026 ----------
print("\n=== 3. DOC 02 / 03 audio-video checks ===")
z26=[d for d in recs if d['upload_date'].startswith('2026')]
z26n=[d for d in z26 if d['id']!=S]
print("n 2026", len(z26), "narr", len(z26n))
for label,sub in [("2026",z26n),("all narrated",narr),("all56",recs)]:
    f0=[d['audio']['f0_median_hz'] for d in sub]
    print(label,"f0 med/p10/p90",round(med(f0),1),round(pct(f0,.1),1),round(pct(f0,.9),1))
# era f0 medians incl exclusions per doc 02
for yr in [2022,2023,2024,2025,2026]:
    sub=[d for d in recs if d['upload_date'].startswith(str(yr)) and d['id'] not in (S,'u0SlTUkF8bs')]
    print(yr,len(sub),"f0med",round(med([d['audio']['f0_median_hz'] for d in sub]),1),
          "range",round(med([d['audio']['f0_range_p10_p90_st'] for d in sub]),1),
          "wps",round(med([d['audio']['words_per_s'] for d in sub]),2),
          "rms",round(med([d['audio']['rms_dynamic_db'] for d in sub]),1),
          "pause>=.25/s",round(med([d['audio']['pauses']['count_ge_0.25']/d['audio']['speech_span_s'] for d in sub]),3),
          "maxpause",round(med([d['audio']['pauses']['max_s'] for d in sub]),2))
# 2026 f0 IQR / full range in st
f0=[d['audio']['f0_median_hz'] for d in z26n]
stv=[12*math.log2(x/med(f0)) for x in f0]
print("2026 f0 full st", round(max(stv)-min(stv),2), "IQR st", round(pct(stv,.75)-pct(stv,.25),2), "min/max", min(f0), max(f0))
# cuts/motion 2026 and old film
for d in recs:
    d['_lay']=d
z26all=[d for d in recs if d['upload_date'].startswith('2026')]
for name,f in [("motion_mean_px",lambda d:d['video']['motion_mean_px']),("motion_frac_strong",lambda d:d['video']['motion_frac_strong']),("cuts_per_min",lambda d:d['video']['cuts_per_min']),("median_shot_s",lambda d:d['video']['median_shot_s']),("brightness_mean",lambda d:d['video']['brightness_mean']),("saturation_mean",lambda d:d['video']['saturation_mean']),("edge_density_mean",lambda d:d['video']['edge_density_mean']),("contrast_mean",lambda d:d['video']['contrast_mean']),("colorfulness_mean",lambda d:d['video']['colorfulness_mean'])]:
    vs=[f(d) for d in z26all]; va=[f(d) for d in recs]
    print(name,"2026 med",round(med(vs),3),"p10/p90",round(pct(vs,.1),3),round(pct(vs,.9),3),"| all56 med",round(med(va),3),"p10/p90",round(pct(va,.1),3),round(pct(va,.9),3))
ours=json.load(open('data/ours/film003_video.json',encoding='utf-8'))
print("ours keys", list(ours.keys()))
v=ours.get('video',ours)
for k in ['duration_s','motion_mean_px','motion_p90_px','motion_frac_strong','cuts_per_min','median_shot_s','brightness_mean','contrast_mean','saturation_mean','colorfulness_mean','edge_density_mean']:
    print(" ours",k, v.get(k))
if 'motion_series' in v:
    ms=v['motion_series']; print(" ours motion series n",len(ms),"median",med(ms),"<0.5",round(100*sum(x<0.5 for x in ms)/len(ms),1),"<1",round(100*sum(x<1 for x in ms)/len(ms),1))
    print(" ours shots", v.get('shot_lengths_s'))
# pooled 2026 motion <1px
for label,sub in [("2026",z26all),("all",recs)]:
    tot=0; lo=0
    for d in sub:
        ms=d['video'].get('motion_series',[])
        tot+=len(ms); lo+=sum(x<1 for x in ms)
    print(label,"pooled motion<1 share",round(100*lo/tot,1),"n",tot)

# s3 / s4 / s2 json key checks
import os
for fn in ['data/analysis/s3_picture_stats.json','data/analysis/s3_sheet_changes.json','s4/s4_stats.json','data/analysis/s2_verify_summary.json']:
    if os.path.exists(fn):
        j=json.load(open(fn,encoding='utf-8'))
        print("\n",fn,"keys:",list(j.keys())[:25] if isinstance(j,dict) else type(j))
