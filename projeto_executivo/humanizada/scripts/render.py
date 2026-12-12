import json,math,re,sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from matplotlib.patches import PathPatch
from matplotlib.transforms import Affine2D
d=json.load(open(sys.argv[1]));O=d['OBJECTS']
H={x['handle'][-1]:x for x in O if 'handle' in x}
def ref(r): return r[-1] if r else None
lines=[];polys=[];texts=[];LY=[];PL=[];TL=[];ARCS=[]
LN={x['handle'][-1]:x['name'] for x in O if x.get('object')=='LAYER'}
CUR=['0']
FP=FontProperties(family='DejaVu Sans')
def M(m,p): x,y=p[0],p[1]; return (m[0]*x+m[1]*y+m[2], m[3]*x+m[4]*y+m[5])
def mul(a,b): # a after b
    return [a[0]*b[0]+a[1]*b[3], a[0]*b[1]+a[1]*b[4], a[0]*b[2]+a[1]*b[5]+a[2],
            a[3]*b[0]+a[4]*b[3], a[3]*b[1]+a[4]*b[4], a[3]*b[2]+a[4]*b[5]+a[5]]
I=[1,0,0,0,1,0]
def arcpts(c,r,a0,a1,n=None):
    while a1<=a0: a1+=2*math.pi
    n=n or max(8,int((a1-a0)/(math.pi/36)))
    return [(c[0]+r*math.cos(a0+(a1-a0)*i/n), c[1]+r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
def bulgeseg(p1,p2,b):
    if abs(b)<1e-9: return [p1,p2]
    dx,dy=p2[0]-p1[0],p2[1]-p1[1]; L=math.hypot(dx,dy)
    if L==0: return [p1]
    k=L*(1-b*b)/(4*b); cx=(p1[0]+p2[0])/2-dy/L*k; cy=(p1[1]+p2[1])/2+dx/L*k
    R=math.hypot(p1[0]-cx,p1[1]-cy); a0=math.atan2(p1[1]-cy,p1[0]-cx); th=4*math.atan(b)
    n=max(4,int(abs(th)/(math.pi/36)))
    return [(cx+R*math.cos(a0+th*i/n), cy+R*math.sin(a0+th*i/n)) for i in range(n+1)]
def clean(t):
    t=str(t).replace('\\P','\n'); t=re.sub(r'\\[A-Za-z][^;\\]*;','',t); t=re.sub(r'[{}]','',t)
    return t.replace('%%%','%').replace('%%c','Ø').replace('%%d','°').replace('%%p','±')
def emit_text(m,pt,h,rot,s,anchor='left'):
    if not s.strip() or not h or h<=0: return
    x,y=M(m,pt); sc=math.hypot(m[0],m[3]); ang=math.atan2(m[3],m[0])+rot
    texts.append((x,y,h*sc,ang,s,anchor))
def walk(ents,m,depth=0,play='0'):
    if depth>8: return
    for e in ents:
        if e is None or e.get('invisible')==1: continue
        t=e.get('entity')
        el=LN.get((e.get('layer') or [0])[-1],'0')
        lay=play if el=='0' else el
        n0,p0,t0=len(lines),len(polys),len(texts)
        if t=='ARC' and 0.5<e['radius']*math.hypot(m[0],m[3])<1.3: ARCS.append((M(m,e['center']),[M(m,q) for q in arcpts(e['center'],e['radius'],e['start_angle'],e['end_angle'],2)],lay))
        if t=='LINE': lines.append([M(m,e['start']),M(m,e['end'])])
        elif t=='LWPOLYLINE':
            p=e.get('points') or []; b=e.get('bulges') or [0]*len(p)
            if len(b)<len(p): b=list(b)+[0]*(len(p)-len(b))
            closed=e.get('flag',0)&512 or e.get('flag',0)&1
            seq=list(range(len(p)-1))+([len(p)-1] if closed and len(p)>2 else [])
            pts=[]
            for i in seq: pts+=bulgeseg(p[i],p[(i+1)%len(p)],b[i])
            if len(p)==1: pts=[p[0]]
            if len(pts)>1: lines.append([M(m,q) for q in pts])
        elif t=='POLYLINE_2D':
            vs=[H.get(ref(v)) for v in (e.get('vertex') or [])]; vs=[v for v in vs if v and 'point' in v]
            closed=e.get('flag',0)&1; pts=[]
            n=len(vs); seq=list(range(n-1))+([n-1] if closed and n>2 else [])
            for i in seq: pts+=bulgeseg(vs[i]['point'],vs[(i+1)%n]['point'],vs[i].get('bulge',0))
            if len(pts)>1: lines.append([M(m,q) for q in pts])
        elif t=='ARC': lines.append([M(m,q) for q in arcpts(e['center'],e['radius'],e['start_angle'],e['end_angle'])])
        elif t=='CIRCLE': lines.append([M(m,q) for q in arcpts(e['center'],e['radius'],0,2*math.pi)])
        elif t=='ELLIPSE':
            c=e['center']; ma=e['sm_axis']; r=e['axis_ratio']; a0,a1=e['start_angle'],e['end_angle']
            while a1<=a0: a1+=2*math.pi
            n=48; pts=[]
            for i in range(n+1):
                a=a0+(a1-a0)*i/n; ca,sa=math.cos(a),math.sin(a)
                pts.append((c[0]+ma[0]*ca-ma[1]*r*sa, c[1]+ma[1]*ca+ma[0]*r*sa))
            lines.append([M(m,q) for q in pts])
        elif t=='SOLID':
            ps=[e['corner1'],e['corner2'],e['corner4'],e['corner3']]; polys.append(([M(m,q) for q in ps],'#222'))
        elif t=='HATCH' and e.get('is_solid_fill'):
            for pa in e.get('paths',[]):
                pp=[q['point'] for q in pa.get('polyline_paths',[]) or []]
                if not pp:
                    for sg in pa.get('segs',[]) or []:
                        if 'first_endpoint' in sg: pp+= [sg['first_endpoint'],sg['second_endpoint']]
                if len(pp)>2: polys.append(([M(m,q) for q in pp],'#d8d8d8'))
        elif t=='SPLINE':
            cp=e.get('fit_pts') or e.get('ctrl_pts') or []
            cp=[q if isinstance(q,list) else [q.get('x',0),q.get('y',0)] for q in cp]
            if len(cp)>1: lines.append([M(m,q) for q in cp])
        elif t=='TEXT' or t=='ATTRIB':
            pt=e['ins_pt']
            if e.get('horiz_alignment',0) or e.get('vert_alignment',0): pt=e.get('alignment_pt',pt)
            ha={0:'left',1:'center',2:'right',4:'center'}.get(e.get('horiz_alignment',0),'center')
            emit_text(m,pt,e.get('height',0.2),e.get('rotation',0),clean(e.get('text_value','')),ha)
        elif t=='MTEXT':
            xd=e.get('x_axis_dir',[1,0]); att=e.get('attachment',1)
            ha={1:'left',2:'center',3:'right'}[(att-1)%3+1]
            emit_text(m,e['ins_pt'],e.get('text_height',0.2),math.atan2(xd[1],xd[0]),clean(e.get('text','')),ha+('|top' if att<=3 else '|mid' if att<=6 else ''))
        elif t=='INSERT' or t=='MINSERT':
            bh=H.get(ref(e['block_header']));
            if not bh: continue
            s=e.get('scale',[1,1,1]); r=e.get('rotation',0); ip=e['ins_pt']; bp=bh.get('base_pt',[0,0])
            c,sn=math.cos(r),math.sin(r)
            loc=[c*s[0],-sn*s[1],ip[0],sn*s[0],c*s[1],ip[1]]
            loc=mul(loc,[1,0,-bp[0],0,1,-bp[1]])
            walk([H.get(ref(x)) for x in (bh.get('entities') or [])],mul(m,loc),depth+1,lay)
            for a in e.get('attribs',[]) or []: walk([H.get(ref(a))],m,depth+1)
        elif t and t.startswith('DIMENSION'):
            pass
        if t and t.startswith('DIMENSION'):
            bh=H.get(ref(e.get('block')))
            if bh: walk([H.get(ref(x)) for x in (bh.get('entities') or [])],m,depth+1,'DIM')
        if t not in ('INSERT','MINSERT') and not (t or '').startswith('DIMENSION'):
            LY.extend([lay]*(len(lines)-n0)); PL.extend([lay]*(len(polys)-p0)); TL.extend([lay]*(len(texts)-t0))
ms=next(x for x in O if x.get('object')=='BLOCK_HEADER' and x.get('name')=='*Model_Space')
walk([H.get(ref(x)) for x in ms['entities']],I)
print(len(lines),len(polys),len(texts))
import pickle; pickle.dump((lines,polys,texts),open(sys.argv[2],'wb'))
assert len(LY)==len(lines),(len(LY),len(lines))
pickle.dump((lines,LY,polys,PL,texts,TL,ARCS),open(sys.argv[2]+'.lay','wb'))
