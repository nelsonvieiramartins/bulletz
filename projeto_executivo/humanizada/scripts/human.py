import pickle,sys,math,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,Rectangle,Circle,Ellipse,FancyBboxPatch,PathPatch
from matplotlib.collections import LineCollection,PatchCollection
from matplotlib import font_manager as fm
from matplotlib.path import Path
for f in fm.findSystemFonts('/usr/share/fonts/opentype/inter'): fm.fontManager.addfont(f)
plt.rcParams['font.family']='Inter'
lines,LY,polys,PL,texts,TL,ARCS=pickle.load(open('out/geom.pkl.lay','rb'))
R=np.random.default_rng(7)
WALLC='#3b3632'
def clipped(ax,artist,poly): artist.set_clip_path(poly); ax.add_artist(artist) if not isinstance(artist,LineCollection) else ax.add_collection(artist)
def floor(ax,pts,base,grid,gc,ang=0,z=1):
    pg=Polygon(pts,closed=True,fc=base,ec='none',zorder=z); ax.add_patch(pg)
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    if grid:
        x0,x1,y0,y1=min(xs)-3,max(xs)+3,min(ys)-3,max(ys)+3
        segs=[[(x,y0),(x,y1)] for x in np.arange(x0,x1,grid)]+[[(x0,y),(x1,y)] for y in np.arange(y0,y1,grid)]
        lc=LineCollection(segs,colors=gc,linewidths=0.5,zorder=z+0.1); lc.set_clip_path(pg); ax.add_collection(lc)
        # subtle tile shading
        cells=[]; 
        for x in np.arange(x0,x1,grid):
            for y in np.arange(y0,y1,grid):
                if R.random()<0.35: cells.append(Rectangle((x,y),grid,grid))
        pc=PatchCollection(cells,fc='white',alpha=0.10,ec='none',zorder=z+0.05); pc.set_clip_path(pg); ax.add_collection(pc)
    return pg
def wood(ax,pts,base='#c79a6b',plank=0.14,vertical=False,z=1):
    pg=Polygon(pts,closed=True,fc=base,ec='none',zorder=z); ax.add_patch(pg)
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys); segs=[]
    if vertical:
        for x in np.arange(x0,x1,plank):
            segs.append([(x,y0),(x,y1)])
            yy=y0+R.random()*1.2
            while yy<y1: segs.append([(x,yy),(x+plank,yy)]); yy+=0.9+R.random()*0.9
    else:
        for y in np.arange(y0,y1,plank):
            segs.append([(x0,y),(x1,y)])
            xx=x0+R.random()*1.2
            while xx<x1: segs.append([(xx,y),(xx,y+plank)]); xx+=0.9+R.random()*0.9
    lc=LineCollection(segs,colors='#9c7248',linewidths=0.45,zorder=z+0.1); lc.set_clip_path(pg); ax.add_collection(lc)
    stripes=[Rectangle((x0,y),x1-x0,plank) for y in np.arange(y0,y1,plank) if R.random()<0.4] if not vertical else [Rectangle((x,y0),plank,y1-y0) for x in np.arange(x0,x1,plank) if R.random()<0.4]
    pc=PatchCollection(stripes,fc='#ffffff',alpha=0.08,ec='none',zorder=z+0.05); pc.set_clip_path(pg); ax.add_collection(pc)
def grass(ax,pts,z=0.5):
    pg=Polygon(pts,closed=True,fc='#9cc27a',ec='none',zorder=z); ax.add_patch(pg)
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    n=int((max(xs)-min(xs))*(max(ys)-min(ys))*60)
    X=R.uniform(min(xs),max(xs),n); Y=R.uniform(min(ys),max(ys),n)
    C=R.choice(['#86b062','#a9cd88','#7aa858','#b4d494'],n)
    sc=ax.scatter(X,Y,s=R.uniform(0.6,3,n),c=C,marker='o',lw=0,zorder=z+0.05); sc.set_clip_path(pg)
    return pg
