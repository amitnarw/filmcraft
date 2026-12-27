import json, glob, re, math
from collections import Counter
def pct(xs,q):
    xs=sorted(xs); h=(len(xs)-1)*q; lo=math.floor(h); hi=math.ceil(h); return xs[lo]+(xs[hi]-xs[lo])*(h-lo)
med=lambda xs:pct(xs,.5)
zs=[json.load(open(p,encoding='utf-8')) for p in sorted(glob.glob('data/zack/*.json'))]
z26n=[d for d in zs if d['upload_date'].startswith('2026') and d['id']!='fRB508Qj3eQ']
print("2026 narrated dur sorted:", sorted(round(d['video']['duration_s'],2) for d in z26n))
print("median dur 2026 narrated", med([d['video']['duration_s'] for d in z26n]))
# ours commas/connectives
so=json.load(open('data/ours/script_ours.json',encoding='utf-8'))
sents=so['language']['sentences']
commas=[s.count(',') for s in sents]
print("ours commas", commas, "mean", sum(commas)/20, "zero%", 100*sum(c==0 for c in commas)/20)
for name in ['and','but','so','because','which','that','while','when','until','if','then','meaning']:
    c=sum(len(re.findall(r'\b'+name+r'\b',s,re.I)) for s in sents)
    print("  ours conn",name,c, end='; ')
print()
# zack commas
zc=[]
for d in zs:
    if d['id']=='fRB508Qj3eQ': continue
    for s in d['language']['sentences']:
        zc.append(s.count(','))
print("zack raw-sentence commas mean", round(sum(zc)/len(zc),3), "zero%", round(100*sum(c==0 for c in zc)/len(zc),1), "n", len(zc), ">=2", sum(c>=2 for c in zc), "median", med(zc))

# ver low group i_me_my per 1k
oc=json.load(open('s4/openings_coded_full.json',encoding='utf-8'))
vers={}
for p in glob.glob('data/ver/*.json'):
    d=json.load(open(p,encoding='utf-8')); vers[d['id']]=d
low=[vers[x['id']] for x in oc if x['group']=='low']
w=sum(d['language']['n_words'] for d in low); c=sum(d['language']['counts'].get('i_me_my',0) for d in low)
print("ver low i_me_my per 1k", round(c/w*1000,1), "words",w)

# 02 pauses turns
import os
if os.path.exists('data/analysis/s2_pauses_turns.json'):
    pt=json.load(open('data/analysis/s2_pauses_turns.json',encoding='utf-8'))
    print("\ns2_pauses_turns keys", list(pt.keys())[:20])
    for k,v in pt.items():
        print(" ",k, str(v)[:300])
# octave check
if os.path.exists('data/analysis/s2_zack_octave_check.json'):
    oc2=json.load(open('data/analysis/s2_zack_octave_check.json',encoding='utf-8'))
    print("\noctave keys", list(oc2.keys())[:5])
    vals=list(oc2.values()) if isinstance(oc2,dict) else oc2
    if isinstance(oc2,dict) and 'clips' in oc2: vals=oc2['clips']
    print(str(oc2)[:900])
# 03 max quiet stretch / min peaks across zack
sc=json.load(open('data/analysis/s3_sheet_changes.json',encoding='utf-8'))
vid=sc.get('videos',{})
print("\ns3 videos type", type(vid), len(vid))
if isinstance(vid,dict):
    items=list(vid.items())
else:
    items=[(x.get('id'),x) for x in vid]
    print("sample", items[0])
try:
    peaks=[(i,x.get('peaks_ge_0.20_per_min')) for i,x in items if x.get('peaks_ge_0.20_per_min') is not None]
    quiet=[(i,x.get('longest_stretch_lt_0.20_s')) for i,x in items if x.get('longest_stretch_lt_0.20_s') is not None]
    print("zack min peaks", min(peaks,key=lambda t:t[1]), "max quiet", max(quiet,key=lambda t:t[1]))
except Exception as e:
    print("err",e)
# sheet by era keys
print("by_era sample 2026:", str(sc.get('by_era',{}).get('2026'))[:600])
