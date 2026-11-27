import subprocess, numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W='/tmp/claude-0/-home-user-bulletz/da3a21a0-ac7e-5fa9-bef4-a9e14c442e24/scratchpad/w/'
U='/root/.claude/uploads/da3a21a0-ac7e-5fa9-bef4-a9e14c442e24/'
V=U+'970acbd7-caixa2_apresentacao_v2_0001-1175.mp4'
A=U+'79b2f554-AudioTranscriberAI_Red_Devil_Vortex_-_Open_The_Gates_OFFICIAL_VIDEO.mp3'
LOGO='/tmp/claude-0/-home-user-bulletz/da3a21a0-ac7e-5fa9-bef4-a9e14c442e24/images/1.webp'
T=0.6665
def run(c): subprocess.run(c,check=True)
# mask
m=np.zeros((1080,1080),np.uint8)
for y in range(1080):
    d=min(y,1079-y); m[y,:]=int(255*min(1,(d/170))**1.5)
Image.fromarray(m).save(W+'mask.png')
# (beats, src_start, src_end, cx, z)
shots=[(4,1.0,3.7,960,1.45),(2,5.0,6.3,950,1.15),(2,9.0,10.3,960,1.15),(4,11.0,13.7,960,1.1),
 (4,14.0,16.7,900,1.2),(2,18.0,19.3,850,1.1),(2,20.3,21.6,960,1.2),(4,24.0,26.7,980,1.3),
 (2,32.0,33.3,960,1.1),(2,33.3,34.6,960,1.2),(4,36.4,39.1,900,1.0)]
parts=[]
def shot_filter(n,ss,se,cx,z,bgonly=False):
    d=n*T; f=d/(se-ss); cw=1080/z
    x0=max(0,min(1920-cw,cx-cw/2)); y0=540-cw/2
    s=f"[0:v]setpts=PTS*{f:.5f},fps=30,split=2[a][b];" if not bgonly else f"[0:v]setpts=PTS*{f:.5f},fps=30,split=2[a][b];[a]nullsink;"
    s+=f"[b]scale=-2:1920,crop=1080:1920:{(x0+cw/2)*1920/1080-540:.1f}:0,gblur=sigma=45,eq=brightness={-0.30 if bgonly else -0.30}:saturation=1.2[bg];"
    if bgonly: s+="[bg]null[o]"; return s
    s+=f"[a]crop={cw:.1f}:{cw:.1f}:{x0:.1f}:{y0:.1f},scale=1080:1080,format=rgba[sq0];[1:v]format=gray[mk];[sq0][mk]alphamerge[sq1];"
    s+=f"[sq1]scale=w='1080*(1+0.055*exp(-mod(t,{T})*7))':h='1080*(1+0.055*exp(-mod(t,{T})*7))':eval=frame[sq];"
    s+=f"[bg][sq]overlay=x='(W-w)/2':y='900-h/2':eval=frame,eq=brightness='0.10*exp(-mod(t,{T})*9)':eval=frame,eq=contrast=1.08:saturation=1.1[o]"
    return s
for i,(n,ss,se,cx,z) in enumerate(shots+[(4,34.0,35.0,960,1.0)]):
    last=(i==len(shots))
    open(W+f'f{i}.txt','w').write(shot_filter(n,ss,se,cx,z,bgonly=last))
    run(['ffmpeg','-v','error','-y','-ss',str(ss),'-t',str(se-ss),'-i',V,'-loop','1','-i',W+'mask.png',
         '-filter_complex_script',W+f'f{i}.txt','-map','[o]','-t',str(n*T),'-r','30','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p',W+f's{i}.mp4'])
    parts.append(W+f's{i}.mp4')
open(W+'list.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',W+'list.txt','-c','copy',W+'base.mp4'])
print('base ok')
