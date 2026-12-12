import pickle,math,sys,os,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection,LineCollection
from matplotlib.path import Path
from matplotlib import font_manager as fm, patheffects as pe, colors as mc
for f in fm.findSystemFonts('/usr/share/fonts/opentype/inter'): fm.fontManager.addfont(f)
plt.rcParams['font.family']='Inter'
lines,LY,polys,PL,texts,TL,ARCS=pickle.load(open('out/geom.pkl.lay','rb'))
T=pickle.load(open('out/cap_t.pkl','rb')); S=pickle.load(open('out/cap_s.pkl','rb'))
DY=17.5; WH=2.85; EXP=9.0; ZS=WH+0.15+EXP
F=[]; E=[]   # F: (pts3 array, col, a, tag) ; E: (pts3 array, col, w, a, tag)
CUR=[None]
def face(p,c,a,tag=None): F.append((np.array(p,float),c,a,tag or CUR[0]))
def edge(p,c,w=1.0,a=0.9,tag=None): E.append((np.array(p,float),c,w,a,tag or CUR[0]))
def prism(poly,z0,z1,col,fa=0.10,sa=0.05,ea=0.8,ew=0.8,vert=True,tag=None):
    poly=[tuple(p) for p in poly]
    if len(poly)>2 and poly[0]==poly[-1]: poly=poly[:-1]
    n=len(poly)
    if z1-z0>0.05:
        for i in range(n):
            a,b=poly[i],poly[(i+1)%n]; face([(a[0],a[1],z0),(b[0],b[1],z0),(b[0],b[1],z1),(a[0],a[1],z1)],col,sa,tag)
    face([(x,y,z1) for x,y in poly],col,fa,tag); edge([(x,y,z1) for x,y in poly+[poly[0]]],col,ew,ea,tag)
    if vert and n<=8 and z1-z0>0.05:
        for x,y in poly: edge([(x,y,z0),(x,y,z1)],col,ew*0.8,ea*0.6,tag)
HUE={'soc':'#3fe9ff','bed':'#b98bff','wet':'#46ffc1','out':'#ffc65c','gar':'#6f9bff'}
def kind(n):
    if n in('Quarto','Suíte 1','Suíte 2','Suíte 3','Closet'): return 'bed'
    if n.startswith('Banho') or n in('Lavabo','Área de Serviço','Depósito'): return 'wet'
    if n in('Varanda','Sacada'): return 'out'
    if n in('Garagem','Entrada'): return 'gar'
    return 'soc'
WALL='#a8f7ff'
def floorgrid(poly,z,col,step=0.6,a=0.10):
    xs=[p[0] for p in poly]; ys=[p[1] for p in poly]; pth=Path(poly)
    for x in np.arange(min(xs)+step/2,max(xs),step):
        tt=np.linspace(min(ys),max(ys),60); m=pth.contains_points(np.c_[np.full(60,x),tt])
        if m.any(): edge([(x,tt[m][0],z),(x,tt[m][-1],z)],col,0.5,a)
    for y in np.arange(min(ys)+step/2,max(ys),step):
        tt=np.linspace(min(xs),max(xs),60); m=pth.contains_points(np.c_[tt,np.full(60,y)])
        if m.any(): edge([(tt[m][0],y,z),(tt[m][-1],y,z)],col,0.5,a)
ROOMPOLY={}
# ---- térreo
LOT=[(-51.34,98.79),(-22.35,97.98),(-22.49,84.82),(-51.57,84.94)]
CUR[0]='lot'
face([(x,y,-0.02) for x,y in LOT],'#1d6b8a',0.10); floorgrid(LOT,-0.02,'#2b7f9e',1.0,0.18)
for a,b in [(LOT[1],LOT[0]),(LOT[0],LOT[3]),(LOT[3],LOT[2])]:
    face([(a[0],a[1],0),(b[0],b[1],0),(b[0],b[1],1.9),(a[0],a[1],1.9)],'#4fb6d6',0.05); edge([(a[0],a[1],1.9),(b[0],b[1],1.9)],'#4fb6d6',1.0,0.55)
