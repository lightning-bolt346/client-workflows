import sys,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
for f in sys.argv[1:]:
    a,sr=sf.read(f); a=sosfilt(butter(4,[150,4000],'bandpass',fs=sr,output='sos'),a)
    h=int(.03*sr); e=np.array([20*np.log10(np.sqrt((a[i:i+h]**2).mean())+1e-9) for i in range(0,len(a)-h,h)])
    fl=np.percentile(e,10); pk=np.percentile(e,95); th=fl+0.35*(pk-fl)
    sp=e>th; gaps=[];i=0
    while i<len(sp):
        if not sp[i]:
            j=i
            while j<len(sp) and not sp[j]: j+=1
            if (j-i)*.03>=0.18: gaps.append((round(i*.03,2),round(j*.03,2)))
            i=j
        else: i+=1
    print(f, f'floor {fl:.0f} peak {pk:.0f}', ' '.join(f'[{x}-{y}]' for x,y in gaps))