def pebbles(ax,pts,z=1):
    pg=Polygon(pts,closed=True,fc='#d9cfc2',ec='none',zorder=z); ax.add_patch(pg)
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    n=int((max(xs)-min(xs))*(max(ys)-min(ys))*450)
    sc=ax.scatter(R.uniform(min(xs),max(xs),n),R.uniform(min(ys),max(ys),n),s=R.uniform(2,9,n),c=R.choice(['#8c6a54','#f2ede6','#b89a83','#6e5444','#e8e0d4'],n),lw=0.2,edgecolors='#00000033',zorder=z+0.1); sc.set_clip_path(pg)
def portuguesa(ax,pts,z=0.8):
    pg=Polygon(pts,closed=True,fc='#dccbb0',ec='none',zorder=z); ax.add_patch(pg)
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    cells=[]
    for x in np.arange(min(xs),max(xs),0.09):
        for y in np.arange(min(ys),max(ys),0.09):
            cells.append(Rectangle((x+R.normal(0,0.01),y+R.normal(0,0.01)),0.075,0.075,angle=R.normal(0,12)))
    pc=PatchCollection(cells,fc=R.choice(['#e3d3b8','#d1bc9c','#eadcc4','#c9b292'],len(cells)),ec='#b49c7c',lw=0.15,zorder=z+0.1); pc.set_clip_path(pg); ax.add_collection(pc)
def tree(ax,x,y,r,col='#5f8f45',z=8,palm=False):
    ax.add_patch(Circle((x+r*0.25,y-r*0.25),r,fc='black',alpha=0.18,ec='none',zorder=z-0.1))
    if palm:
        ax.add_patch(Circle((x,y),r*0.95,fc='#6f9a4c',ec='none',alpha=0.55,zorder=z))
        for k in range(11):
            a=k/11*2*math.pi+R.normal(0,0.1); L=r*R.uniform(0.85,1.05)
            t=np.linspace(0,1,12); px=x+np.cos(a)*L*t; py=y+np.sin(a)*L*t
            ax.plot(px,py,color='#3f6e2c',lw=2.2,zorder=z+0.1,solid_capstyle='round')
            for tt in t[2::2]:
                for s in (-1,1):
                    bx=x+np.cos(a)*L*tt; by=y+np.sin(a)*L*tt
                    ax.plot([bx,bx+np.cos(a+s*1.0)*r*0.28*(1-tt*0.6)],[by,by+np.sin(a+s*1.0)*r*0.28*(1-tt*0.6)],color='#4d8236',lw=1.1,zorder=z+0.1)
        ax.add_patch(Circle((x,y),r*0.08,fc='#6b4f2f',zorder=z+0.2))
        return
    for k in range(9):
        a=R.uniform(0,2*math.pi); d=R.uniform(0,r*0.45)
        ax.add_patch(Circle((x+math.cos(a)*d,y+math.sin(a)*d),r*R.uniform(0.45,0.7),fc=col,ec='#3d6a2c',lw=0.6,alpha=0.85,zorder=z))
    ax.add_patch(Circle((x-r*0.25,y+r*0.25),r*0.35,fc='white',alpha=0.12,ec='none',zorder=z+0.1))
def shrub(ax,x,y,r,col='#6e9e52',flowers=None,z=7):
    tree(ax,x,y,r,col,z)
    if flowers:
        for _ in range(6):
            ax.add_patch(Circle((x+R.normal(0,r*0.4),y+R.normal(0,r*0.4)),r*0.09,fc=flowers,ec='none',zorder=z+0.2))
def plantpot(ax,x,y,r=0.28,z=9):
    ax.add_patch(Circle((x,y),r,fc='#d8d2c8',ec='#8c857a',lw=0.8,zorder=z))
    tree(ax,x,y,r*0.85,'#5b8f3f',z+0.1)
def rect(ax,x,y,w,h,fc,ec='#5c534a',lw=0.8,z=10,r=0.0,**k):
    if r: p=FancyBboxPatch((x+r,y+r),w-2*r,h-2*r,boxstyle=f'round,pad={r}',fc=fc,ec=ec,lw=lw,zorder=z,**k)
    else: p=Rectangle((x,y),w,h,fc=fc,ec=ec,lw=lw,zorder=z,**k)
    ax.add_patch(p); return p
