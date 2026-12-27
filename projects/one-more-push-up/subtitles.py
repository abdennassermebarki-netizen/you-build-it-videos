#!/usr/bin/env python3
"""vo.json -> subtitles.srt (upload next to the film; nothing is burned in)"""
import json,re,os
P=os.path.dirname(os.path.abspath(__file__));V=json.load(open(P+'/vo.json'));N={'N':'','you':'You: ','big':'You: ','oak':'Mrs Oak: ','coach':'Coach: ','rex':'Rex: ','rexb':'Rex: '}
f=lambda t:f"{int(t//3600):02}:{int(t//60%60):02}:{int(t%60):02},{int(t%1*1000):03}";o=[]
for l in V['lines']:
    C=[[]]
    for w in l['words']:
        C[-1].append(w);n=len(' '.join(q[0] for q in C[-1]))
        if n>30 and re.search(r'[.,?!]$',w[0]) or n>58: C.append([])
    C=[c for c in C if c]
    if len(C)>1 and len(C[-1])<3 and not re.search(r'[.?!]$',C[-2][-1][0]): last=C.pop();C[-1]+=last  # no one-word leftovers
    for i,c in enumerate(C):
        a=max(c[0][1],l['start']) if i else l['start'];b=C[i+1][0][1]-.02 if i+1<len(C) else l['end']+.15
        o.append(f"{len(o)+1}\n{f(a)} --> {f(b)}\n{(N[l['who']] if not i else '')+' '.join(q[0] for q in c)}\n")
open(P+'/subtitles.srt','w').write('\n'.join(o));print(len(o),'subtitles')
