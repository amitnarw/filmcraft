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

ABBR={"mr","mrs","ms","dr","st","mt","jr","sr","vs","etc","inc","no","u.s","a.m","p.m","e.g","i.e","ave","blvd","approx","ft","oz","lb","lbs","gen","capt","sgt","col","lt","gov","sen","rep","rev","prof","dept","est","vol","jan","feb","mar","apr","jun","jul","aug","sep","sept","oct","nov","dec","dc","u.k","s."}
def merged_sents(d):
    out=[]
    for s in d['language']['sentences']:
        s=s.strip()
        if not s: continue
        if out:
            prev=out[-1]
            toks=re.findall(r"[A-Za-z0-9.'\u2019]+", prev)
            last=toks[-1].lower() if toks else ""
            nf=re.match(r"\s*([A-Za-z'])", s)
            n=nf.group(1) if nf else ""
            if (not prev.rstrip().endswith(('.','?','!'))) or last in ABBR or last.rstrip('.') in ABBR or n.islower():
                out[-1]=prev+' '+s
                continue
        out.append(s)
    return out

recs=[json.load(open(p,encoding='utf-8')) for p in sorted(glob.glob('data/zack/*.json'))]
S='fRB508Qj3eQ'
narr=[d for d in recs if d['id']!=S]

# timing helper from sentence arrays: word timings advance by raw sentence word counts
def raw_times(d):
    L=d['language']; wt=d['audio']['word_timings']
    counts=L.get('sentence_word_counts') or [wc(s) for s in L['sentences']]
    idx=0; out=[]
    for s,c in zip(L['sentences'],counts):
        got=0; start=None; end=None
        while idx<len(wt) and got<c:
            t=sw(wt[idx]['word'])
            if wt[idx]['word'].strip(): got+=max(1,len(t))
            if start is None: start=wt[idx]['start']
            end=wt[idx]['end']; idx+=1
        out.append((start,end))
    return out

for d in narr:
    d['_raw_t']=raw_times(d)
    d['_merged']=merged_sents(d)

# --- first sentence stats raw vs merged ---
raw_f=[wc(d['language']['sentences'][0]) for d in narr]
mer_f=[wc(d['_merged'][0]) for d in narr]
print("first sent raw: n",len(raw_f),"mean",round(sum(raw_f)/len(raw_f),2),"med",med(raw_f),"p10",pct(raw_f,.1),"p90",pct(raw_f,.9),"max",max(raw_f))
print("first sent merged: mean",round(sum(mer_f)/len(mer_f),2),"med",med(mer_f),"p10",pct(mer_f,.1),"p90",pct(mer_f,.9),"max",max(mer_f))
print(" clips where first merged sentence != raw:", [(d['id'],wc(d['language']['sentences'][0]),wc(d['_merged'][0])) for d in narr if wc(d['language']['sentences'][0])!=wc(d['_merged'][0])])

# --- merged s1 end timing: assign word counts cumulatively using merged word counts ---
def merged_ends(d):
    wt=d['audio']['word_timings']; idx=0; out=[]
    for s in d['_merged']:
        c=wc(s); got=0; end=None; start=None
        while idx<len(wt) and got<c:
            t=sw(wt[idx]['word'])
            if wt[idx]['word'].strip(): got+=max(1,len(t))
            if start is None: start=wt[idx]['start']
            end=wt[idx]['end']; idx+=1
        out.append((start,end))
    return out
for d in narr: d['_mt']=merged_ends(d)
e=[d['_mt'][0][1] for d in narr]; ep=[d['_mt'][0][1]/d['video']['duration_s']*100 for d in narr]
print("\nmerged s1 end: med",round(med(e),2),"p10/p90",round(pct(e,.1),2),round(pct(e,.9),2),"| pct med/p10/p90",round(med(ep),2),round(pct(ep,.1),2),round(pct(ep,.9),2))
print(" pct sorted 20..31:", [round(x,2) for x in sorted(ep)][20:32])
print(" 3rd..: count values >=14.5:", sum(x>=14.5 for x in ep))

# --- Table 5 marker first landing: merged start times ---
CORE={"but","so","then","now","well","because"}
def cm(ws):
    if not ws: return None
    if ws[0].lower() in CORE: return ws[0].lower()
    if len(ws)>=2 and ws[0].lower()=="you" and ws[1].lower()=="see": return "you see"
    return None