def shadow(ax,x,y,w,h,z=9.5,d=0.06): ax.add_patch(Rectangle((x+d,y-d),w,h,fc='black',alpha=0.15,ec='none',zorder=z))
def bed(ax,x,y,w,l,ang=0,duvet='#f4f1ec',throw='#7d8f74',pillow='#ffffff',z=10):
    # headboard at local top (y+l); ang rotates around (x,y)
    import matplotlib.transforms as mt
    T=mt.Affine2D().rotate_deg_around(x,y,ang)+ax.transData
    def P(p): p.set_transform(T); ax.add_patch(p); return p
    P(Rectangle((x+0.07,y-0.07),w,l,fc='black',alpha=0.15,ec='none',zorder=z-0.5))
    P(FancyBboxPatch((x,y),w,l,boxstyle='round,pad=0,rounding_size=0.06',fc=duvet,ec='#8d857c',lw=0.8,zorder=z))
    P(Rectangle((x,y+l*0.0),w,l*0.28,fc=throw,ec='#5d6b55',lw=0.6,zorder=z+0.1))
    n=2 if w>1.2 else 1
    for i in range(n):
        pw=(w-0.15*(n+1))/n
        P(FancyBboxPatch((x+0.15+i*(pw+0.15),y+l-0.5),pw,0.36,boxstyle='round,pad=0,rounding_size=0.08',fc=pillow,ec='#a8a198',lw=0.6,zorder=z+0.2))
    P(Rectangle((x-0.05,y+l),w+0.1,0.09,fc='#8a6240',ec='#5c3f27',lw=0.6,zorder=z+0.3))
    # fold line
    ax.plot(*zip(*T.transform([(x,y+l*0.62),(x+w,y+l*0.62)]).tolist()),transform=None,color='#cfc8bf',lw=0.6,zorder=z+0.15) if False else None
def chair(ax,x,y,ang,z=11,c='#e8e2d8'):
    import matplotlib.transforms as mt
    T=mt.Affine2D().rotate_deg_around(x,y,ang)+ax.transData
    p=FancyBboxPatch((x-0.22,y-0.22),0.44,0.44,boxstyle='round,pad=0,rounding_size=0.06',fc=c,ec='#6d645a',lw=0.6,zorder=z); p.set_transform(T); ax.add_patch(p)
    q=Rectangle((x-0.22,y+0.16),0.44,0.08,fc='#8a6a4c',ec='#5c4632',lw=0.5,zorder=z+0.1); q.set_transform(T); ax.add_patch(q)
def table_rect(ax,cx,cy,w,h,nchairs_long=3,ends=True,top='#b0835a',z=10.5):
    for i in range(nchairs_long):
        xx=cx-w/2+w*(i+0.5)/nchairs_long
        chair(ax,xx,cy+h/2+0.18,0); chair(ax,xx,cy-h/2-0.18,180)
    if ends: chair(ax,cx-w/2-0.18,cy,90); chair(ax,cx+w/2+0.18,cy,-90)
    shadow(ax,cx-w/2,cy-h/2,w,h,z=z+0.4)
    rect(ax,cx-w/2,cy-h/2,w,h,top,'#6b4a2e',1,z=z+0.5)
    ax.add_patch(Ellipse((cx,cy),w*0.35,h*0.45,fc='#e9e4da',ec='#a59e92',lw=0.5,zorder=z+0.6))
    tree(ax,cx,cy,0.12,'#6a9a4a',z+0.7)
def table_round(ax,cx,cy,r,n=6,top='#cfc4b4',z=10.5):
    for k in range(n):
        a=2*math.pi*k/n; chair(ax,cx+math.cos(a)*(r+0.2),cy+math.sin(a)*(r+0.2),math.degrees(a)-90)
    ax.add_patch(Circle((cx+0.05,cy-0.05),r,fc='black',alpha=0.15,zorder=z+0.4))
    ax.add_patch(Circle((cx,cy),r,fc=top,ec='#6d645a',lw=1,zorder=z+0.5))
    tree(ax,cx,cy,0.1,'#6a9a4a',z+0.6)
