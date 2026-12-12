import sys,os,math,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=1080,1920,30; BPM=110; B=60/BPM
GREEN=(0x19,0x2A,0x24); GOLD=(0xD5,0xC0,0x9B); BEIGE=(0xF5,0xF0,0xE8)
def hs(focus,label): return ('holo',dict(focus=focus,label=label))
TL=[
 dict(k='JARDINS LISBOA · GOIÂNIA',t='Mais que uma casa.',s='Um estilo de vida.',shots=[('ext_07',6)]),
 dict(k='CASA PARA LOCAÇÃO',t='Pronta para morar',s='Sem fiador  ·  R$ 8.000/mês',shots=[('ext_03',4)]),
 dict(k='CONDOMÍNIO FECHADO',t='Segurança 24h',s='Áreas verdes e lago para pesca esportiva',shots=[('aer_01',6)]),
 dict(k='TOUR 3D DA CASA',t='COUNTER',s='290 m² de área construída',shots=[(('holo',dict(focus=(),label=None,spin=40)),8)]),
 dict(k='TÉRREO',t='Garagem coberta',s='Entrada em pedra portuguesa',shots=[(hs(('T:Garagem','T:Entrada'),'GARAGEM'),3),('int_19',4)]),
 dict(k='TÉRREO',t='Sala ampla e integrada',s='Pé-direito duplo  ·  luz natural',shots=[(hs(('T:Sala','T:Hall','T:Escada'),'SALA'),3),('int_18',4),('int_15',3)]),
 dict(k='TÉRREO',t='Cozinha com armários completos',s=None,shots=[(hs(('T:Cozinha',),'COZINHA'),5)]),
 dict(k='LAZER PRIVATIVO',t='Área gourmet completa',s='Com churrasqueira',shots=[(hs(('T:Varanda',),'ÁREA GOURMET'),5)]),
 dict(k='LAZER PRIVATIVO',t='Piscina privativa',s='Para curtir em família',shots=[(hs(('Piscina',),'PISCINA'),3),('ext_01',4),('ext_11',3)]),
 dict(k='ÁREA EXTERNA',t='Pergolado e jardim',s='Deck e paisagismo',shots=[(hs(('Pergolado',),'PERGOLADO'),3),('ext_04',3),('ext_08',3)]),
 dict(k='PAVIMENTO SUPERIOR',t='3 suítes',s='Com armários e iluminação completa',shots=[(hs(('S:Suíte 1','S:Suíte 2','S:Suíte 3'),'3 SUÍTES'),4),('int_12',3),('int_10',3),('int_17',3)]),
 dict(k='PAVIMENTO SUPERIOR',t='Closet com armários',s=None,shots=[('int_16',3),('int_01',3)]),
 dict(k='PAVIMENTO SUPERIOR',t='Banheira de hidromassagem',s='Banheiros com armários e box',shots=[(hs(('S:Banho 1',),'HIDROMASSAGEM'),3),('int_06',4),('int_04',3),('int_05',3)]),
 dict(k='RESUMO',t='SUMMARY',s=None,shots=[(('holo',dict(focus=(),label=None,spin=60,yoff=-3.0)),8)]),
 dict(k=None,t='END',s=None,shots=[('END',16)]),
]
# flatten
SHOTS=[]; t=0.0
for gi,g in enumerate(TL):
    g['t0']=t
    for si,(src,nb) in enumerate(g['shots']):
        d=nb*B; SHOTS.append(dict(g=gi,src=src,t0=t,d=d,i=len(SHOTS))); t+=d
    g['t1']=t
TOTAL=t
def phi_at(t): return 18+1.0*t
def holo_params(sh,tl,tg):
    p=sh['src'][1]; prog=tl/sh['d']
    e=lambda x:1-(1-min(1,max(0,x)))**3
    return dict(phi_deg=phi_at(tg)+p.get('spin',0)*prog,focus=p['focus'],k=0.62*e(tl/0.9) if p['focus'] else 0.0,
                scan=(tl*0.8)%1.0,label=p['label'],yoff=p.get('yoff',-1.2))
