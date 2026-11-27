from PIL import Image, ImageDraw, ImageFont, ImageFilter
import subprocess
W='/tmp/claude-0/-home-user-bulletz/da3a21a0-ac7e-5fa9-bef4-a9e14c442e24/scratchpad/w/'
B='/tmp/claude-0/-home-user-bulletz/da3a21a0-ac7e-5fa9-bef4-a9e14c442e24/images/'
U='/root/.claude/uploads/da3a21a0-ac7e-5fa9-bef4-a9e14c442e24/'
A=U+'79b2f554-AudioTranscriberAI_Red_Devil_Vortex_-_Open_The_Gates_OFFICIAL_VIDEO.mp3'
fuel=Image.open(B+'1.webp').convert('RGBA'); gc=Image.open(B+'2.webp').convert('RGBA'); rdv=Image.open(B+'3.webp').convert('RGBA')
T=0.6665; b=lambda k:round(k*T,3)
F='/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf'
def text_img(txt,size,fill,bg=None,pad=(40,18),track=4,stroke=0):
    f=ImageFont.truetype(F,size)
    tmp=Image.new('RGBA',(3000,size*2),(0,0,0,0));d=ImageDraw.Draw(tmp);x=0
    for ch in txt:
        d.text((x,size//2),ch,font=f,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0,255));x+=d.textlength(ch,font=f)+track
    t=tmp.crop(tmp.getbbox());t=t.resize((int(t.width*0.9),t.height))
    if bg:
        im=Image.new('RGBA',(t.width+pad[0]*2,t.height+pad[1]*2),bg);im.alpha_composite(t,(pad[0],pad[1]));return im
    return t
def fit(im,w):
    im=im.crop(im.getbbox());return im.resize((w,int(im.height*w/im.width)),Image.LANCZOS)
def glow(im,strength=0.55,r=14,color=(255,255,255)):
    a=im.split()[3].filter(ImageFilter.GaussianBlur(r)).point(lambda v:min(255,int(v*strength)))
    g=Image.new('RGBA',im.size,color+(0,));g.putalpha(a)
    pad=Image.new('RGBA',(im.width+4*r,im.height+4*r),(0,0,0,0));pad.paste(g,(2*r,2*r));pad.alpha_composite(im,(2*r,2*r))
    return pad
def stack(top,txt):
    t=text_img(txt,28 if top.width<400 else 34,(255,255,255,255),track=12,stroke=2)
    im=Image.new('RGBA',(max(top.width,t.width),top.height+20+t.height),(0,0,0,0))
    im.alpha_composite(top,((im.width-top.width)//2,0));im.alpha_composite(t,((im.width-t.width)//2,top.height+20));return im
g=lambda n,im:im.save(W+n)
g('rdv_s.png',glow(fit(rdv,420)))
g('gc_s.png',glow(stack(fit(gc,360),'VOCALS & BASS'),2.6,9,(0,0,0)))
g('rdv_b.png',glow(fit(rdv,620)))
g('gc_b.png',glow(stack(fit(gc,440),'VOCALS & BASS'),2.6,11,(0,0,0)))
g('pre.png',text_img('PREORDER NOW.',64,(255,255,255,255),bg=(215,10,20,235),pad=(28,12)))
g('lim.png',text_img('LIMITED EDITION.',34,(255,255,255,255),track=11,stroke=2))
g('pre2.png',text_img('PREORDER NOW.',72,(255,255,255,255),bg=(215,10,20,240),pad=(34,16)))
g('lim2.png',text_img('LIMITED EDITION.',44,(124,252,0,255),track=13,stroke=2))
g('fuel.png',fuel.resize((640,int(843*640/680)),Image.LANCZOS))
names=['rdv_s','gc_s','pre','lim','rdv_b','gc_b','pre2','lim2','fuel']
# (name, y, start, end)
items=[('rdv_s',235,b(0.3),b(24)),('gc_s',225,b(24),b(46)),('pre',1500,b(10),b(46)),('lim',1585,b(10),b(46)),
       ('rdv_b',420,b(46),b(49.2)),('gc_b',690,b(46.4),b(49.2)),('pre2',1000,b(47),b(49.2)),('lim2',1090,b(47.6),b(49.2)),
       ('fuel',480,b(48.9),99)]
cmd=['ffmpeg','-v','error','-y','-i',W+'base3.mp4']
for n in names: cmd+=['-loop','1','-i',W+n+'.png']
cmd+=['-i',A]
fc="[0:v]null[v0];";prev='v0'
for k,(n,y,s,e) in enumerate(items):
    i=names.index(n)+1
    fc+=f"[{i}:v]format=rgba,fade=in:st={s}:d=0.25:alpha=1[o{k}];[{prev}][o{k}]overlay=x='(W-w)/2':y={y}:enable='between(t,{s},{e})':eval=init[v{k+1}];"
    prev=f'v{k+1}'
t0=67.03;D=52*T
fc+=f"[{prev}]fade=in:st=0:d=0.2,fade=out:st={D-0.8:.3f}:d=0.8[vout];[{len(names)+1}:a]asplit=2[x][y];[x]atrim={t0}:{t0+28*T:.4f},asetpts=PTS-STARTPTS,afade=out:st={28*T-0.008:.4f}:d=0.008[a1];[y]atrim={t0+12*T:.4f}:{t0+36*T:.4f},asetpts=PTS-STARTPTS,afade=in:st=0:d=0.008[a2];[a1][a2]concat=n=2:v=0:a=1,afade=in:st=0:d=0.1,afade=out:st={D-1.2:.3f}:d=1.2[aout]"

cmd+=['-filter_complex',fc,'-map','[vout]','-map','[aout]','-t',str(52*T),'-r','30','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',W+'story4.mp4']
subprocess.run(cmd,check=True)
