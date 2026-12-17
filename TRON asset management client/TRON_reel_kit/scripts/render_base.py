import json,subprocess,os
R=os.path.expanduser('~/Downloads/tron raw videos /rohil video/')
G="eq=contrast=1.06:saturation=1.08:gamma=0.98,colorbalance=rs=0.02:bs=-0.03:rh=0.03:bh=-0.04,vignette=PI/5"
segs=json.load(open('cut.json'))
for i,s in enumerate(segs):
  d=s['dur']
  subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s['src_in']),'-i',R+s['clip']+'.MOV','-t',str(d),
   '-vf',G+',fps=30,format=yuv420p','-af',f'afade=t=in:d=0.012,afade=t=out:st={d-0.015}:d=0.015,aresample=48000',
   '-c:v','libx264','-crf','12','-preset','medium','-c:a','pcm_s16le',f'seg/{i:02d}.mov'],check=True)
open('seg/list.txt','w').write(''.join(f"file '{i:02d}.mov'\n" for i in range(len(segs))))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i','seg/list.txt','-c','copy','base_raw.mov'],check=True)