first={}; all_first=[]
first_prev={}
for d in narr:
    seen=set()
    for i,s in enumerate(d['_merged']):
        if i==0: continue
        m=cm(sw(s))
        if m:
            stt=d['_mt'][i][0]; p=stt/d['video']['duration_s']*100
            first.setdefault(m,[]).append((d['id'],round(stt,2),round(p,1)))
            # prev-end variant
            prev_end=d['_mt'][i-1][1]
            first_prev.setdefault(m,[]).append(prev_end)
            if m not in seen and not any(x[0]==m for x in []):
                pass
    # per-video first
    for m in CORE|{"you see"}:
        vals=[d['_mt'][i][0] for i,s in enumerate(d['_merged']) if i>0 and cm(sw(s))==m]
        if vals:
            all_first.append((m,min(vals), min(vals)/d['video']['duration_s']*100, d['id']))
print("\nTable5 first-landing recompute (first word start of first sentence starting with marker):")
for m in ["but","so","then","now","you see","well","because"]:
    v=[a for a in all_first if a[0]==m]
    ss=[a[1] for a in v]; pp=[a[2] for a in v]
    print(f" {m}: videos {len(v)} occ? first med s {med(ss):.2f} med% {med(pp):.1f} p10s {pct(ss,.1):.2f} p90s {pct(ss,.9):.2f}")
    if m in ("now","but","well"):
        print("   values:", sorted((round(a[1],1), a[3]) for a in v))
core_v=[a for a in all_first]
print(" core first med s", round(med([a[1] for a in core_v]),2), "med%", round(med([a[2] for a in core_v]),1), "p10/p90 s", round(pct([a[1] for a in core_v],.1),2), round(pct([a[1] for a in core_v],.9),2))
# occurrences by marker (raw sentences sentence-initial)
occ=Counter()
for d in narr:
    for i,s in enumerate(d['language']['sentences']):
        if i==0: continue
        m=cm(sw(s))
        if m: occ[m]+=1
print(" raw sentence-init occurrences:", dict(occ), "sum", sum(occ.values()))
# all-position counts of words
for w in ["but","so","then","now","because","well"]:
    n=sum(1 for d in narr for x in sw(d['language']['full_text']) if x.lower()==w)
    print(f" any-position '{w}': {n} occurrences")
ys=sum(1 for d in narr for x in [1] if re.search(r"\byou see\b", d['language']['full_text'], re.I))
# 'you see' occurrences
ys_occ=sum(len(re.findall(r"\byou see\b", d['language']['full_text'], re.I)) for d in narr)
print(" 'you see' occurrences", ys_occ)

# --- first sentence end by era (merged) ---
for era,lo,hi in [("2022",2022,2022),("2023-25",2023,2025),("2026",2026,2026)]:
    sub=[d for d in narr if lo<=int(d['upload_date'][:4])<=hi]
    ss=[d['_mt'][0][1] for d in sub]; pp=[d['_mt'][0][1]/d['video']['duration_s']*100 for d in sub]
    print(f" era {era} n={len(sub)} s1end med {med(ss):.2f} p10 {pct(ss,.1):.2f} p90 {pct(ss,.9):.2f} pct med {med(pp):.1f}")

# --- numbers details ---
print("\n=== NUMBERS ===")
NUMW={"two","three","four","five","six","seven","eight","nine","ten","eleven","twelve","thirteen","fourteen","fifteen","sixteen","seventeen","eighteen","nineteen","twenty","thirty","forty","fifty","sixty","seventy","eighty","ninety","hundred","thousand","million","billion","trillion","half","dozen","couple"}
digit_tok_total=0; vids_digit=0; nw_total=0; vids_any=0
sents_with=0; s1_digit=0; fin_digit=0; tok_sents=Counter()
for d in narr:
    txt=d['language']['full_text']
    dt=re.findall(r"\$?\d[\d,]*(?:\.\d+)?%?", txt)
    digit_tok_total+=len(dt); vids_digit+=1 if dt else 0
    nw=[w for w in sw(txt) if w.lower() in NUMW]
    nw_total+=len(nw)
    if dt or nw: vids_any+=1
    for i,s in enumerate(d['_merged']):
        dd=re.findall(r"\$?\d[\d,]*(?:\.\d+)?%?", s)
        if dd:
            sents_with+=1; tok_sents[len(dd)]+=1
            if i==0: s1_digit+=1
            if i==len(d['_merged'])-1: fin_digit+=1
print("digit videos",vids_digit,"tokens",digit_tok_total,"numwords",nw_total,"any videos",vids_any)
print("digit sentences (merged)",sents_with,"token-count dist",dict(tok_sents),"s1",s1_digit,"final",fin_digit)

