import json,glob,re,math
from collections import Counter
def pct(xs,q):
    xs=sorted(xs); h=(len(xs)-1)*q; lo=math.floor(h); hi=math.ceil(h); return xs[lo]+(xs[hi]-xs[lo])*(h-lo)
med=lambda xs:pct(xs,.5)
zs=[json.load(open(p,encoding='utf-8')) for p in sorted(glob.glob('data/zack/*.json'))]
narr=[d for d in zs if d['id']!='fRB508Qj3eQ']
print('batch files:', [(b.split('batches')[-1], len([l for l in open(b,encoding='utf-8') if l.strip()])) for b in sorted(glob.glob('data/batches/zack-*.txt'))])
for b in sorted(glob.glob('data/batches/zack-*.txt')):
    ids=[l.strip().split()[0] for l in open(b,encoding='utf-8') if l.strip() and not l.startswith('#')]
    ds=[next(d['upload_date'] for d in zs if d['id']==i) for i in ids if any(d['id']==i for d in zs)]
    print(' ',b.split('batches')[-1],len(ids),'dates',min(ds) if ds else None,max(ds) if ds else None)
census=open('data/census-zack-shorts.tsv',encoding='utf-16').read().strip().split('\n')
print('census lines',len(census),'header',census[0][:120],'row',census[1][:120])
for label,ys in [('2022',[2022]),('2023-25',[2023,2024,2025]),('2026',[2026]),('all',[2022,2023,2024,2025,2026])]:
    sub=[d for d in zs if int(d['upload_date'][:4]) in ys]
    subn=[d for d in sub if d['id']!='fRB508Qj3eQ']
    print(label,'n',len(sub),'views med',round(med([d['view_count'] for d in sub])/1e6,2),'dur med',round(med([d['video']['duration_s'] for d in sub]),1),'words med',med([d['language']['n_words'] for d in sub]),'wps med',round(med([d['audio']['words_per_s'] for d in sub]),2),'asw med',round(med([d['language']['avg_sentence_words'] for d in sub]),1),'fk med',round(med([d['language']['flesch_kincaid_grade'] for d in sub]),1))
    print('   narrated only n',len(subn),'views med',round(med([d['view_count'] for d in subn])/1e6,2),'words med',med([d['language']['n_words'] for d in subn]),'asw',round(med([d['language']['avg_sentence_words'] for d in subn]),1),'fk',round(med([d['language']['flesch_kincaid_grade'] for d in subn]),1))
txt=[' '.join(d['language']['sentences']) for d in narr]
col=sum(t.count(':') for t in txt); semi=sum(t.count(';') for t in txt)
print('colons',col,'semicolons',semi, 'examples', [ (d['id'], s) for d in narr for s in d['language']['sentences'] if ':' in s or ';' in s][:5])
for w in ['however','therefore','moreover','furthermore','additionally','consequently','nevertheless','thus','hence']:
    hits=sum(len(re.findall(r'\b'+w+r'\b',d['language']['full_text'],re.I)) for d in narr)
    print(' formal',w,hits)
q=[(d['id'],d['language']['counts']['question_marks']) for d in narr if d['language']['counts'].get('question_marks')]
print('qmarks',sum(x[1] for x in q),'videos',len(q),q)
def tris(s):
    w=[x.lower() for x in re.findall(r"[A-Za-z0-9']+",s)]
    return set(tuple(w[i:i+3]) for i in range(len(w)-2))
r3=0
for d in narr:
    sents=d['language']['sentences']
    seen={}; ok=False
    for i,s in enumerate(sents):
        for tg in tris(s):
            if tg in seen and seen[tg]!=i:
                ok=True; break
            seen[tg]=i
        if ok: break
    r3+=1 if ok else 0
print('videos with repeated 3gram across sentences',r3)
for d in narr:
    p=d['language']['counts'].get('percent')
    if p: print(' percent',d['id'],p)
print('all first sentences:')
for d in zs:
    print('  ',d['id'],'|',d['language']['sentences'][0][:70])
