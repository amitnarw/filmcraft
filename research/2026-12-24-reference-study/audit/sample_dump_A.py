import json, re, glob
Z=['77gFoiRxHto', 'MMaQpXnMaDk', 'qKP5dQVvCfA', 'XJdpCq0ZOLo', 'fRB508Qj3eQ', 'aMG9oMNiRXg', 'GwgYkoaKcGI', '28tsWUtJP7U', 'IrmAqCMEPbA', 'l5sMyR89wBE', 't0ezeZ4Iag4', '8H_kI3jisUc']
V=['094y1Z2wpJg', 'YHBvOOX3RJQ', 'uXuQF_PPg5U', 'xmYss_hNF4Q', 'AF8d72mA41M', '4Wrc4fHSCpw']
for vid in Z:
    d=json.load(open(f'data/zack/{vid}.json',encoding='utf-8'))
    L=d['language']; A=d['audio']; Vv=d['video']
    print("="*20,vid,d.get('upload_date'),"views",d['view_count'],"dur",round(Vv['duration_s'],1))
    print(" TITLE:",d.get('title'))
    print(" first_sentence:",L['first_sentence'])
    print(" nwords",L['n_words'],"nsent",L['n_sentences'],"avg",round(L['avg_sentence_words'],1),"fk",L['flesch_kincaid_grade'],"counts",{k:v for k,v in L['counts'].items() if v})
    print(" f0",round(A['f0_median_hz'],1),"wps",round(A['words_per_s'],2),"range",A['f0_range_p10_p90_st'],"rms",A['rms_dynamic_db'],"voiced",A['voiced_frames_pct'],"pauses",A['pauses']['count_ge_0.25'],A['pauses']['count_ge_0.50'],A['pauses']['max_s'])
    print(" motion",round(Vv['motion_mean_px'],2),"frac",round(Vv['motion_frac_strong'],2),"cuts/min",Vv['cuts_per_min'],"shots",Vv['shot_lengths_s'],"bright",Vv['brightness_mean'],"sat",Vv['saturation_mean'],"edge",round(Vv['edge_density_mean'],4))
    print(" first word start", A['word_timings'][0]['start'] if A.get('word_timings') else None, "last end", A['word_timings'][-1]['end'] if A.get('word_timings') else None)
    print(" TEXT:", L['full_text'][:1200])
    print()
print("#"*30)
for vid in V:
    d=json.load(open(f'data/ver/{vid}.json',encoding='utf-8'))
    L=d['language']; A=d['audio']; Vv=d['video']
    print("="*20,vid,d.get('upload_date'),"views",d.get('view_count'),"dur_full",d.get('duration_full_s'),"clipped",round(Vv['duration_s'],1))
    print(" TITLE:",d.get('title'))
    print(" first_sentence:",L.get('first_sentence'))
    print(" nwords",L['n_words'],"nsent",L['n_sentences'],"avg",round(L['avg_sentence_words'],1),"fk",L['flesch_kincaid_grade'])
    print(" f0",round(A['f0_median_hz'],1),"wps",round(A['words_per_s'],2),"range",A['f0_range_p10_p90_st'],"rms",A['rms_dynamic_db'],"pauses>=.25",A['pauses']['count_ge_0.25'],"max",A['pauses']['max_s'])
    print(" motion",round(Vv['motion_mean_px'],2),"frac",round(Vv['motion_frac_strong'],2),"cuts/min",Vv['cuts_per_min'],"shots",Vv['shot_lengths_s'][:10],"bright",Vv['brightness_mean'])
    wt=A.get('word_timings',[])
    print(" first word start", wt[0]['start'] if wt else None, "last end", wt[-1]['end'] if wt else None)
    qs=[(round(w['start'],2),w['word']) for w in wt if '?' in w['word']]
    print(" ? tokens", qs[:6], "total", len(qs))
    # first 300 chars and any quote hits
    print(" TEXT head:", L['full_text'][:800])
    print()
