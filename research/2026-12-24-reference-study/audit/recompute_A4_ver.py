import json, glob, re, math
from collections import Counter, defaultdict
def pct(xs,q):
    xs=sorted(xs)
    if not xs: return None
    if len(xs)==1: return xs[0]
    h=(len(xs)-1)*q; lo=math.floor(h); hi=math.ceil(h)
    return xs[lo]+(xs[hi]-xs[lo])*(h-lo)
med=lambda xs:pct(xs,.5)
def sw(s): return re.findall(r"[A-Za-z0-9']+", s)

vers=[json.load(open(p,encoding='utf-8')) for p in sorted(glob.glob('data/ver/*.json'))]
zacks=[json.load(open(p,encoding='utf-8')) for p in sorted(glob.glob('data/zack/*.json'))]
print("n ver",len(vers))
# batches/strata
ids={}
for b in sorted(glob.glob('data/batches/ver-*.txt')):
    name=b.split('ver-')[1].split('.')[0]
    for line in open(b,encoding='utf-8'):
        t=line.strip().split()[0] if line.strip() else ''
        if t and not t.startswith('#'): ids[t]=name
print("batch counts",Counter(ids.values()))
# read group names from s4_stats
s4=json.load(open('s4/s4_stats.json',encoding='utf-8'))
vb=s4['ver_by_group']
print("ver_by_group keys", list(vb.keys()))
for k,v in vb.items():
    if isinstance(v,dict):
        print(" ",k, {kk:v[kk] for kk in list(v)[:8] if not isinstance(v[kk],dict)})
# map batch names to groups
for name in sorted(set(ids.values())):
    sub=[d for d in vers if ids.get(d['id'])==name]
    print(name,len(sub), [d['id'] for d in sub][:3])
# build group mapping from s4 keys if possible: look at openings_coded_full
oc=json.load(open('s4/openings_coded_full.json',encoding='utf-8'))
print("openings_coded_full type", type(oc), (list(oc.keys())[:5] if isinstance(oc,dict) else len(oc)))
sample = oc[0] if isinstance(oc,list) else list(oc.values())[0]
print("sample entry keys", list(sample.keys()) if isinstance(sample,dict) else sample)

# words totals
print("ver words sum", sum(d['language']['n_words'] for d in vers), "zack words sum", sum(d['language']['n_words'] for d in zacks))
# strata from s4 group by batch: let's infer top=12, new=8, low=10 using batch sizes
group={}
for b in sorted(glob.glob('data/batches/ver-*.txt')):
    lines=[l.strip().split()[0] for l in open(b,encoding='utf-8') if l.strip() and not l.strip().startswith('#')]
    group[b.split('ver-')[1].split('.')[0]]=lines
for k,v in group.items(): print("batch",k,len(v),v[:2])
# use s4 stats per-group word totals to identify mapping
print("delivery computed_extras keys:", list(s4['delivery'].get('computed_extras',{}).keys())[:20])

# question marks in word_timings
def qmarks(read):
    out=[]
    for d in vers:
        wts=d['audio'].get('word_timings',[])
        qs=[w for w in wts if '?' in w['word']]
        out.append((d['id'],qs))
    return out
qms=qmarks(vers)
print("\nVer ? tokens total", sum(len(q) for _,q in qms), "clips with any", sum(1 for _,q in qms if q))
for T in [15,30,60,90,150]:
    c=sum(1 for _,q in qms if any(x['start']<T for x in q))
    print(f" any ? before {T}s: {c}/30")
firstq=[]
for d, (vid,q) in zip(vers,qms):
    if q:
        firstq.append(q[0]['start'])
print("n with any ?", len(firstq), "first ? median", round(med(firstq),1), "p10", round(pct(firstq,.1),1), "p90", round(pct(firstq,.9),1))
# first sentence qmark
print("first_sentence ends ?:", sum(1 for d in vers if d['language'].get('first_sentence','').strip().endswith('?')))
# onset times: first word start
onsets=[]
for d in vers:
    wt=d['audio'].get('word_timings',[])
    onsets.append(wt[0]['start'] if wt else None)
