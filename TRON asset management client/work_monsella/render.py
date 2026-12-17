import json,subprocess,os
RAW='../nikhil video/'; F=os.path.expanduser('~/Library/Fonts/')
G="eq=contrast=1.05:saturation=1.06,colorbalance=rs=0.015:bs=-0.02,vignette=PI/6"
A='highpass=f=90,afftdn=nf=-30:tn=1,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=150:makeup=2'
segs=json.load(open('cut.json')); parts=[]
os.makedirs('clean',exist_ok=True)
for c in sorted({x['clip'] for x in segs}|{'IMG_3667'}):
    src=f'adobe/{c}.wav' if os.path.exists(f'adobe/{c}.wav') else RAW+c+'.MOV'
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-vn','-af',A+',aresample=48000','-ac','2','clean/'+c+'.wav'],check=True)
for i,s in enumerate(segs):
    d=s['dur']; z=1.12 if s['zoom'] else 1.0
    vf=f"scale=1080:1920,{G},scale=iw*{z}:ih*{z},crop=1080:1920:(iw-1080)/2:(ih-1920)*0.3,fps=30,format=yuv420p"
    o=f'seg/{i:02d}.mov'; parts.append(o)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s['src_in']),'-i',RAW+s['clip']+'.MOV','-ss',str(s['src_in']),'-i','clean/'+s['clip']+'.wav','-t',str(d),'-vf',vf,
      '-map','0:v','-map','1:a','-af',f"afade=t=in:d=0.02,afade=t=out:st={d-0.03}:d=0.03",'-ac','2',
      '-c:v','libx264','-crf','14','-preset','fast','-c:a','pcm_s16le',o],check=True)
# closing card over the VO in IMG_3667 (0.0-12.4s)
PF=F+'PlayfairDisplay-Variable.ttf'; PI=F+'PlayfairDisplay-Italic-Variable.ttf'; MS=F+'Mukta-Bold.ttf'
def T(txt,a,font,sz,y,col='F3EDE2'):
    return (f"drawtext=fontfile='{font}':text='{txt}':fontsize={sz}:fontcolor=0x{col}:x=(w-text_w)/2:"
            f"y={y}+28*max(0\\,1-(t-{a})/0.45)^3:alpha='min(1\\,max(0\\,(t-{a})/0.35))'")
def BOX(x,y,w,h,a): return f"drawbox=x={x}:y={y}:w={w}:h={h}:color=0xC9A45C:t=3:enable='gte(t\\,{a+0.05})'"
layers=[T('TULIP',0.0,PF,170,520),T('MONSELLA',0.45,PF,170,700),
  f"drawbox=x='540-(iw*0.28)*min(1\\,max(0\\,(t-1.6)/0.5))':y=915:w='(iw*0.56)*min(1\\,max(0\\,(t-1.6)/0.5))':h=3:color=0xC9A45C:t=fill",
  T('G O L F   C O U R S E   R O A D',1.84,MS,44,955,'E4C887'),
  BOX(150,1075,360,110,3.12),T('4 & 5 BHK',3.12,MS,52,1102).replace('x=(w-text_w)/2','x=330-text_w/2'),
  BOX(570,1075,360,110,5.14),T('POSSESSION 2027',5.14,MS,40,1110).replace('x=(w-text_w)/2','x=750-text_w/2'),
  T('Great addresses are rare.',7.98,PI,74,1330),T('Great timing is even rarer.',10.1,PI,74,1430,'E4C887')]
bg=("[0:v]trim=start=9.6:duration=0.1,loop=400:1:0,setpts=N/30/TB,scale=1080:1920,boxblur=40:3,"
    "scale='1080*(1+0.04*t/12.6)':-1:eval=frame,crop=1080:1920,eq=brightness=-0.08:saturation=0.7,"
    "drawbox=c=0x0B1F17@0.80:t=fill,vignette=PI/4,trim=duration=12.6")
fc=bg+','+','.join(layers)+",format=yuv420p[v];[1:a]afade=t=out:st=12.4:d=0.2[a]"
subprocess.run(['ffmpeg','-v','error','-y','-i',RAW+'IMG_3666.MOV','-i','clean/IMG_3667.wav',
  '-filter_complex',fc,'-map','[v]','-map','[a]','-t','12.6','-ac','2',
  '-c:v','libx264','-crf','14','-preset','fast','-c:a','pcm_s16le','seg/close.mov'],check=True); parts.append('seg/close.mov')
subprocess.run(['ffmpeg','-v','error','-y','-i','../TRON_reel_kit/endcard/TRON_endcard_from_DfMvC8ASijP.mp4','-vf','scale=1080:1920,fps=30,format=yuv420p',
  '-af','aresample=48000','-ac','2','-c:v','libx264','-crf','14','-c:a','pcm_s16le','seg/end.mov'],check=True); parts.append('seg/end.mov')
n=len(parts); ins=sum([['-i',p] for p in parts],[])
fc=''.join(f'[{i}:v][{i}:a]' for i in range(n))+f'concat=n={n}:v=1:a=1[v][a0];[a0]loudnorm=I=-15:TP=-1.5:LRA=7[a]'
os.makedirs('../Finals/Tulip_Monsella',exist_ok=True)
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[v]','-map','[a]','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p',
  '-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','../Finals/Tulip_Monsella/Monsella_cut_v1.mp4'],check=True)