def sofa(ax,x,y,w,d,ang=0,c='#cfc6b8',z=10):
    import matplotlib.transforms as mt
    T=mt.Affine2D().rotate_deg_around(x,y,ang)+ax.transData
    def P(p): p.set_transform(T); ax.add_patch(p)
    P(Rectangle((x+0.07,y-0.07),w,d,fc='black',alpha=0.16,zorder=z-0.5))
    P(FancyBboxPatch((x,y),w,d,boxstyle='round,pad=0,rounding_size=0.08',fc=c,ec='#6d645a',lw=0.8,zorder=z))
    P(Rectangle((x,y+d-0.22),w,0.22,fc='#b9ae9e',ec='#6d645a',lw=0.6,zorder=z+0.1))
    P(Rectangle((x,y),0.18,d,fc='#b9ae9e',ec='#6d645a',lw=0.6,zorder=z+0.1)); P(Rectangle((x+w-0.18,y),0.18,d,fc='#b9ae9e',ec='#6d645a',lw=0.6,zorder=z+0.1))
    n=max(2,int(round((w-0.36)/0.75)))
    for i in range(n):
        cw=(w-0.36)/n
        P(FancyBboxPatch((x+0.18+i*cw+0.02,y+0.04),cw-0.04,d-0.3,boxstyle='round,pad=0,rounding_size=0.05',fc=c,ec='#8a8073',lw=0.5,zorder=z+0.2))
    for i in range(2):
        P(FancyBboxPatch((x+0.3+i*(w-1.0),y+d-0.45),0.38,0.2,boxstyle='round,pad=0,rounding_size=0.05',fc=['#7d8f74','#c9a77c'][i],ec='#5d5a50',lw=0.5,zorder=z+0.3))
def armchair(ax,x,y,ang,c='#a7b49a',z=10): sofa(ax,x,y,0.85,0.85,ang,c,z)
def rug(ax,x,y,w,h,c='#d9cdb9',border='#b9a98f',z=9):
    rect(ax,x,y,w,h,c,border,1.2,z=z); rect(ax,x+0.12,y+0.12,w-0.24,h-0.24,'none',border,0.6,z=z+0.01)
def tv(ax,x,y,w,ang=0,z=10.5):
    import matplotlib.transforms as mt
    T=mt.Affine2D().rotate_deg_around(x,y,ang)+ax.transData
    for p in [Rectangle((x,y),w,0.45,fc='#9b7350',ec='#5c4430',lw=0.8,zorder=z),Rectangle((x+w*0.2,y+0.32),w*0.6,0.06,fc='#222',ec='none',zorder=z+0.1)]:
        p.set_transform(T); ax.add_patch(p)
def wardrobe(ax,x,y,w,d,c='#ece6dc',z=10):
    shadow(ax,x,y,w,d); rect(ax,x,y,w,d,c,'#6d645a',0.8,z=z)
    n=max(1,int(round((w if w>d else d)/0.6)))
    for i in range(1,n):
        if w>d: ax.plot([x+w*i/n]*2,[y,y+d],color='#9a9086',lw=0.5,zorder=z+0.1)
        else: ax.plot([x,x+d*0+w],[y+d*i/n]*2,color='#9a9086',lw=0.5,zorder=z+0.1)
    ax.plot([x,x+w],[y,y+d],color='#b8afa4',lw=0.4,zorder=z+0.1); ax.plot([x,x+w],[y+d,y],color='#b8afa4',lw=0.4,zorder=z+0.1)
def counter(ax,x,y,w,d,c='#cdbfa9',z=10):
    shadow(ax,x,y,w,d,d=0.04); rect(ax,x,y,w,d,c,'#6d645a',0.8,z=z)