print("onsets n", sum(x is not None for x in onsets), "<=0.5", sum(1 for x in onsets if x is not None and x<=0.5), "<=1.7", sum(1 for x in onsets if x is not None and x<=1.7), ">=2", sum(1 for x in onsets if x is not None and x>=2), ">=3", sum(1 for x in onsets if x is not None and x>=3))
print("onset >1.7:", [(d['id'],round(x,2)) for d,x in zip(vers,onsets) if x is not None and x>1.7])
# first words
print("first_sentence first word This/These:", sum(1 for d in vers if d['language'].get('first_sentence','').strip().split()[0].lower() in ('this','these') if d['language'].get('first_sentence')))
print("starts This is/These are:", sum(1 for d in vers if re.match(r'^(this is|these are)\b', d['language'].get('first_sentence','').strip(), re.I)))
for d in vers:
    fs=d['language'].get('first_sentence','')
    if not fs: print("no first_sentence:", d['id'])

# token rates from language.counts
def pooled(ds, field):
    num=sum(d['language']['counts'].get(field,0) for d in ds)
    den=sum(d['language']['n_words'] for d in ds)
    return num, den, round(num/den*1000,1)
for f in ['you_your','i_me_my','we_our','they_their','but','so','now','if','when','question_marks','numbers_digits','negation','here_is','imagine','called_known_as' ,'but_any','and']:
    if any(f in d['language']['counts'] for d in vers):
        print(f, "ver all", pooled(vers,f), "zack all", pooled(zacks,f))
print("counts keys sample", list(vers[0]['language']['counts'].keys()))

# sentence stats: Ver all, ver modern (top+new?), zack
# figure modern from s4_stats opening or ver_by_group keys
print("\ns4 ver_by_group keys:", list(vb.keys()))
for k in vb:
    if isinstance(vb[k],dict) and 'n' in vb[k]: print("  ",k, "n", vb[k]['n'])
# sentence word counts
allcounts=[d['language'].get('sentence_word_counts') or [len(sw(s)) for s in d['language']['sentences']] for d in vers]
flat=[x for c in allcounts for x in c]
print("ver all sentences n", len(flat), "p10/p50/p90/p99", pct(flat,.1), med(flat), pct(flat,.9), pct(flat,.99), "mean", round(sum(flat)/len(flat),2))
zc=[d['language'].get('sentence_word_counts') or [len(sw(s)) for s in d['language']['sentences']] for d in zacks]
zflat=[x for c in zc for x in c]
print("zack all sentences n", len(zflat), "p10/p50/p90/p99", pct(zflat,.1), med(zflat), pct(zflat,.9), pct(zflat,.99), "mean", round(sum(zflat)/len(zflat),2))
# per clip share <=8 and >=25 for zack & ver
for name,recs,counts in [("zack",zacks,zc),("ver",vers,allcounts)]:
    sh8=[100*sum(x<=8 for x in c)/len(c) for c in counts if c]
    sh25=[100*sum(x>=25 for x in c)/len(c) for c in counts if c]
    print(name, "per-clip median <=8%", round(med(sh8),1), "p10/p90", round(pct(sh8,.1),1), round(pct(sh8,.9),1), ">=25% med", round(med(sh25),1), "p10/p90", round(pct(sh25,.1),1), round(pct(sh25,.9),1))
# pause rates >=0.25, >=0.5, >=0.8 per speech span
for name,recs in [("ver",vers),("zack",zacks)]:
    for thr in ['count_ge_0.25','count_ge_0.50','count_ge_0.80']:
        vs=[d['audio']['pauses'].get(thr,0)/d['audio']['speech_span_s'] for d in recs]
        print(name, thr, "p10/med/p90", round(pct(vs,.1),3), round(med(vs),3), round(pct(vs,.9),3))
    mp=[d['audio']['pauses']['max_s'] for d in recs]
    print(name,"maxpause p10/med/p90", round(pct(mp,.1),2), round(med(mp),2), round(pct(mp,.9),2))
# strong motion share
for name,recs in [("ver",vers),("zack",zacks)]:
    vs=[d['video'].get('motion_frac_strong') for d in recs]
    print(name,"strong motion p10/med/p90", round(pct(vs,.1),3), round(med(vs),3), round(pct(vs,.9),3))
# opening classes from agg
agg=json.load(open('data/aggregate.json',encoding='utf-8'))
print("\nagg openers ver", agg['ver']['openers'])
print("agg openers zack", agg['zack']['openers'])
