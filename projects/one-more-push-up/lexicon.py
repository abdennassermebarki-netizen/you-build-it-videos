#!/usr/bin/env python3
"""Adds the words the British lexicon lacks. lexicon.py MODEL_DIR -> MODEL_DIR/lexicon-extra.txt (voice.py uses it)"""
import json,re,sys,os
D=sys.argv[1].rstrip('/')+'/';P=os.path.dirname(os.path.abspath(__file__))
def load(f): 
    d={}
    for l in open(D+f,encoding='utf8'):
        q=l.split()
        if q: d.setdefault(q[0].lower(),q[1:])
    return d
gb,us=load('lexicon-gb-en.txt'),load('lexicon-us-en.txt');W=set()
for l in json.load(open(P+'/script.json'))['lines']: W|=set(re.findall(r"[a-z']+",l['text'].lower()))
W|={'missis'};HAND={'missis':'m ˈ ɪ s ɪ z'.split(),'mrs':'m ˈ ɪ s ɪ z'.split()};add={}
def s_end(p):
    x=p[-1]
    if x in 's z ʃ ʒ ʧ ʤ'.split(): return p+['ɪ','z']
    return p+(['s'] if x in 'p t k f θ'.split() else ['z'])
for w in sorted(W):
    if w in gb: continue
    if w in HAND: add[w]=HAND[w];how='hand'
    elif w.endswith('s') and w[:-1] in gb: add[w]=s_end(gb[w[:-1]]);how=w[:-1]+'+s'
    elif w.endswith('es') and w[:-2] in gb: add[w]=s_end(gb[w[:-2]]);how=w[:-2]+'+es'
    elif w.endswith('ed') and (w[:-2] in gb or w[:-1] in gb):
        b=gb.get(w[:-1]) or gb[w[:-2]];x=b[-1];add[w]=b+(['ɪ','d'] if x in 'td' else ['t'] if x in 'p k f s ʃ ʧ θ'.split() else ['d']);how='+ed'
    elif w in us: add[w]=us[w];how='US'
    else: print('MISSING',w);continue
    print(w,how,''.join(add[w]),end=' | ')
open(D+'lexicon-extra.txt','w',encoding='utf8').write(open(D+'lexicon-gb-en.txt',encoding='utf8').read().rstrip('\n')+'\n'+''.join(f"{w} {' '.join(p)}\n" for w,p in add.items()))