def holo_job(a):
    fn,kw=a
    if os.path.exists(fn): return
    sys.path.insert(0,os.getcwd()); import holoscene; holoscene.render(fn,**kw)
if sys.argv[1]=='holo':
    os.makedirs('out/vf',exist_ok=True); jobs=[]
    for sh in SHOTS:
        if isinstance(sh['src'],tuple):
            n=int(round(sh['d']*FPS))
            for i in range(n): jobs.append((f"out/vf/h{sh['i']:02d}_{i:04d}.png",holo_params(sh,i/FPS,sh['t0']+i/FPS)))
    if len(sys.argv)>2: jobs=jobs[::int(sys.argv[2])]
    from multiprocessing import Pool
    with Pool(4) as pool:
        for k,_ in enumerate(pool.imap_unordered(holo_job,jobs,chunksize=4)):
            if k%100==0: print(k,len(jobs),flush=True)
    print('holo done',TOTAL); sys.exit()
# ================= composition =================
def font(f,size,var):
    ft=ImageFont.truetype(f'fonts/{f}.ttf',size); ft.set_variation_by_name(var); return ft
FK=font('Montserrat',34,'SemiBold'); FT=font('Playfair',96,'Bold'); FS=font('Montserrat',40,'Medium')
def textimg(s,ft,fill,spacing=0,maxw=None):
    # returns RGBA image of (possibly wrapped) text with soft shadow
    words=s.split(' '); lines=[]; cur=''
    for w_ in words:
        tst=(cur+' '+w_).strip()
        if maxw and ft.getlength(tst)+spacing*len(tst)>maxw and cur: lines.append(cur); cur=w_
        else: cur=tst
    lines.append(cur)
    asc,desc=ft.getmetrics(); lh=int((asc+desc)*1.08)
    wd=int(max(ft.getlength(l)+spacing*len(l) for l in lines))+40; ht=lh*len(lines)+30
    im=Image.new('RGBA',(wd,ht),(0,0,0,0)); d=ImageDraw.Draw(im)
    for li,l in enumerate(lines):
        x=20
        if spacing:
            for ch in l: d.text((x,15+li*lh),ch,font=ft,fill=fill); x+=ft.getlength(ch)+spacing
        else: d.text((x,15+li*lh),l,font=ft,fill=fill)
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(8)).point(lambda v:int(v*0.55)))
    out=Image.new('RGBA',im.size,(0,0,0,0)); out.alpha_composite(sh,(0,3)); out.alpha_composite(im)
    return np.asarray(out).astype(np.float32)/255
CACHE={}
def T(s,ft,fill,spacing=0,maxw=None):
    key=(s,id(ft),fill,spacing,maxw)
    if key not in CACHE: CACHE[key]=textimg(s,ft,fill,spacing,maxw)
    return CACHE[key]
def blit(fr,img,x,y,a=1.0):
    if a<=0.003: return
    h,w=img.shape[:2]; x=int(x); y=int(y)
    x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    sub=img[y0-y:y1-y,x0-x:x1-x]; al=sub[...,3:4]*a
    fr[y0:y1,x0:x1]=fr[y0:y1,x0:x1]*(1-al)+sub[...,:3]*al
def ease(x): x=min(1,max(0,x)); return 1-(1-x)**3
PH={}
def photo(name):
    if name not in PH: PH[name]=cv2.cvtColor(cv2.imread(f'photos/{name}.jpg'),cv2.COLOR_BGR2RGB).astype(np.float32)/255
    return PH[name]
