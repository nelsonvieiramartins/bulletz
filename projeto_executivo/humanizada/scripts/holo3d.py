import pickle,math,sys,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection,LineCollection
from matplotlib.path import Path
from matplotlib import font_manager as fm, patheffects as pe
for f in fm.findSystemFonts('/usr/share/fonts/opentype/inter'): fm.fontManager.addfont(f)
plt.rcParams['font.family']='Inter'
lines,LY,polys,PL,texts,TL,ARCS=pickle.load(open('out/geom.pkl.lay','rb'))
T=pickle.load(open('out/cap_t.pkl','rb')); S=pickle.load(open('out/cap_s.pkl','rb'))
DY=17.5; WH=2.85; EXP=10.5; ZS=WH+0.15+EXP   # superior floor level (exploded)
PHI=math.radians(38); EL=math.radians(30)
f=np.array([math.cos(PHI),math.sin(PHI)]); r=np.array([math.sin(PHI),-math.cos(PHI)])
C0=np.array([-38.0,92.0])
def P(x,y,z):
    q=np.array([x,y])-C0; return (q@r, (q@f)*math.sin(EL)+z*math.cos(EL))
def dep(x,y): return (np.array([x,y])-C0)@f
FACES=[]; EDGES=[]   # face: (depth, pts2d, color, alpha) ; edge: (pts2d, color, width, alpha)
def face(pts3,col,a):
    FACES.append((np.mean([dep(x,y) for x,y,z in pts3])-0.001*np.mean([z for *_,z in pts3]),[P(*p) for p in pts3],col,a))
def edge(pts3,col,w=1.0,a=0.9): EDGES.append(([P(*p) for p in pts3],col,w,a))
def prism(poly,z0,z1,col,fa=0.10,sa=0.05,ea=0.8,ew=0.8,vert=True):
    poly=[tuple(p) for p in poly]
    if len(poly)>2 and poly[0]==poly[-1]: poly=poly[:-1]
    n=len(poly)
    for i in range(n):
        a,b=poly[i],poly[(i+1)%n]
        if z1-z0>0.05: face([(a[0],a[1],z0),(b[0],b[1],z0),(b[0],b[1],z1),(a[0],a[1],z1)],col,sa)
    face([(x,y,z1) for x,y in poly],col,fa)
    edge([(x,y,z1) for x,y in poly+[poly[0]]],col,ew,ea)
    if vert and n<=8 and z1-z0>0.05:
        for x,y in poly: edge([(x,y,z0),(x,y,z1)],col,ew*0.8,ea*0.6)
def inpoly(pt,poly): return Path(poly).contains_point(pt)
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
# ================= TÉRREO =================
LOT=[(-51.34,98.79),(-22.35,97.98),(-22.49,84.82),(-51.57,84.94)]
face([(x,y,-0.02) for x,y in LOT],'#1d6b8a',0.10); floorgrid(LOT,-0.02,'#2b7f9e',1.0,0.18)
for a,b in [(LOT[1],LOT[0]),(LOT[0],LOT[3]),(LOT[3],LOT[2])]:
    face([(a[0],a[1],0),(b[0],b[1],0),(b[0],b[1],1.9),(a[0],a[1],1.9)],'#4fb6d6',0.05); edge([(a[0],a[1],1.9),(b[0],b[1],1.9)],'#4fb6d6',1.0,0.55)
for p in LOT: edge([(p[0],p[1],0),(p[0],p[1],1.9)],'#4fb6d6',0.8,0.45)
for n,poly in T['rooms'].items():
    c=HUE[kind(n)]; face([(x,y,0.01) for x,y in poly],c,0.16); edge([(x,y,0.01) for x,y in poly+[poly[0]]],c,1.0,0.7); floorgrid(poly,0.012,c,0.6,0.16)
# walls (single CAD lines extruded)
for (p,l) in zip(lines,LY):
    if l in('Parede','PAREDE_CONTORNO') and -47.6<p[0][0]<-28.2 and 86.6<p[0][1]<98.4 and -47.6<p[1][0]<-28.2:
        (x0,y0),(x1,y1)=p[0],p[1]
        if math.hypot(x1-x0,y1-y0)<0.05: continue
        face([(x0,y0,0),(x1,y1,0),(x1,y1,WH),(x0,y0,WH)],WALL,0.07); edge([(x0,y0,WH),(x1,y1,WH)],WALL,1.1,0.85)
    if l in('Vidro','Esquadrias') and -47.6<p[0][0]<-28.2 and 86.6<p[0][1]<98.4:
        (x0,y0),(x1,y1)=p[0],p[1]
        if math.hypot(x1-x0,y1-y0)>0.4: face([(x0,y0,0.05),(x1,y1,0.05),(x1,y1,2.3),(x0,y0,2.3)],'#7ee8ff',0.035)
