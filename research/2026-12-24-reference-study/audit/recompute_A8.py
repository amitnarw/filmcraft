import json, glob, re
zs=[json.load(open(p,encoding='utf-8')) for p in sorted(glob.glob('data/zack/*.json'))]
narr=[d for d in zs if d['id']!='fRB508Qj3eQ']
txt=[(d['id'],d['language']['full_text']) for d in narr]
# called/known as/translates to
hits=[]
for i,t in txt:
    for m in re.finditer(r"(called|known as|translates to)", t, re.I):
        hits.append((i,m.group(0),t[max(0,m.start()-40):m.end()+40].replace('\n',' ')))
print("called/known as/translates hits", len(hits), "videos", len(set(h[0] for h in hits)))
for h in hits: print("  ",h[0],h[1],"|",h[2])
# approximators
approx=re.compile(r"\b(about|around|roughly|over|more than|up to|almost|nearly|at least|some)\b", re.I)
n=0; v=0
for i,t in txt:
    m=approx.findall(t); n+=len(m); v+=1 if m else 0
print("approx tokens", n, "videos", v)
# enough to
for i,t in txt:
    for m in re.finditer(r"enough to\s+[^.]{0,70}", t, re.I):
        print(" enough to:",i,"|",m.group(0)[:100])
# you see comma form
ys=[i for i,t in txt if re.search(r"\byou see,", t, re.I)]
print("you see comma-form videos", len(ys), ys)
# well / now sentence-initial
for w in ['Well','Now','But','So','Then','Because']:
    vids=set(); occ=0
    for i,t in txt:
        for m in re.finditer(r"(^|[.!?]\s+)"+w+r"\b", t):
            vids.add(i); occ+=1
    print("sentence-initial raw",w,"clips",len(vids),"occ",occ)
# CTA regex
cta=re.compile(r"subscribe|subscribing|like and|comment|follow|share|bell|notification|channel|link in|link below|let me know|what do you think|see you next", re.I)
h=[]
for i,t in txt:
    for m in cta.finditer(t):
        h.append((i,m.group(0),t[max(0,m.start()-30):m.end()+30]))
print("CTA hits",len(h),"videos",len(set(x[0] for x in h)))
for x in h: print("  ",x)
# never you/your videos count
you_re=re.compile(r"\b(you|your|you're|you've|you'll|you'd|yours)\b", re.I)
print("no you/your videos", sum(1 for i,t in txt if not you_re.search(t)))
# first-person videos
i_re=re.compile(r"\b(i|me|my|mine|i'm|i've|i'll|i'd)\b")
fp=[(i,len(i_re.findall(t))) for i,t in txt if i_re.search(t)]
print("first person", fp)
# status of 'today' / 'this week'
for w in ['today','this week','this month']:
    hits2=[(i, len(re.findall(r'\b'+w+r'\b',t,re.I))) for i,t in txt if re.search(r'\b'+w+r'\b',t,re.I)]
    print(w, hits2)