for n,poly in T['rooms'].items():
    CUR[0]='T:'+n; ROOMPOLY['T:'+n]=(poly,0.0)
    c=HUE[kind(n)]; face([(x,y,0.01) for x,y in poly],c,0.16); edge([(x,y,0.01) for x,y in poly+[poly[0]]],c,1.0,0.7); floorgrid(poly,0.012,c,0.6,0.16)
CUR[0]='wall'
for (p,l) in zip(lines,LY):
    if l in('Parede','PAREDE_CONTORNO') and -47.6<p[0][0]<-28.2 and 86.6<p[0][1]<98.4 and -47.6<p[1][0]<-28.2:
        (x0,y0),(x1,y1)=p[0],p[1]
        if math.hypot(x1-x0,y1-y0)<0.05: continue
        face([(x0,y0,0),(x1,y1,0),(x1,y1,WH),(x0,y0,WH)],WALL,0.07); edge([(x0,y0,WH),(x1,y1,WH)],WALL,1.1,0.85)
    if l in('Vidro','Esquadrias') and -47.6<p[0][0]<-28.2 and 86.6<p[0][1]<98.4:
        (x0,y0),(x1,y1)=p[0],p[1]
        if math.hypot(x1-x0,y1-y0)>0.4: face([(x0,y0,0.05),(x1,y1,0.05),(x1,y1,2.3),(x0,y0,2.3)],'#7ee8ff',0.035)
CUR[0]='Piscina'
deck=[(-51.57,85.0),(-47.1,85.0),(-47.1,92.0),(-51.45,92.0)]; ROOMPOLY['Piscina']=(deck,0.0)
face([(x,y,0.0) for x,y in deck],'#ffc65c',0.08)
pool=[(-50.7,86.3),(-48.2,86.3),(-48.2,90.3),(-50.7,90.3)]
face([(x,y,-0.5) for x,y in pool],'#00d5ff',0.45)
for x,y in pool: edge([(x,y,0),(x,y,-0.5)],'#5ff6ff',1,0.8)
edge([(x,y,0) for x,y in pool+[pool[0]]],'#5ff6ff',1.6,1); edge([(x,y,-0.5) for x,y in pool+[pool[0]]],'#5ff6ff',0.8,0.6)
for k in range(12):
    yy=86.5+k*0.32; xs=np.linspace(-50.6,-48.3,24); edge([(x,yy+0.06*math.sin(x*6+k),-0.45) for x in xs],'#bffcff',0.6,0.35)
t=np.linspace(0,2*math.pi,48)
for rr,zz,a in [(0.98,0.45,0.9),(0.85,0.45,0.6),(0.68,0.0,0.7)]: edge([(-50.25+rr*math.cos(u),86.2+rr*math.sin(u),zz) for u in t],'#5ff6ff',1.3,a)
face([(-50.25+0.68*math.cos(u),86.2+0.68*math.sin(u),0.05) for u in t],'#00d5ff',0.4)
for yy in (87.0,88.95): prism([(-47.95,yy),(-47.33,yy),(-47.33,yy+1.75),(-47.95,yy+1.75)],0,0.35,'#ffc65c',0.12,0.05,0.8,0.8)
CUR[0]='Pergolado'
ty=lambda x:98.79-(x+51.34)*0.02794
pg=[(-51.45,92.0),(-47.1,92.0),(-47.1,ty(-47.1)),(-51.37,ty(-51.37))]; ROOMPOLY['Pergolado']=(pg,0.0)
face([(x,y,0.05) for x,y in pg],'#ff9d5c',0.10)
for k in np.arange(92.15,98.6,0.25): edge([(-51.4,k,0.05),(-47.15,k,0.05)],'#ff9d5c',0.4,0.22)
PH=2.7
for x in (-51.0,-47.35):
    for y in (92.25,95.3,98.3): prism([(x-0.1,y-0.1),(x+0.1,y-0.1),(x+0.1,y+0.1),(x-0.1,y+0.1)],0,PH,'#ffb070',0.2,0.15,0.9,0.9)
    edge([(x,91.9,PH),(x,98.6,PH)],'#ffb070',2.0,0.95)
