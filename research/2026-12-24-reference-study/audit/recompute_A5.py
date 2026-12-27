import json, re, math, glob, statistics as st
from collections import Counter, defaultdict
def pct(xs,q):
    xs=sorted(xs)
    if not xs: return None
    if len(xs)==1: return xs[0]
    h=(len(xs)-1)*q; lo=math.floor(h); hi=math.ceil(h)
    return xs[lo]+(xs[hi]-xs[lo])*(h-lo)
med=lambda xs:pct(xs,.5)
def sw(s): return re.findall(r"[A-Za-z0-9']+", s)

# 1. direct word timing checks
print("== 1. direct word starts ==")
for vid, word in [("5Ep5tfzJpIg","Well"),("a7_aQ8KqbVQ","Well"),("5jx8XwEGAGU","Well"),("77gFoiRxHto","Well"),("tZMSO9Im3f0","Well"),("28tsWUtJP7U","Now"),("JEUlSDAXlXU","Now")]:
    d=json.load(open(f'data/zack/{vid}.json',encoding='utf-8'))
    hits=[(round(w['start'],2),w['word']) for w in d['audio']['word_timings'] if w['word'].lower().strip('.,?!')==word.lower()][:5]
    print(vid, word, hits, "sent first_words:", [s.split()[0] for s in d['language']['sentences'] if s])

# 2. our script
print("\n== 2. ours script ==")
so=json.load(open('data/ours/script_ours.json',encoding='utf-8'))
L=so['language']
print("keys",list(so.keys()), list(L.keys()))
sents=L['sentences']
print("n_sentences",L.get('n_sentences'),len(sents),"n_words",L.get('n_words'))
lens=[len(sw(s)) for s in sents]
print("lens",lens)
print("sum",sum(lens),"mean",round(sum(lens)/len(lens),2),"median",med(lens),"sd_pop",round(st.pstdev(lens),2),"sd_sample",round(st.stdev(lens),2),"max",max(lens),"<=10",sum(x<=10 for x in lens),round(100*sum(x<=10 for x in lens)/len(lens),0),"<=5",sum(x<=5 for x in lens))
print("counts",L.get('counts'))
txt=" ".join(sents)
print("contractions",re.findall(r"\b(?:isn't|it's|you're|that's|don't|can't|won't|isn't)\b",txt,re.I))
print("colon count",txt.count(':'),"semicolon",txt.count(';'),"qmarks",txt.count('?'))
# you/your tokens
print("you tokens",[w for w in sw(txt) if w.lower() in ('you','your','yours')])
# number expressions
pat=re.compile(r"\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion|twenty-nine|thirty-seven|eighty-three|twenty-four)\b",re.I)
for i,s in enumerate(sents):
    ns=pat.findall(s)
    if ns: print(" s",i+1,ns,"|",s)
# written-voice sentences s3,s8,s10-15
idx=[2,7,9,10,11,12,13,14]
print(" written block lens", [lens[i] for i in idx], "sum", sum(lens[i] for i in idx), "pct", round(100*sum(lens[i] for i in idx)/sum(lens),1))
block=list(range(9,15))
print(" s10-s15 lens", [lens[i] for i in block], "sum", sum(lens[i] for i in block), round(100*sum(lens[i] for i in block)/sum(lens),1))
print(" s10-s15 text:", " ".join(sents[9:15]))
print(" L lines word counts (need line assembly):", [len(sw(l)) for l in []])