def kenburns(img,tl,d,idx):
    h,w=img.shape[:2]; s0=max(W/w,H/h)
    punch=1+0.10*(1-ease(tl/0.45)); drift=1+0.06*(tl/d)
    s=s0*punch*drift
    if w/h>1.2:   # landscape: pan
        p=tl/d; p=p if idx%2==0 else 1-p
        rng=w*s-W; tx=-(0.15*rng+0.7*rng*p); ty=(H-h*s)/2
    else:
        tx=(W-w*s)/2+(18*(1 if idx%2 else -1))*(tl/d); ty=(H-h*s)/2
    M=np.float32([[s,0,tx],[0,s,ty]])
    return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
GRAD=np.zeros((H,1,1),np.float32)
yy=np.arange(H)/H
GRAD[:,0,0]=np.clip((yy-0.36)/0.36,0,1)**1.1*0.92
TOPG=np.clip((0.16-yy)/0.16,0,1)[:,None,None]*0.6
GC=np.array(GREEN,np.float32)/255
def darken(fr):
    fr*= (1-GRAD); fr+=GC*GRAD
    fr*= (1-TOPG); fr+=GC*TOPG*0.3
    return fr
AER=None
def aerial(tl,d):
    global AER
    if AER is None:
        a=photo('aer_01'); bg=cv2.resize(a,(W,int(W*a.shape[0]/a.shape[1])))
        bg=cv2.resize(bg,(int(H*a.shape[1]/a.shape[0]),H)); x=(bg.shape[1]-W)//2; bg=bg[:,x:x+W]
        bg=cv2.GaussianBlur(bg,(0,0),30)*0.55+GC*0.45; AER=(a,bg)
    a,bg=AER; fr=bg.copy()
    s=(1000/a.shape[1])*(1.0+0.08*tl/d)*(1+0.08*(1-ease(tl/0.45)))
    card=cv2.resize(a,(int(a.shape[1]*s),int(a.shape[0]*s)),interpolation=cv2.INTER_CUBIC)
    cw,ch=1000,int(1000*a.shape[0]/a.shape[1])
    y0=(card.shape[0]-ch)//2; x0=(card.shape[1]-cw)//2; card=card[y0:y0+ch,x0:x0+cw]
    X,Y=(W-cw)//2,560
    fr[Y-6:Y+ch+6,X-6:X+cw+6]=np.array(GOLD,np.float32)/255; fr[Y:Y+ch,X:X+cw]=card
    blit(fr,T('VISTA AÉREA DA CASA',font('Montserrat',26,'SemiBold'),(255,255,255),4),X-10,Y+ch+18,ease(tl/0.6))
    return fr