# pool, spa, deck, pergola, planter
face([(x,y,0.0) for x,y in [(-51.57,85.0),(-47.1,85.0),(-47.1,92.0),(-51.45,92.0)]],'#ffc65c',0.08)
pool=[(-50.7,86.3),(-48.2,86.3),(-48.2,90.3),(-50.7,90.3)]
face([(x,y,-0.5) for x,y in pool],'#00d5ff',0.45)
for x,y in pool: edge([(x,y,0),(x,y,-0.5)],'#5ff6ff',1,0.8)
edge([(x,y,0) for x,y in pool+[pool[0]]],'#5ff6ff',1.6,1); edge([(x,y,-0.5) for x,y in pool+[pool[0]]],'#5ff6ff',0.8,0.6)
for k in range(12):
    yy=86.5+k*0.32; xs=np.linspace(-50.6,-48.3,24); edge([(x,yy+0.06*math.sin(x*6+k),-0.45) for x in xs],'#bffcff',0.6,0.35)
t=np.linspace(0,2*math.pi,48)
for rr,zz,a in [(0.98,0.45,0.9),(0.85,0.45,0.6),(0.68,0.0,0.7)]: edge([(-50.25+rr*math.cos(u),86.2+rr*math.sin(u),zz) for u in t],'#5ff6ff',1.3,a)
face([(-50.25+0.68*math.cos(u),86.2+0.68*math.sin(u),0.05) for u in t],'#00d5ff',0.4)
for u in t[::6]: edge([(-50.25+0.98*math.cos(u),86.2+0.98*math.sin(u),0),(-50.25+0.98*math.cos(u),86.2+0.98*math.sin(u),0.45)],'#5ff6ff',0.6,0.4)
for yy in (87.0,88.95): prism([(-47.95,yy),(-47.33,yy),(-47.33,yy+1.75),(-47.95,yy+1.75)],0,0.35,'#ffc65c',0.12,0.05,0.8,0.8)
ty=lambda x:98.79-(x+51.34)*0.02794
face([(x,y,0.05) for x,y in [(-51.45,92.0),(-47.1,92.0),(-47.1,ty(-47.1)),(-51.37,ty(-51.37))]],'#ff9d5c',0.10)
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
def wiresphere(x,y,z,rx,rz,c,a=0.55):
    t=np.linspace(0,2*math.pi,28)
    for k in np.linspace(-0.8,0.8,5): rr=rx*math.sqrt(1-k*k); edge([(x+rr*math.cos(u),y+rr*math.sin(u),z+k*rz) for u in t],c,0.7,a)
    for ang in np.linspace(0,math.pi,4,endpoint=False): edge([(x+rx*math.sin(u)*math.cos(ang),y+rx*math.sin(u)*math.sin(ang),z+rz*math.cos(u)) for u in t],c,0.6,a*0.8)
for x,y,rr,palm in T['trees']:
    if rr<0.3: continue
    h=2.2+rr*1.2; edge([(x,y,0),(x,y,h-rr*0.6)],'#7dffb2',1.4,0.8)
    if palm: spiky(x,y,h,0.5,'#7dffb2',18)
    else: wiresphere(x,y,h,rr,rr*0.8,'#5dffa0',0.5)
# stairs (U) térreo -> superior
rise=(WH+0.15)/16
for k in range(8):
    y0=88.15+k*0.28; prism([(-32.3,y0),(-31.1,y0),(-31.1,y0+0.28),(-32.3,y0+0.28)],0,(k+1)*rise,'#3fe9ff',0.18,0.08,0.9,0.8)
prism([(-33.62,90.39),(-31.1,90.39),(-31.1,90.39-0.28),(-33.62,90.39-0.28)],0,8*rise+0.01,'#3fe9ff',0.18,0.08,0.9,0.8)
def furn(D,z0,roomsd,skipbox,dy=0.0):
    for name,poly,h in D['furn']:
        poly=poly-np.array([0,dy]); c=poly.mean(0)
        if skipbox and skipbox[0]<c[0]<skipbox[1] and skipbox[2]<c[1]<skipbox[3] and name=='rect': continue
        col='#d8fbff'
        for n,rp in roomsd.items():
            if inpoly(c,rp): col=HUE[kind(n)]; break
        if name in('shrub','plantpot','flowerbush'): col='#5dffa0'
        if name=='car': col='#8fb4ff'
        prism([tuple(p) for p in poly],z0,z0+h,col,0.08,0.035,0.7,0.65,vert=len(poly)<=6)