for y in np.arange(92.2,98.6,0.55): edge([(-51.35,y,PH+0.12),(-47.15,y,PH+0.12)],'#ffb070',1.3,0.8)
fl=[(-51.37,ty(-51.37)),(-49.4,ty(-49.4)),(-49.4,ty(-49.4)-0.6),(-50.75,ty(-50.75)-0.6),(-50.75,96.6),(-51.39,96.6)]
prism(fl,0,0.6,'#46ffc1',0.12,0.06,0.9,1.0)
R=np.random.default_rng(3)
def spiky(x,y,z,hh,c,n=14):
    for a in np.linspace(0,2*math.pi,n,endpoint=False):
        L=R.uniform(0.3,0.6); edge([(x,y,z),(x+L*math.cos(a),y+L*math.sin(a),z+hh*R.uniform(0.6,1))],c,0.9,0.8)
    edge([(x,y,0),(x,y,z)],c,1.2,0.8)
for x,y in [(-51.0,98.15),(-50.05,98.25),(-51.05,97.2)]: spiky(x,y,1.3,0.9,'#7dffb2')
CUR[0]='lot'
def wiresphere(x,y,z,rx,rz,c,a=0.55):
    t=np.linspace(0,2*math.pi,28)
    for k in np.linspace(-0.8,0.8,5): rr=rx*math.sqrt(1-k*k); edge([(x+rr*math.cos(u),y+rr*math.sin(u),z+k*rz) for u in t],c,0.7,a)
    for ang in np.linspace(0,math.pi,4,endpoint=False): edge([(x+rx*math.sin(u)*math.cos(ang),y+rx*math.sin(u)*math.sin(ang),z+rz*math.cos(u)) for u in t],c,0.6,a*0.8)
for x,y,rr,palm in T['trees']:
    if rr<0.3: continue
    h=2.2+rr*1.2; edge([(x,y,0),(x,y,h-rr*0.6)],'#7dffb2',1.4,0.8)
    if palm: spiky(x,y,h,0.5,'#7dffb2',18)
    else: wiresphere(x,y,h,rr,rr*0.8,'#5dffa0',0.5)
CUR[0]='T:Escada'
rise=(WH+0.15)/16
for k in range(8):
    y0=88.15+k*0.28; prism([(-32.3,y0),(-31.1,y0),(-31.1,y0+0.28),(-32.3,y0+0.28)],0,(k+1)*rise,'#3fe9ff',0.18,0.08,0.9,0.8)
prism([(-33.62,90.39),(-31.1,90.39),(-31.1,90.39-0.28),(-33.62,90.39-0.28)],0,8*rise+0.01,'#3fe9ff',0.18,0.08,0.9,0.8)
def furn(D,z0,roomsd,skipbox,pre,dy=0.0):
    for name,poly,h in D['furn']:
        poly=poly-np.array([0,dy]); c=poly.mean(0)
        if skipbox and skipbox[0]<c[0]<skipbox[1] and skipbox[2]<c[1]<skipbox[3] and name=='rect': continue
        col='#d8fbff'; CUR[0]='furn'
        for n,rp in roomsd.items():
            if Path(rp).contains_point(c): col=HUE[kind(n)]; CUR[0]=pre+n; break
        if name in('shrub','plantpot','flowerbush'): col='#5dffa0'
        if name=='car': col='#8fb4ff'
        prism([tuple(p) for p in poly],z0,z0+h,col,0.08,0.035,0.7,0.65,vert=len(poly)<=6)
furn(T,0.0,T['rooms'],(-33.7,-31.0,87.0,90.45),'T:')
# ---- superior
Sr={n:[(x,y-DY) for x,y in p] for n,p in S['rooms'].items()}
CUR[0]='slab'
slab=[(-47.1,92.0),(-45.1,92.0),(-43.3,87.17),(-31.0,87.17),(-31.0,88.1),(-28.5,88.1),(-28.5,96.05),(-47.1,96.05)]
face([(x,y,ZS-0.2) for x,y in slab],'#3fe9ff',0.05); edge([(x,y,ZS-0.2) for x,y in slab+[slab[0]]],'#3fe9ff',0.8,0.5)
for n,poly in Sr.items():
    CUR[0]='S:'+n; ROOMPOLY['S:'+n]=(poly,ZS)
    c=HUE[kind(n)]; face([(x,y,ZS) for x,y in poly],c,0.17); edge([(x,y,ZS) for x,y in poly+[poly[0]]],c,1.0,0.75); floorgrid(poly,ZS+0.01,c,0.6,0.16)