def holoframe(sh,tl):
    n=int(round(sh['d']*FPS)); i=min(n-1,int(tl*FPS))
    im=cv2.cvtColor(cv2.imread(f"out/vf/h{sh['i']:02d}_{i:04d}.png"),cv2.COLOR_BGR2RGB).astype(np.float32)/255
    sm=cv2.resize(im,(W//4,H//4)); br=sm*np.clip((sm.max(2,keepdims=True)-0.35)/0.65,0,1)
    bl=cv2.GaussianBlur(br,(0,0),3)*0.6+cv2.GaussianBlur(br,(0,0),12)*0.5
    im=im+cv2.resize(bl,(W,H))
    im[::3]*=0.86
    return im
def glitch(fr,amt,seed):
    r=np.random.default_rng(seed); o=fr.copy(); s=int(26*amt)
    o[...,0]=np.roll(fr[...,0],s,1); o[...,2]=np.roll(fr[...,2],-s,1)
    for _ in range(int(10*amt)):
        y=r.integers(0,H-80); h=r.integers(10,80); o[y:y+h]=np.roll(o[y:y+h],int(r.integers(-80,80)*amt),1)
    return o
FONT_ITEM=font('Montserrat',44,'SemiBold')
def textblock(fr,g,tg):
    tl=tg-g['t0']; d=g['t1']-g['t0']; out=1-ease((tl-(d-0.25))/0.25) if tl>d-0.25 else 1
    k,t,s=g['k'],g['t'],g['s']
    if t=='SUMMARY':
        y=1080; blit(fr,T('Tudo pronto para morar',font('Playfair',74,'Bold'),(255,255,255),0,1040),40,y,ease(tl/0.35)*out)
        items=['3 suítes','Home office','Piscina privativa','Área gourmet com churrasqueira','Garagem coberta']
        for i,it in enumerate(items):
            a=ease((tl-0.4-i*B*0.9)/0.25)*out; yy=y+120+i*74
            if a>0:
                cv2.circle(fr,(92,yy+48),20,tuple(float(c)/255 for c in GOLD),-1,cv2.LINE_AA)
                cv2.polylines(fr,[np.array([[82,yy+48],[90,yy+56],[103,yy+40]])],False,tuple(float(c)/255 for c in GREEN),4,cv2.LINE_AA)
                blit(fr,T(it,FONT_ITEM,(255,255,255)),126-20*(1-a),yy+12,a)
        return
    if t=='COUNTER':
        v=int(400*ease(tl/1.6)); t=f'{v} m² de terreno'
        tim=textimg(t,FT,(255,255,255),0,960)
    else: tim=T(t,FT,(255,255,255),0,980)
    kim=T(k,FK,GOLD,6) if k else None; sim=T(s,FS,BEIGE,0,980) if s else None
    bottom=1590; y=bottom-(sim.shape[0] if sim is not None else 0)-tim.shape[0]-(kim.shape[0]+6 if kim is not None else 0)
    x=40
    if kim is not None:
        a=ease(tl/0.3)*out; L=int(110*ease(tl/0.4))
        fr[y+2:y+6,x+20:x+20+L]=np.array(GOLD,np.float32)/255*a+fr[y+2:y+6,x+20:x+20+L]*(1-a)
        blit(fr,kim,x-20*(1-ease(tl/0.3)),y+10,a); y+=kim.shape[0]+6
    a=ease((tl-0.08)/0.35)*out; blit(fr,tim,x,y+40*(1-a),a); y+=tim.shape[0]-10
    if sim is not None: a=ease((tl-0.22)/0.35)*out; blit(fr,sim,x,y+30*(1-a),a)
HK=font('Playfair',40,'Bold'); HK2=font('Montserrat',22,'SemiBold'); CHIP=font('Montserrat',24,'Bold')
def header(fr,holo):
    blit(fr,T('JARDINS LISBOA',HK,(255,255,255)),40,120)
    blit(fr,T('GOIÂNIA  ·  GO',HK2,GOLD,4),40,172)
    lab='TOUR 3D' if holo else 'LOCAÇÃO'
    im=T(lab,CHIP,GOLD if holo else GREEN,3); w=im.shape[1]-20
    x1=W-50; x0=x1-w-30; y0,y1=140,196
    if holo: cv2.rectangle(fr,(x0,y0),(x1,y1),tuple(float(c)/255 for c in GOLD),2,cv2.LINE_AA)
    else: cv2.rectangle(fr,(x0,y0),(x1,y1),tuple(float(c)/255 for c in GOLD),-1,cv2.LINE_AA)
    blit(fr,im,x0+5,y0+5)
ENDBG=None
def endcard(tl):
    global ENDBG
    if ENDBG is None:
        p=photo('ext_03'); s=max(W/p.shape[1],H/p.shape[0]); im=cv2.resize(p,(int(p.shape[1]*s)+1,int(p.shape[0]*s)+1))
        x=(im.shape[1]-W)//2; im=im[:H,x:x+W]; ENDBG=cv2.GaussianBlur(im,(0,0),14)*0.3+GC*0.7
    fr=ENDBG.copy()
    def at(b): return ease((tl-b*B)/0.35)
    Y=380
    el=[(0,T('JARDINS LISBOA  |  GOIÂNIA',font('Montserrat',36,'SemiBold'),GOLD,6),Y),
        (1,T('CASA PRONTA PARA MORAR',font('Playfair',76,'Bold'),(255,255,255)),Y+70),
        (2,T('290 m² de construção  |  400 m² de terreno',font('Montserrat',36,'Medium'),BEIGE),Y+210),
        (2.5,T('3 suítes  ·  piscina privativa  ·  área gourmet',font('Montserrat',36,'Medium'),BEIGE),Y+265),
        (4,T('R$ 8.000,00',font('Playfair',150,'Bold'),GOLD),Y+380),
        (4.5,T('/ mês',font('Montserrat',44,'Medium'),(255,255,255)),Y+560),
        (5.5,T('Sem fiador',font('Montserrat',52,'Bold'),(255,255,255)),Y+680),
        (6,T('Opção de caução de 2 aluguéis',font('Montserrat',40,'Medium'),BEIGE),Y+755),
        (6.5,T('(R$ 16.000,00)',font('Montserrat',32,'Medium'),GOLD),Y+810)]
    for b,im,y in el:
        a=at(b); blit(fr,im,(W-im.shape[1])/2,y+30*(1-a),a)
    a=at(8)
    if a>0:
        pulse=1+0.03*math.sin(max(0,tl-8*B)*2*math.pi/(2*B))
        bw,bh=int(720*pulse),int(120*pulse); x0=(W-bw)//2; y0=Y+930
        ov=fr.copy(); cv2.rectangle(ov,(x0,y0),(x0+bw,y0+bh),tuple(float(c)/255 for c in GOLD),-1,cv2.LINE_AA)
        fr[:]=fr*(1-a)+ov*a
        im=T('AGENDE SUA VISITA',font('Montserrat',48,'Bold'),GREEN,4); blit(fr,im,(W-im.shape[1])/2,y0+(bh-im.shape[0])/2,a)
    fade=min(1,(TOTAL-SHOTS[-1]['t0']-tl)/0.6) if tl>SHOTS[-1]['d']-0.6 else 1
    return fr*max(0,fade)
def frame(n):
    tg=n/FPS; sh=next(s for s in SHOTS if s['t0']<=tg<s['t0']+s['d']) if tg<TOTAL else SHOTS[-1]
    tl=tg-sh['t0']; g=TL[sh['g']]; src=sh['src']; holo=isinstance(src,tuple)
    if src=='END': return endcard(tl)
    if holo: fr=holoframe(sh,tl)
    elif src=='aer_01': fr=aerial(tl,sh['d'])
    else: fr=kenburns(photo(src),tl,sh['d'],sh['i'])
    fr=darken(fr) if not holo else fr*(1-GRAD*0.7)+GC*GRAD*0.7*0.6
    header(fr,holo); textblock(fr,g,tg)
    prev=SHOTS[sh['i']-1] if sh['i']>0 else None
    if prev is not None and isinstance(prev['src'],tuple)!=holo and tl<0.17: fr=glitch(fr,1-tl/0.17,n)
    elif sh['i']>0 and tl<0.1: fr=fr+(0.25*(1-tl/0.1))   # flash cut
    if sh['i']==0 and tl<0.4: fr*=ease(tl/0.4)
    return fr
if sys.argv[1]=='still':
    for tg in map(float,sys.argv[2:]):
        cv2.imwrite(f'out/still_{tg:05.1f}.jpg',cv2.cvtColor(np.clip(frame(int(tg*FPS))*255,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR))
    sys.exit()
if sys.argv[1]=='comp':
    out=sys.argv[2]; N=int(TOTAL*FPS)
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-i','out/music.wav','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for n in range(N):
        p.stdin.write(np.clip(frame(n)*255,0,255).astype(np.uint8).tobytes())
        if n%300==0: print(n,N,flush=True)
    p.stdin.close(); p.wait(); print('done',TOTAL)
