import sys,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt,matplotlib.image as mpimg
from matplotlib import font_manager as fm
for f in fm.findSystemFonts('/usr/share/fonts/opentype/inter'): fm.fontManager.addfont(f)
plt.rcParams['font.family']='Inter'
A=mpimg.imread('out/h_terreo.png'); B=mpimg.imread('out/h_sup.png')
h,w=A.shape[:2]; H=w*0.08
fig=plt.figure(figsize=(w/100,(2*h+3*H)/100),dpi=100); fig.patch.set_facecolor('#f7f5f1')
tot=2*h+3*H
def ax_at(y,hh): return fig.add_axes([0,1-(y+hh)/tot,1,hh/tot])
t=ax_at(0,H); t.axis('off'); t.set_xlim(0,1); t.set_ylim(0,1)
t.text(0.03,0.62,'PLANTA BAIXA HUMANIZADA',fontsize=64,weight='bold',color='#2d2a26')
t.text(0.03,0.25,'Habitação unifamiliar · Rua das Tarumãs, Lote 08, Qd. 16 · Jardins Lisboa · Goiânia/GO',fontsize=30,color='#6d645a')
for i,(k,v) in enumerate([('Terreno','391,77 m²'),('Térreo','159,23 m²'),('Superior','128,15 m²'),('Total construída','287,38 m²')]):
    t.text(0.60+i*0.1,0.62,v,fontsize=34,weight='bold',color='#2d2a26'); t.text(0.60+i*0.1,0.3,k,fontsize=22,color='#6d645a')
for y,img,title in ((H,A,'PAVIMENTO TÉRREO'),(2*H+h,B,'PAVIMENTO SUPERIOR')):
    a=ax_at(y,h); a.imshow(img); a.axis('off')
    l=ax_at(y-H*0.05,H*0.55) if False else None
    fig.text(0.03,1-(y+H*0.0)/tot-0.012,title,fontsize=40,weight='bold',color='#8a6240')
fig.text(0.03,1-(2*H+h)/tot+0.035,'',fontsize=1)
fig.text(0.97,0.006,'Base: projeto executivo arquitetônico (2008) · acabamentos e área externa conforme fotos atuais · escala gráfica em metros',fontsize=18,color='#8d857c',ha='right')
fig.savefig(sys.argv[1],facecolor='#f7f5f1')