# 3. doc 02 checks
print("\n== 3. doc02 ==")
zs=[json.load(open(p,encoding='utf-8')) for p in sorted(glob.glob('data/zack/*.json'))]
z26=[d for d in zs if d['upload_date'].startswith('2026') and d['id']!='fRB508Qj3eQ']
print("2026 qmarks total", sum(d['language']['counts'].get('question_marks',0) for d in z26), [(d['id'],d['language']['counts'].get('question_marks')) for d in z26 if d['language']['counts'].get('question_marks')])
print("2026 pauses >=.5 clips", sum(1 for d in z26 if d['audio']['pauses'].get('count_ge_0.50',0)>0), ">=.8 clips", sum(1 for d in z26 if d['audio']['pauses'].get('count_ge_0.80',0)>0), [(d['id'],d['audio']['pauses'].get('count_ge_0.80')) for d in z26 if d['audio']['pauses'].get('count_ge_0.80',0)>0])
print("2026 voiced pct min/max", min(d['audio']['voiced_frames_pct'] for d in z26), max(d['audio']['voiced_frames_pct'] for d in z26))
# u0Sl
d=json.load(open('data/zack/u0SlTUkF8bs.json',encoding='utf-8'))
print("u0Sl pauses", {k:d['audio']['pauses'].get(k) for k in ['count_ge_0.12','count_ge_0.25','count_ge_0.50','count_ge_0.80','max_s']}, "f0",d['audio']['f0_median_hz'],"wps",d['audio']['words_per_s'],"dyn",d['audio']['rms_dynamic_db'])
# voice takes
vo=json.load(open('data/ours/voice_ours.json',encoding='utf-8'))
ch=vo['chosen']; tk=vo['takes']
print("chosen keys sample", list(ch.keys()), list(ch['L1'].keys()))
print("n lines chosen", len(ch), "f0 values:", {k:v.get('f0_median_hz') for k,v in ch.items()})
inband=[k for k,v in ch.items() if v.get('f0_median_hz') and 125.9<=v['f0_median_hz']<=175.4]
print(" in band chosen", inband)
durs=sum(v['dur_s'] for v in ch.values())
print(" total dur", round(durs,2), "wps at 185 words", round(185/durs,2))
# all takes
allt=[t for line in tk.values() for t in line]
print("all takes",len(allt),"measurable",sum(1 for t in allt if t.get('f0_median_hz')), "null", sum(1 for t in allt if not t.get('f0_median_hz')))
# L5 boundary
print("L5 takes", [t.get('f0_median_hz') for t in tk['L5']])
# verify summary
vs=json.load(open('data/analysis/s2_verify_summary.json',encoding='utf-8'))
for k,v in vs.items():
    print("verify_summary",k, str(v)[:260])
# 3. s3 sheet changes
sc=json.load(open('data/analysis/s3_sheet_changes.json',encoding='utf-8'))
print("\n== 4. s3 sheet changes ==")
print("ours", sc.get('ours'))
print("zack_all", sc.get('zack_all'))
be=sc.get('by_era',{})
for k,v in be.items():
    print(" era",k, {kk:v[kk] for kk in v if kk in ('n','peaks_per_min','longest_quiet_s','median_peaks_per_min','median_longest_quiet_s')} if isinstance(v,dict) else v)

# 5. doc 04 openings coded class counts etc
print("\n== 5. doc04 openings ==")
oc=json.load(open('s4/openings_coded_full.json',encoding='utf-8'))
print("n",len(oc))
print("class counts", Counter(x['class'] for x in oc))
print("form counts", Counter(x.get('first_form') for x in oc))
print("face", Counter(x.get('face_in_first5s') for x in oc), "text", Counter(x.get('text_first5s') for x in oc))
print("group counts", Counter(x.get('group') for x in oc))
for g in ['top','new','low','modern']:
    sub=[x for x in oc if (g=='modern' and x['group'] in ('top','new')) or x['group']==g]
    if sub:
        views=[x['views'] for x in sub if x.get('views')]
        print(" group",g,"n",len(sub),"views min/max/med",min(views),max(views),med(views))
# class medians views
for cls, items in sorted(((c,[x for x in oc if x['class']==c]) for c in set(x['class'] for x in oc))):
    vv=[x['views'] for x in items if x.get('views')]
    print("  class",cls,len(items),"views med", med(vv) if vv else None)
# ver strata by upload year, group
vers={json.load(open(p,encoding='utf-8'))['id']: json.load(open(p,encoding='utf-8')) for p in glob.glob('data/ver/*.json')}
for g in ['top','new','low']:
    sub=[vers[x['id']] for x in oc if x['group']==g]
    yrs=sorted(set(str(d['upload_date'])[:4] for d in sub))
    print(" grp",g,"years",yrs,"n",len(sub), "upload", sorted(set(str(d['upload_date']) for d in sub)))
    print("   views", sorted(x for x in (d.get('view_count') for d in sub) if x is not None))
    print("   full dur", sorted(x for x in (d.get('duration_full_s') for d in sub) if x is not None))