# --- contractions ---
CONTR=re.compile(r"\b(?:i'm|i've|i'll|i'd|you're|you've|you'll|you'd|he's|she's|it's|that's|there's|what's|who's|where's|here's|let's|we're|we've|we'll|we'd|they're|they've|they'll|they'd|isn't|aren't|wasn't|weren't|don't|doesn't|didn't|won't|wouldn't|can't|couldn't|shouldn't|hasn't|haven't|hadn't|ain't|gonna|wanna|kinda|sorta)\b", re.I)
tot=0; vids=0; per=[]
for d in narr:
    m=CONTR.findall(d['language']['full_text'])
    tot+=len(m); vids+=1 if m else 0; per.append(len(m))
print("\ncontractions",tot,"vids",vids,"per100w",round(tot/sum(d['language']['n_words'] for d in narr)*100,2))
print(" contraction tokens by era:")
for era,lo,hi in [("2022",2022,2022),("2023-25",2023,2025),("2026",2026,2026)]:
    sub=[d for d in narr if lo<=int(d['upload_date'][:4])<=hi]
    c=sum(len(CONTR.findall(d['language']['full_text'])) for d in sub); w=sum(d['language']['n_words'] for d in sub)
    print("  ",era, c, w, round(c/w*100,2))

# --- Final sentence content overlap with several definitions ---
STOP={"a","an","the","and","or","but","so","if","when","of","to","in","on","for","with","at","by","from","as","that","this","it","its","is","was","were","are","be","been","had","has","have","he","she","they","them","their","his","her","you","your","we","our","i","me","my","not","no","do","did","does","will","would","could","can","up","out","into","about","over","after","before","while","which","who","than","then","there","here","two","three","four","five","six","seven","eight","nine","ten","one","just","also","very","more","most","all","some","any","only","what","how","why","where","like","really"}
def toks(s): return [w.lower() for w in sw(s)]
for minlen in [3,4,5]:
    c=sum(1 for d in narr if (set(w for w in toks(d['_merged'][0]) if len(w)>=minlen and w not in STOP) & set(w for w in toks(d['_merged'][-1]) if len(w)>=minlen and w not in STOP)))
    print(" final echo content overlap minlen",minlen,":",c)
# without stop filter
for minlen in [4]:
    c=sum(1 for d in narr if (set(w for w in toks(d['_merged'][0]) if len(w)>=minlen) & set(w for w in toks(d['_merged'][-1]) if len(w)>=minlen)))
    print(" final echo raw overlap minlen4 no stop:",c)

# --- 05 draft counts ---
print("\n=== DRAFT (05 s4.7) ===")
draft=["Your power bill is going up, and AI is part of why.",
"Data centers pay for their power. So why does yours go up?",
"Because the grid stays ready for them all the time.",
"It pays power plants to sit ready, and spreads the cost across the grid, including your bill.",
"PJM runs America's biggest grid, where reserve power cost twenty-nine dollars a megawatt-day in 2024.",
"But the latest auction hit its cap. Three hundred thirty-seven dollars, eighty-three cents.",
"Independent monitor estimates data centers added twenty-nine billion dollars to capacity costs.",
"Then in December, a new law made new data centers pay for their upgrades.",
"The costs already in your bill? Still there.",
"AI isn't the only reason, but it's part of it now, and you're paying every month."]
import re
def study_tok(s):
    # digits/words as tokens, hyphen compounds split, apostrophes kept in word? assume split on whitespace/punct except apostrophe and hyphen
    return re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?", s)
allt=[]
for line in draft:
    # split sentences for count
    sents=[x.strip() for x in re.split(r"(?<=[.!?])\s+", line) if x.strip()]
    toks=study_tok(line)
    allt+=toks
    print(len(toks), [len(study_tok(s)) for s in sents], "|", line[:70])
print("total tokens",len(allt))
print("contractions",CONTR.findall(" ".join(draft)))
print("you/your/yours tokens", [w for w in allt if re.search(r'^(you|your|yours|youre|you\x27re)$',w,re.I)])

# --- script_ours.json / voice_ours ---
sc=json.load(open('data/ours/script_ours.json',encoding='utf-8'))
print("\nscript_ours type",type(sc), str(sc)[:800])
vo=json.load(open('data/ours/voice_ours.json',encoding='utf-8'))
print("\nvoice_ours keys", list(vo.keys()) if isinstance(vo,dict) else type(vo))
if isinstance(vo,dict):
    for k,v in list(vo.items())[:6]:
        print(" ",k, str(v)[:200])
