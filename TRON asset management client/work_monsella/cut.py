import json,subprocess,os,re
RAW='../nikhil video/'
G={}
for line in open('gaps.txt'):
    f,rest=line.split(' ',1); G[f.replace('.wav','')]=[tuple(map(float,m)) for m in re.findall(r'\[([\d.]+)-([\d.]+)\]',rest)]
DUR={'IMG_3637':13.375,'IMG_3643':10.74,'IMG_3653':18.2767,'IMG_3661':26.45,'IMG_3666':11.04}
MIN=0.45; PRE=0.10; POST=0.14
segs=[]
for c,d in DUR.items():
    gaps=[g for g in G[c] if g[1]-g[0]>=MIN]
    # islands between long gaps
    edges=[0.0]+[x for g in gaps for x in g]+[d]
    isl=[(edges[i],edges[i+1]) for i in range(0,len(edges),2) if edges[i+1]-edges[i]>0.12]
    for a,b in isl:
        segs.append(dict(clip=c,src_in=round(max(0,a-PRE),3),src_out=round(min(d,b+POST),3)))
t=0
for i,s in enumerate(segs):
    s['dur']=round(s['src_out']-s['src_in'],3); s['t0']=round(t,3); s['zoom']=i%2; t+=s['dur']
json.dump(segs,open('cut.json','w'),indent=1); print(len(segs),'segments',round(t,2),'s')
