import json,subprocess,os
R=os.path.expanduser('~/Downloads/tron raw videos /rohil video/')
# speech islands (from silencedetect -38dB/0.22s); merged where the pause is a beat
isl={'IMG_3612':[(1.316,7.564),(8.159,10.628),(11.378,19.40)],
 'IMG_3613':[(0.893,6.560),(7.230,11.993),(12.430,14.623)],
 'IMG_3614':[(1.050,3.951),(4.431,7.473),(7.951,13.063)],
 'IMG_3615':[(0.604,4.106),(4.62,5.387),(5.981,16.740)],
 'IMG_3616':[(1.043,6.470),(6.909,10.425)]}
PRE,POST=0.05,0.11
segs=[];t=0
for c,L in isl.items():
  for i,(a,b) in enumerate(L):
    post=POST+(0.12 if i==len(L)-1 else 0)  # small breath at end of each idea
    a2=max(0,a-PRE); b2=b+post
    segs.append(dict(clip=c,src_in=round(a2,3),src_out=round(b2,3),t0=round(t,3),dur=round(b2-a2,3)))
    t+=b2-a2
json.dump(segs,open('cut.json','w'),indent=1)
print(len(segs),'segments',round(t,2),'s')