furn(T,0.0,T['rooms'],(-33.7,-31.0,87.0,90.45))
# ================= SUPERIOR (exploded) =================
Sr={n:[(x,y-DY) for x,y in p] for n,p in S['rooms'].items()}
slab=[(-47.1,92.0),(-45.1,92.0),(-43.3,87.17),(-31.0,87.17),(-31.0,88.1),(-28.5,88.1),(-28.5,96.05),(-47.1,96.05)]
face([(x,y,ZS-0.2) for x,y in slab],'#3fe9ff',0.05); edge([(x,y,ZS-0.2) for x,y in slab+[slab[0]]],'#3fe9ff',0.8,0.5)
for n,poly in Sr.items():
    c=HUE[kind(n)]; face([(x,y,ZS) for x,y in poly],c,0.17); edge([(x,y,ZS) for x,y in poly+[poly[0]]],c,1.0,0.75); floorgrid(poly,ZS+0.01,c,0.6,0.16)
vz=[(-37.83,87.17),(-33.21,87.17),(-33.21,90.93),(-37.83,90.93)]
edge([(x,y,ZS) for x,y in vz+[vz[0]]],'#ff5ce1',1.2,0.9)
for k in np.linspace(0,1,9): edge([(-37.83+k*4.62,87.17,ZS),(-37.83+k*4.62,90.93,ZS)],'#ff5ce1',0.5,0.25)
for (pp,c),l in zip(polys,PL):
    if l=='Parede' and -48<pp[0][0]<-27 and 103<pp[0][1]<115:
        prism([(x,y-DY) for x,y in pp],ZS,ZS+WH,WALL,0.10,0.06,0.85,0.9)
furn(S,ZS,Sr,(-33.25,-31.1,87.1,90.6),DY)
for k in range(9):
    y0=87.25+k*0.345; prism([(-33.18,y0),(-31.2,y0),(-31.2,y0+0.31),(-33.18,y0+0.31)],ZS-0.03,ZS,'#3fe9ff',0.1,0.05,0.6,0.6)
# explode guide lines
for x,y in [(-47.1,92.0),(-47.1,96.05),(-28.5,96.05),(-28.5,88.1),(-31.0,87.17),(-43.3,87.17)]:
    EDGES.append(([P(x,y,WH+0.1),P(x,y,ZS-0.2)],'#3fe9ff',0.8,0.35))
# ================= RENDER =================
pts=np.array([p for _,ps,_,_ in FACES for p in ps]+[p for ps,_,_,_ in EDGES for p in ps])
u0,v0=pts.min(0); u1,v1=pts.max(0); pad=2.5
u0-=pad+1.5; u1+=pad+1.5; v0-=pad+1.5; v1+=pad+4.0
Wd=30; Ht=Wd*(v1-v0)/(u1-u0)
fig=plt.figure(figsize=(Wd,Ht),dpi=100); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(u0,u1); ax.set_ylim(v0,v1); ax.axis('off')
# background gradient
yy,xx=np.mgrid[0:1:400j,0:1:400j]; rad=np.hypot(xx-0.5,(yy-0.45)*1.2)
bg=np.dstack([0.01+0.05*(1-rad),0.04+0.13*(1-rad),0.09+0.22*(1-rad)]).clip(0,1)
ax.imshow(bg,extent=(u0,u1,v0,v1),origin='lower',zorder=0,aspect='auto')
# projector base rings under térreo
cx,cy=P(-38.0,92.0,-2.2)
for k,rr in enumerate(np.linspace(4,20,7)):
    t=np.linspace(0,2*math.pi,200); ax.plot(cx+rr*np.cos(t),cy+rr*np.sin(t)*math.sin(EL),color='#3fe9ff',lw=1.0,alpha=0.25-0.02*k,zorder=0.5)
for a in np.linspace(0,2*math.pi,48,endpoint=False):
    ax.plot([cx+4*math.cos(a),cx+20*math.cos(a)],[cy+4*math.sin(a)*math.sin(EL),cy+20*math.sin(a)*math.sin(EL)],color='#3fe9ff',lw=0.4,alpha=0.12,zorder=0.5)