CUR[0]='S:Vazio'
vz=[(-37.83,87.17),(-33.21,87.17),(-33.21,90.93),(-37.83,90.93)]; ROOMPOLY['S:Vazio']=(vz,ZS)
edge([(x,y,ZS) for x,y in vz+[vz[0]]],'#ff5ce1',1.2,0.9)
for k in np.linspace(0,1,9): edge([(-37.83+k*4.62,87.17,ZS),(-37.83+k*4.62,90.93,ZS)],'#ff5ce1',0.5,0.25)
CUR[0]='wallS'
for (pp,c),l in zip(polys,PL):
    if l=='Parede' and -48<pp[0][0]<-27 and 103<pp[0][1]<115:
        prism([(x,y-DY) for x,y in pp],ZS,ZS+WH,WALL,0.10,0.06,0.85,0.9)
furn(S,ZS,Sr,(-33.25,-31.1,87.1,90.6),'S:',DY)
CUR[0]='S:Escada'
for k in range(9):
    y0=87.25+k*0.345; prism([(-33.18,y0),(-31.2,y0),(-31.2,y0+0.31),(-33.18,y0+0.31)],ZS-0.03,ZS,'#3fe9ff',0.1,0.05,0.6,0.6)
CUR[0]='guide'
for x,y in [(-47.1,92.0),(-47.1,96.05),(-28.5,96.05),(-28.5,88.1),(-31.0,87.17),(-43.3,87.17)]:
    edge([(x,y,WH+0.1),(x,y,ZS-0.2)],'#3fe9ff',0.8,0.35)
C0=np.array([-38.5,91.5,ZS/2])
FP=[f[0] for f in F]; EP=[e[0] for e in E]
FTAG=np.array([f[3] for f in F],object); ETAG=np.array([e[4] for e in E],object)
FC=np.array([mc.to_rgba(f[1]) for f in F]); FA=np.array([f[2] for f in F])
EC=np.array([mc.to_rgba(e[1]) for e in E]); EA=np.array([e[3] for e in E]); EW=np.array([e[2] for e in E])
def proj(pts,phi,el):
    f=np.array([math.cos(phi),math.sin(phi)]); r=np.array([math.sin(phi),-math.cos(phi)])
    q=pts[:,:2]-C0[:2]; z=pts[:,2]-C0[2]
    return np.c_[q@r,(q@f)*math.sin(el)+z*math.cos(el)], q@f
BG=None
def view(phi,el,focus,k,half0,yoff,kmax,W,H):
    half=half0; cu,cv=0.0,-0.5
    if focus:
        pts=np.vstack([np.c_[np.array(ROOMPOLY[t][0]),np.full(len(ROOMPOLY[t][0]),ROOMPOLY[t][1]+1.2)] for t in focus])
        pp,_=proj(pts,phi,el); fu,fv=pp.mean(0)
        cu=cu+(fu-cu)*k; cv=cv+(fv-cv)*k; half=half*(1-kmax*k)
    cv=cv+yoff*half/half0
    return cu,cv,half,half*H/W
def screenpt(phi_deg,focus,k,half0,yoff,kmax=0.5,el_deg=30,W=1080,H=1920):
    phi=math.radians(phi_deg); el=math.radians(el_deg)
    cu,cv,half,hv=view(phi,el,focus,k,half0,yoff,kmax,W,H)
    pts=np.vstack([np.c_[np.array(ROOMPOLY[t][0]),np.full(len(ROOMPOLY[t][0]),ROOMPOLY[t][1]+0.05)] for t in focus])
    pp,_=proj(pts,phi,el); u,v=pp.mean(0)
    return (u-(cu-half))/(2*half)*W, H-(v-(cv-hv))/(2*hv)*H