def car(ax,cx,cy,L=4.5,W=1.8,ang=0,col='#6f7f8f',z=10):
    import matplotlib.transforms as mt
    T=mt.Affine2D().rotate_deg_around(cx,cy,ang)+ax.transData
    def P(p): p.set_transform(T); ax.add_patch(p)
    P(FancyBboxPatch((cx-L/2+0.08,cy-W/2-0.08),L,W,boxstyle='round,pad=0,rounding_size=0.35',fc='black',alpha=0.2,ec='none',zorder=z-0.5))
    P(FancyBboxPatch((cx-L/2,cy-W/2),L,W,boxstyle='round,pad=0,rounding_size=0.35',fc=col,ec='#2f363d',lw=1,zorder=z))
    P(FancyBboxPatch((cx-L*0.18,cy-W*0.38),L*0.42,W*0.76,boxstyle='round,pad=0,rounding_size=0.12',fc='#d7dee4',ec='#2f363d',lw=0.6,zorder=z+0.1))
    P(Rectangle((cx-L*0.12,cy-W*0.36),L*0.3,W*0.72,fc=col,ec='#2f363d',lw=0.5,zorder=z+0.2))
    P(FancyBboxPatch((cx+L*0.26,cy-W*0.4),L*0.12,W*0.8,boxstyle='round,pad=0,rounding_size=0.08',fc='#cfd8df',ec='#2f363d',lw=0.5,zorder=z+0.1))
def label(ax,x,y,name,area=None,size=11,c='#2d2a26',z=30):
    import matplotlib.patheffects as pe
    ef=[pe.withStroke(linewidth=3.2,foreground='white')]
    ax.text(x,y,name.upper(),ha='center',va='bottom' if area else 'center',fontsize=size,weight='bold',color=c,zorder=z,path_effects=ef)
    if area: ax.text(x,y-0.05,area,ha='center',va='top',fontsize=size*0.82,color='#5c564f',zorder=z,path_effects=ef)
def cad(ax,layers,box,lw=0.7,col='#4a443e',z=20):
    x0,x1,y0,y1=box
    sel=[p for p,l in zip(lines,LY) if l in layers and x0<p[0][0]<x1 and y0<p[0][1]<y1]
    ax.add_collection(LineCollection(sel,colors=col,linewidths=lw,zorder=z,capstyle='round'))
    return sel
def dracena(ax,x,y,r=0.7,z=8.5):
    ax.add_patch(Circle((x+0.12,y-0.12),r*0.8,fc='black',alpha=0.15,ec='none',zorder=z-0.1))
    for k in range(5):
        cx,cy=x+R.normal(0,r*0.35),y+R.normal(0,r*0.35)
        for a in np.linspace(0,2*math.pi,14)[:-1]:
            L=r*R.uniform(0.25,0.45)
            ax.plot([cx,cx+math.cos(a)*L],[cy,cy+math.sin(a)*L],color=R.choice(['#8aa04a','#b5a64a','#6f8f3a','#a0503a']),lw=1.0,zorder=z)
def flowerbush(ax,x,y,r=0.55,z=8.6): shrub(ax,x,y,r,'#4f8a3c','#d6457a',z)
def granite(ax,pts,z=1.5,slab=0.8):
    floor(ax,pts,'#ddb878',slab,'#c29a5c',z=z)
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; pg=Polygon(pts,fc='none',ec='none'); ax.add_patch(pg)
    n=int((max(xs)-min(xs))*(max(ys)-min(ys))*300)
    sc=ax.scatter(R.uniform(min(xs),max(xs),n),R.uniform(min(ys),max(ys),n),s=0.5,c=R.choice(['#b08a4f','#f0d9a6','#8f6d3c'],n),lw=0,zorder=z+0.15); sc.set_clip_path(pg)
