from PIL import Image, ImageDraw, ImageFont
import subprocess
W='/tmp/claude-0/-home-user-bulletz/da3a21a0-ac7e-5fa9-bef4-a9e14c442e24/scratchpad/w/'
U='/root/.claude/uploads/da3a21a0-ac7e-5fa9-bef4-a9e14c442e24/'
A=U+'79b2f554-AudioTranscriberAI_Red_Devil_Vortex_-_Open_The_Gates_OFFICIAL_VIDEO.mp3'
logo=Image.open('/tmp/claude-0/-home-user-bulletz/da3a21a0-ac7e-5fa9-bef4-a9e14c442e24/images/1.webp').convert('RGBA')
T=0.6665
F='/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf'
def text_img(txt,size,fill,bg=None,pad=(40,18),track=4,stroke=0):
    f=ImageFont.truetype(F,size)
    tmp=Image.new('RGBA',(3000,size*2),(0,0,0,0));d=ImageDraw.Draw(tmp)
    x=0
    for ch in txt:
        d.text((x,size//2),ch,font=f,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0,255));x+=d.textlength(ch,font=f)+track
    bb=tmp.getbbox();t=tmp.crop(bb)
    t=t.resize((int(t.width*0.9),t.height))
    if bg:
        im=Image.new('RGBA',(t.width+pad[0]*2,t.height+pad[1]*2),bg)
        im.alpha_composite(t,(pad[0],pad[1]));return im
    return t
def save(im,n): im.save(W+n)
# watermark: green FUEL MUSIC crop
wm=logo.crop((0,0,680,330)); from PIL import ImageDraw as _D; _D.Draw(wm).rectangle((145,196,545,330),fill=(0,0,0,0)); wm=wm.crop((0,0,680,300)); wm.__class__; wm=wm.resize((560,int(300*560/680)),Image.LANCZOS); save(wm,'wm.png')
save(text_img('PREORDER NOW.',104,(255,255,255,255),bg=(215,10,20,235)),'pre.png')
save(text_img('LIMITED EDITION.',52,(255,255,255,255),track=14,stroke=2),'lim.png')
save(text_img('PREORDER NOW.',96,(255,255,255,255),bg=(215,10,20,240),pad=(50,24)),'pre2.png')
save(text_img('LIMITED EDITION.',64,(124,252,0,255),track=16,stroke=2),'lim2.png')
lg=logo.resize((780,int(843*780/680)),Image.LANCZOS); save(lg,'logo.png')
b=lambda k:round(k*T,3)
ins=[('wm.png',),('pre.png',),('lim.png',),('logo.png',),('pre2.png',),('lim2.png',)]
cmd=['ffmpeg','-v','error','-y','-i',W+'base.mp4']
for n in ['wm','pre','lim','logo','pre2','lim2']: cmd+=['-loop','1','-i',W+n+'.png']
cmd+=['-ss','67.03','-t','24','-i',A]
# overlays: label,input idx,x,y,start,end
fc="[0:v]null[v0];"
items=[(1,'(W-w)/2',205,b(2),b(32),'wm'),
       (2,'(W-w)/2',1468,b(8),b(32),'pre'),
       (3,'(W-w)/2',1610,b(8),b(32),'lim')]
# end card
items+=[(4,'(W-w)/2',230,b(32),b(36),'logo'),(5,'(W-w)/2',1290,b(32.5),b(36),'pre2'),(6,'(W-w)/2',1450,b(33.5),b(36),'lim2')]
prev='v0'
for k,(i,x,y,s,e,nm) in enumerate(items):
    fc+=f"[{i}:v]format=rgba,fade=in:st={s}:d=0.25:alpha=1[o{k}];[{prev}][o{k}]overlay=x={x}:y={y}:enable='between(t,{s},{e if nm not in ('logo','pre2','lim2') else 99})':eval=init[v{k+1}];"
    prev=f'v{k+1}'
fc+=f"[{prev}]fade=in:st=0:d=0.2,fade=out:st=23.2:d=0.8[vout];[7:a]afade=in:st=0:d=0.1,afade=out:st=22.9:d=1.1[aout]"
cmd+=['-filter_complex',fc,'-map','[vout]','-map','[aout]','-t','24','-r','30','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',W+'story.mp4']
subprocess.run(cmd,check=True)