def render(fn,phi_deg,el_deg=30,focus=(),k=0.0,scan=None,label=None,W=1080,H=1920,yoff=0.0,half0=17.0,kmax=0.5):
    global BG
    phi=math.radians(phi_deg); el=math.radians(el_deg)
    fig=plt.figure(figsize=(W/100,H/100),dpi=100); ax=fig.add_axes([0,0,1,1]); ax.axis('off')
    # view: full model ~ 30 m wide; zoom towards focus
    cu,cv,half,hv=view(phi,el,focus,k,half0,yoff,kmax,W,H)
    ax.set_xlim(cu-half,cu+half); ax.set_ylim(cv-hv,cv+hv)
    yy,xx=np.mgrid[0:1:200j,0:1:200j]; rad=np.hypot(xx-0.5,(yy-0.42)*0.8)
    bg=np.dstack([0.01+0.05*(1-rad),0.04+0.12*(1-rad),0.08+0.2*(1-rad)]).clip(0,1)
    ax.imshow(bg,extent=(cu-half,cu+half,cv-hv,cv+hv),origin='lower',zorder=0,aspect='auto')
    # projector rings
    bp,_=proj(np.array([[-38.5,91.5,-2.5]]),phi,el); bx,by=bp[0]
    tt=np.linspace(0,2*math.pi,160)
    for i,rr in enumerate(np.linspace(4,20,7)): ax.plot(bx+rr*np.cos(tt),by+rr*np.sin(tt)*math.sin(el),color='#3fe9ff',lw=1.0,alpha=0.22-0.02*i,zorder=0.5)
    foc=set(focus)
    fm_=np.array([t in foc for t in FTAG]) if foc else np.zeros(len(F),bool)
    em_=np.array([t in foc for t in ETAG]) if foc else np.zeros(len(E),bool)
    fa=FA.copy(); ea=EA.copy()
    if foc: fa=np.where(fm_,np.minimum(fa*2.6,0.6),fa*0.45); ea=np.where(em_,np.minimum(ea*1.5,1),ea*0.35)
    p2=[]; dep=[]
    for p in FP:
        a,d=proj(p,phi,el); p2.append(a); dep.append(d.mean()-0.001*p[:,2].mean())
    o=np.argsort(-np.array(dep))
    fcol=FC.copy(); fcol[:,3]=fa
    ax.add_collection(PolyCollection([p2[i] for i in o],facecolors=fcol[o],edgecolors='none',zorder=2))
    segs=[proj(p,phi,el)[0] for p in EP]
    for w,a in [(9,0.05),(4.5,0.10),(1.0,1.0)]:
        c=EC.copy(); c[:,3]=np.minimum(1,ea*a*(1.6 if w>1.5 else 1))
        ax.add_collection(LineCollection(segs,colors=c,linewidths=EW*w*1.1,zorder=3,capstyle='round'))
    if foc:
        for t in focus:
            poly,z0=ROOMPOLY[t]; poly=list(poly)+[poly[0]]
            zz=z0+(scan if scan is not None else 0.5)*WH
            pp,_=proj(np.array([(x,y,zz) for x,y in poly]),phi,el)
            for w,a in [(14,0.08),(6,0.2),(2,1)]: ax.plot(pp[:,0],pp[:,1],color='white',lw=w,alpha=a,zorder=4,solid_capstyle='round')
            for x,y in poly[:-1]:
                q,_=proj(np.array([(x,y,z0),(x,y,z0+WH)]),phi,el); ax.plot(q[:,0],q[:,1],color='white',lw=1.2,alpha=0.5,zorder=4)
    if label:
        t=focus[0]; poly,z0=ROOMPOLY[t]; c=np.array(poly).mean(0)
        a,_=proj(np.array([(c[0],c[1],z0+0.05),(c[0],c[1],z0+WH+1.6)]),phi,el)
        ax.plot(a[:,0],a[:,1],color='white',lw=1.5,alpha=0.9,zorder=5); ax.plot(*a[0],'o',color='white',ms=7,zorder=5)
        ax.text(a[1,0],a[1,1]+0.15,label,color='white',fontsize=30,weight='bold',ha='center',va='bottom',zorder=6,path_effects=[pe.withStroke(linewidth=8,foreground='#04283c')])
    fig.savefig(fn,facecolor='#020814'); plt.close(fig)
if __name__=='__main__':
    render('out/hs_test.png',float(sys.argv[1]) if len(sys.argv)>1 else 40,focus=tuple(sys.argv[2:]),k=0.6,scan=0.4,label=(sys.argv[2].split(':')[-1].upper() if len(sys.argv)>2 else None))