FACES.sort(key=lambda t:-t[0])
pc=PolyCollection([p for _,p,_,_ in FACES],facecolors=[matplotlib.colors.to_rgba(c,a) for _,_,c,a in FACES],edgecolors='none',zorder=2); ax.add_collection(pc)
segs=[np.array(p) for p,_,_,_ in EDGES]
for w,a in [(9,0.05),(4.5,0.10),(1.0,1.0)]:
    ax.add_collection(LineCollection(segs,colors=[matplotlib.colors.to_rgba(c,min(1,al*a*(1.6 if w>1.5 else 1))) for _,c,_,al in EDGES],linewidths=[ww*w for _,_,ww,_ in EDGES],zorder=3,capstyle='round',joinstyle='round'))
# labels
GL=[pe.withStroke(linewidth=6,foreground='#0a3550',alpha=0.8)]
def tag(x,y,z,name,area,c,lift=1.9):
    a=P(x,y,z); b=P(x,y,z+lift)
    ax.plot([a[0],b[0]],[a[1],b[1]],color=c,lw=0.9,alpha=0.8,zorder=6); ax.plot(*a,'o',color=c,ms=4,zorder=6,alpha=0.9)
    ax.text(b[0],b[1]+0.15,name.upper(),color='white',fontsize=13,weight='bold',ha='center',va='bottom',zorder=7,path_effects=GL)
    if area: ax.text(b[0],b[1]+0.05,area,color=c,fontsize=10.5,ha='center',va='top',zorder=7,path_effects=GL)
for n,(lp,a) in T['labels'].items():
    if lp: tag(lp[0],lp[1],0.02,n,a,HUE[kind(n)],3.3)
tag(-38.3,89.6,0.02,'Sala de estar','',HUE['soc'],3.3); tag(-32.4,88.6,1.5,'Escada','6,42 m²',HUE['soc'],1.9)
tag(-49.45,88.3,-0.4,'Piscina','',  '#5ff6ff',3.3); tag(-50.25,86.2,0.45,'Spa','','#5ff6ff',1.8)
tag(-49.2,95.0,PH+0.2,'Pergolado','','#ffb070',0.8); tag(-50.6,97.6,0.6,'Floreira','','#46ffc1',2.2)
for n,(lp,a) in S['labels'].items():
    if lp: tag(lp[0],lp[1]-DY,ZS+0.02,n,a,HUE[kind(n)],3.3)
tag(-35.5,89.0,ZS,'Vazio','pé-direito duplo','#ff5ce1',3.3)
# HUD
def hud(t,x,y,s=13,c='#9ff6ff',**k): ax.text(x,y,t,color=c,fontsize=s,zorder=9,path_effects=GL,**k)
hud('PERSPECTIVA 3D  ·  HOLOGRAMA',u0+1.2,v1-1.3,34,'white',weight='bold',va='top')
hud('RESIDÊNCIA  ·  PLANTA HUMANIZADA  ·  VISTA EXPLODIDA DOS PAVIMENTOS',u0+1.25,v1-3.2,15,'#7fe9ff',va='top')
st,_=P(-28.5,92.0,ZS+WH); hud('PAVIMENTO SUPERIOR  ·  128,15 m²',st+2.5,P(-28.5,92,ZS)[1]+1.0,18,'white',weight='bold')
st2,_=P(-28.5,92.0,0); hud('PAVIMENTO TÉRREO  ·  159,23 m²',st2+7.5,P(-28.5,92,0)[1]-1.2,18,'white',weight='bold')
ly=v0+1.4
for i,(k,lab) in enumerate([('soc','Social'),('bed','Íntimo'),('wet','Molhado / serviço'),('out','Varandas'),('gar','Garagem / acesso')]):
    x=u0+1.3+i*4.6; ax.add_patch(plt.Rectangle((x,ly),0.5,0.5,fc=HUE[k],alpha=0.6,ec=HUE[k],zorder=9)); hud(lab,x+0.8,ly+0.25,13,'white',va='center')
for (x,y,dx,dy) in [(u0+0.4,v0+0.4,1,1),(u1-0.4,v0+0.4,-1,1),(u0+0.4,v1-0.4,1,-1),(u1-0.4,v1-0.4,-1,-1)]:
    ax.plot([x,x+2*dx],[y,y],color='#5ff6ff',lw=2,zorder=9); ax.plot([x,x],[y,y+2*dy],color='#5ff6ff',lw=2,zorder=9)
fig.savefig('out/holo_raw.png',facecolor='#020814'); print('raw',fig.get_size_inches()*100)
