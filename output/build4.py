import subprocess, numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W='/tmp/claude-0/-home-user-bulletz/da3a21a0-ac7e-5fa9-bef4-a9e14c442e24/scratchpad/w/'
U='/root/.claude/uploads/da3a21a0-ac7e-5fa9-bef4-a9e14c442e24/'
V=U+'970acbd7-caixa2_apresentacao_v2_0001-1175.mp4'
A=U+'79b2f554-AudioTranscriberAI_Red_Devil_Vortex_-_Open_The_Gates_OFFICIAL_VIDEO.mp3'
LOGO='/tmp/claude-0/-home-user-bulletz/da3a21a0-ac7e-5fa9-bef4-a9e14c442e24/images/1.webp'
T=0.6665
CX=np.load(W+'bx.npy');CY=np.load(W+'by.npy')
def poly(ss,se,d,deg=3):
    i0=int(ss*30);i1=min(int(se*30),len(CX))
    t=(np.arange(i0,i1)/30-ss)*(d/(se-ss));x=CX[i0:i1];y=CY[i0:i1]
    ok=~np.isnan(x);k=np.ones(9)/9
    xs_=np.convolve(np.where(ok,x,np.nanmean(x)),k,'same');ys_=np.convolve(np.where(ok,y,np.nanmean(y)),k,'same')
    px=np.polyfit(t,xs_,deg)[::-1];py=np.polyfit(t,ys_,deg)[::-1]
    return px,py
def pe(c): return '+'.join(f'({v:.5f})*pow(t,{k})' for k,v in enumerate(c))
def run(c): subprocess.run(c,check=True)
# mask
m=np.zeros((1080,1080),np.uint8)
for y in range(1080):
    d=min(y,1079-y); m[y,:]=int(255*min(1,(d/170))**1.5)
Image.fromarray(m).save(W+'mask.png')
# (beats, src_start, src_end, cx, z)
shots=[(4,0.8,4.0,960,1.4),(4,4.0,7.0,950,1.1),(4,7.0,10.2,960,1.1),(4,10.2,13.0,960,1.1),
 (4,13.0,16.0,900,1.2),(4,16.0,19.0,850,1.1),(4,19.0,22.0,960,1.15),(4,22.0,25.0,980,1.25),
 (4,26.0,29.0,980,1.3),(2,32.0,33.3,960,1.1),(2,33.3,34.6,960,1.2),(2,34.6,36.4,960,1.2),(4,36.4,39.1,900,1.0)]
parts=[]
def shot_filter(n,ss,se,cx,z,bgonly=False,track=False):
    d=n*T; f=d/(se-ss); cw=1080/z
    x0=max(0,min(1920-cw,cx-cw/2)); y0=540-cw/2
    s=f"[0:v]setpts=PTS*{f:.5f},fps=30,split=2[a][b];" if not bgonly else f"[0:v]setpts=PTS*{f:.5f},fps=30,split=2[a][b];[a]nullsink;"
    s+=f"[b]scale=-2:1920,crop=1080:1920:{(x0+cw/2)*1920/1080-540:.1f}:0,gblur=sigma=45,eq=brightness={-0.30 if bgonly else -0.30}:saturation=1.2[bg];"
    if bgonly: s+="[bg]null[o]"; return s
    if track:
        px,py=poly(ss,se,d); P=600
        s+=f"[a]pad={1920+2*P}:{1080+2*P}:{P}:{P}:black,crop=w={cw:.1f}:h={cw:.1f}:x='{P}-{cw/2:.1f}+{pe(px)}':y='{P}-{cw/2:.1f}+{pe(py)}',scale=1080:1080,format=rgba[sq0];"
    else:
        s+=f"[a]crop={cw:.1f}:{cw:.1f}:{x0:.1f}:{y0:.1f},scale=1080:1080,format=rgba[sq0];"
    s+=f"[1:v]format=gray[mk];[sq0][mk]alphamerge[sq1];"
    s+=f"[sq1]scale=w='1080*(1+0.055*exp(-mod(t,{T})*7))':h='1080*(1+0.055*exp(-mod(t,{T})*7))':eval=frame[sq];"
    s+=f"[bg][sq]overlay=x='(W-w)/2':y='900-h/2':eval=frame,eq=brightness='0.10*exp(-mod(t,{T})*9)':eval=frame,eq=contrast=1.08:saturation=1.1[o]"
    return s
for i,(n,ss,se,cx,z) in enumerate(shots+[(6,34.0,35.0,960,1.0)]):
    last=(i==len(shots))
    open(W+f'f{i}.txt','w').write(shot_filter(n,ss,se,cx,z,bgonly=last,track=(i<7)))
    run(['ffmpeg','-v','error','-y','-ss',str(ss),'-t',str(se-ss),'-i',V,'-loop','1','-i',W+'mask.png',
         '-filter_complex_script',W+f'f{i}.txt','-map','[o]','-t',str(n*T),'-r','30','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p',W+f'u{i}.mp4'])
    parts.append(W+f'u{i}.mp4')
open(W+'list4.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',W+'list4.txt','-c','copy',W+'base4.mp4'])
print('base ok')
