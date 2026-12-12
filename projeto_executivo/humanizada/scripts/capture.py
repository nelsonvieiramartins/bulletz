# Runs a plan script with furniture functions wrapped; dumps furniture prisms + rooms + trees
import sys,pickle,numpy as np
src=open(sys.argv[1]).read()
head="exec(open('human.py').read())"
i=src.index(head)+len(head)
G={}
exec(compile(src[:i],'h','exec'),G)
H={'bed':0.6,'chair':0.9,'table_rect':0.76,'table_round':0.76,'sofa':0.85,'armchair':0.85,'tv':1.1,'wardrobe':2.3,
   'counter':0.92,'car':1.5,'rug':0.015,'plantpot':0.75,'rect':0.5,'shrub':0.9,'flowerbush':0.9}
IGN=['exterior_back','label','cad','floor','wood','grass','pebbles','portuguesa','granite','dracena','tree']
REC=[];TREES=[];D=[0]
def wrap(name):
    f=G[name]
    def w(*a,**k):
        ax=a[0]; n0=len(list(ax.patches)); D[0]+=1
        try: r=f(*a,**k)
        finally: D[0]-=1
        if D[0]==0:
            if name=='tree': TREES.append((a[1],a[2],a[3],k.get('palm',False) or (len(a)>6 and a[6])))
            elif name not in IGN: REC.append((name,list(ax.patches)[n0:],k.get('z',a[8] if name=='rect' and len(a)>8 else None)))
        return r
    G[name]=w
for n in list(H)+IGN: wrap(n)
body=src[i:].replace("fig.savefig(sys.argv[1]","(lambda *a,**k:None)(0")
sys.argv=[sys.argv[0],'/dev/null']+sys.argv[2:]
exec(compile(body,'b','exec'),G)
ax=G['ax']; inv=ax.transData.inverted()
out=[]
for name,ps,z in REC:
    ps=[p for p in ps if not (p.get_facecolor()[3]<0.5 and sum(p.get_facecolor()[:3])<0.3)]
    if not ps: continue
    zs=sorted(set(p.get_zorder() for p in ps)); Hh=H[name]
    for p in ps:
        if name=='rect' and p.get_zorder()<8: continue
        lv=zs.index(p.get_zorder()); h=Hh*(0.55+0.45*lv/(len(zs)-1)) if len(zs)>1 else Hh
        for poly in p.get_path().to_polygons(p.get_transform()+inv):
            poly=np.array(poly)
            if len(poly)>24: poly=poly[np.linspace(0,len(poly)-1,24).astype(int)]
            out.append((name,poly,h))
rooms={n:v[0] for n,v in G['rooms'].items()}
labels={n:(v[3],v[2]) for n,v in G['rooms'].items()}
pickle.dump(dict(furn=out,trees=TREES,rooms=rooms,labels=labels),open(sys.argv[2] if len(sys.argv)>2 else 'x','wb'))