# modern word sum and stats
mod=[vers[x['id']] for x in oc if x['group'] in ('top','new')]
print("modern n",len(mod),"words",sum(d['language']['n_words'] for d in mod))
for field in ['wps','f0_median_hz','f0_range_p10_p90_st','f0_std_st','rms_dynamic_db','avg_sentence_words']:
    key={'wps':'words_per_s','f0_median_hz':'f0_median_hz','f0_range_p10_p90_st':'f0_range_p10_p90_st','f0_std_st':'f0_std_st','rms_dynamic_db':'rms_dynamic_db','avg_sentence_words':'avg_sentence_words'}[field]
    if key=='avg_sentence_words':
        vs=[d['language']['avg_sentence_words'] for d in mod]
    else:
        vs=[d['audio'][key] for d in mod]
    print(" modern",field,"med",round(med(vs),2))
print(" modern cuts", round(med([d['video']['cuts_per_min'] for d in mod]),1), "shot", round(med([d['video']['median_shot_s'] for d in mod]),2), "motion", round(med([d['video']['motion_mean_px'] for d in mod]),2))
# pooled modern sentence lengths
modc=[d['language'].get('sentence_word_counts') or [len(sw(s)) for s in d['language']['sentences']] for d in mod]
flat=[x for c in modc for x in c]
print(" modern pooled sentences n",len(flat),"p10/25/50/75/90/99", [pct(flat,q) for q in (.1,.25,.5,.75,.9,.99)])
print(" modern per-clip <=8% med", round(med([100*sum(x<=8 for x in c)/len(c) for c in modc]),1), ">=25% med", round(med([100*sum(x>=25 for x in c)/len(c) for c in modc]),1))
# modern pause rates
for thr in ['count_ge_0.25','count_ge_0.50','count_ge_0.80']:
    vs=[d['audio']['pauses'][thr]/d['audio']['speech_span_s'] for d in mod]
    print(" modern",thr,"med",round(med(vs),3), "p10/p90", round(pct(vs,.1),3), round(pct(vs,.9),3))
print(" modern strong motion med", round(med([d['video']['motion_frac_strong'] for d in mod]),3))
print(" modern questions marks/1k", round(sum(d['language']['counts'].get('question_marks',0) for d in mod)/sum(d['language']['n_words'] for d in mod)*1000,1))
for f in ['you_your','i_me_my','we_our','so','now','actually']:
    if any(f in d['language']['counts'] for d in mod):
        print(" modern counts",f, round(sum(d['language']['counts'].get(f,0) for d in mod)/sum(d['language']['n_words'] for d in mod)*1000,1))
# First 15s you/your and ? per doc 04 §5.2
def first15_has(d, regex):
    wt=d['audio']['word_timings']
    txt=" ".join(w['word'] for w in wt if w['start']<15)
    return bool(re.search(regex, txt, re.I))
print(" ver you in first 15s:", sum(1 for d in vers.values() if first15_has(d, r"\b(you|your|you're|you'll|you've|yours)\b")), "first 30s:", sum(1 for d in vers.values() if " ".join(w['word'] for w in d['audio']['word_timings'] if w['start']<30) and re.search(r"\b(you|your|you're|you'll|you've|yours)\b", " ".join(w['word'] for w in d['audio']['word_timings'] if w['start']<30), re.I)))
print(" ver you/your first sentence:", sum(1 for d in vers.values() if re.search(r"\b(you|your|you're|you'll|you've|yours)\b", d['language'].get('first_sentence',''), re.I)))
# zack first 15/30 you
zs55=[d for d in zs if d['id']!='fRB508Qj3eQ']
def z_has(d,T,regex):
    txt=" ".join(w['word'] for w in d['audio']['word_timings'] if w['start']<T)
    return bool(re.search(regex,txt,re.I))
print(" zack you first15:", sum(1 for d in zs55 if z_has(d,15,r"\b(you|your|you're|you'll|you've|yours)\b")), "first30:", sum(1 for d in zs55 if z_has(d,30,r"\b(you|your|you're|you'll|you've|yours)\b")))
# ver max pause 40.18
for d in vers.values():
    if d['audio']['pauses']['max_s']>10:
        print(" ver huge max pause", d['id'], d['audio']['pauses']['max_s'], [p for p in d['audio']['pauses'].get('longest',[])][:3])
        print("   pause context words near gap:", [ (round(w['start'],1), w['word']) for w in d['audio']['word_timings'] if 50<w['start']<100 ][:25])