def exterior_back(ax,DY=0.0,full=True):
    S=lambda pts:[(x,y+DY) for x,y in pts]
    zb=24 if full else 3.4
    # ---- piscina + spa (canto inferior do fundo) com deck de granito amarelo
    granite(ax,S([(-51.57,85.0),(-47.1,85.0),(-47.1,92.0),(-51.45,92.0)]))
    ax.add_patch(Rectangle((-50.95,86.05+DY),3.0,4.5,fc='#d9c9a3',ec='#9c8457',lw=1,zorder=2))
    ax.add_patch(Rectangle((-50.7,86.3+DY),2.5,4.0,fc='#2f7fd0',ec='#2a5f9a',lw=1,zorder=2.1))
    ax.add_patch(Rectangle((-50.6,86.4+DY),2.3,3.8,fc='#4a9be6',ec='none',alpha=0.8,zorder=2.15))
    for k in range(13):
        yy=86.5+k*0.28+DY; xs=np.linspace(-50.55,-48.35,30)
        ax.plot(xs,yy+0.05*np.sin(xs*7+k),color='white',alpha=0.22,lw=1,zorder=2.2)
    sc=(-50.25,86.2+DY)
    ax.add_patch(Circle(sc,0.98,fc='#d9c9a3',ec='#9c8457',lw=1,zorder=2.3))
    ax.add_patch(Circle(sc,0.85,fc='#5b5f6b',ec='#3e414a',lw=0.8,zorder=2.35))
    ax.add_patch(Circle(sc,0.68,fc='#3a8ad8',ec='none',zorder=2.4))
    for a in np.linspace(0,2*math.pi,9)[:-1]: ax.add_patch(Circle((sc[0]+0.5*math.cos(a),sc[1]+0.5*math.sin(a)),0.035,fc='white',zorder=2.5))
    if full:
        for yy in (87.0,88.95):
            rect(ax,-47.95,yy+DY,0.62,1.75,'#efe9df','#8a8073',z=9,r=0.06); rect(ax,-47.95,yy+1.3+DY,0.62,0.45,'#dcd3c5','#8a8073',z=9.1)
    # ---- pergolado alinhado com a casa (face y=92.0 da parede do quarto, encostado na fachada x=-47.1)
    ty=lambda x:98.79-(x+51.34)*0.02794
    wood(ax,S([(-51.45,92.0),(-47.1,92.0),(-47.1,ty(-47.1)),(-51.37,ty(-51.37))]),'#c08a5a',0.2)
    posts=[(x,y) for x in (-51.0,-47.35) for y in (92.25,95.3,98.3)]
    beams=[[(x,91.9),(x,98.6)] for x in (-51.0,-47.35)]+[[(-51.35,y),(-47.15,y)] for y in np.arange(92.2,98.6,0.55)]
    for b in beams: ax.plot([p[0] for p in b],[p[1]+DY for p in b],color='#6b4a2e',lw=5,alpha=0.85,zorder=zb,solid_capstyle='butt')
    for x,y in posts: rect(ax,x-0.1,y-0.1+DY,0.2,0.2,'#5a3d25','#3b2817',z=zb+0.05)
    # ---- floreira em L no canto do muro
    fl=[(-51.37,ty(-51.37)),(-49.4,ty(-49.4)),(-49.4,ty(-49.4)-0.6),(-50.75,ty(-50.75)-0.6),(-50.75,96.6),(-51.39,96.6)]
    ax.add_patch(Polygon(S(fl),closed=True,fc='#7a5a3c',ec='#4a3524',lw=1.2,zorder=8.8))
    inn=[(-51.25,ty(-51.25)-0.12),(-49.52,ty(-49.52)-0.12),(-49.52,ty(-49.52)-0.48),(-50.87,ty(-50.87)-0.48),(-50.87,96.72),(-51.27,96.72)]
    ax.add_patch(Polygon(S(inn),closed=True,fc='#5b4330',ec='none',zorder=8.85))
    dracena(ax,-51.0,98.15+DY,0.55,z=9.2); dracena(ax,-50.05,98.25+DY,0.5,z=9.2)
    flowerbush(ax,-51.05,97.2+DY,0.3,z=9.1); flowerbush(ax,-49.75,98.2+DY,0.28,z=9.1)
    # ---- corredor lateral (piso bege) + canteiro junto ao muro
    floor(ax,S([(-47.1,96.05),(-33.6,96.05),(-33.6,97.15),(-47.1,97.15)]),'#e8cf9e',0.6,'#cdb07c',z=1.5)
    grass(ax,S([(-47.1,97.15),(-33.6,97.15),(-33.6,98.18),(-47.1,98.58)]),z=1.6)
    for x in np.arange(-46.6,-34,1.1): shrub(ax,x+R.normal(0,0.15),97.75+DY,R.uniform(0.4,0.6),'#4f8a3c',None,8.5)
