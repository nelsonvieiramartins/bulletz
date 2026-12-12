exec(open('human.py').read())
X0,X1,Y0,Y1=-52.6,-18.6,100.9,117.5
W=34; fig=plt.figure(figsize=(W,W*(Y1-Y0)/(X1-X0)),dpi=110); ax=fig.add_axes([0,0,1,1])
PPM=W*72/(X1-X0); DY=17.5
S=lambda pts:[(x,y+DY) for x,y in pts]
# entorno (térreo visto de cima, esmaecido)
rect(ax,-19.3,Y0,X1+19.3,Y1-Y0,'#8d8f91','none',z=0.1)
rect(ax,-22.4,Y0,3.1,Y1-Y0,'#d6d2cb','none',z=0.2)
LOT=[(-51.34,98.79),(-22.35,97.98),(-22.49,84.82),(-51.57,84.94)]
grass(ax,S(LOT))
portuguesa(ax,S([(-28.5,90.36),(-22.4,90.36),(-22.35,97.98),(-28.5,98.12)]))
exterior_back(ax,DY,False)
ax.add_patch(Polygon(S([LOT[1],LOT[0],LOT[3],LOT[2]]),closed=False,fill=False,ec='#4d4741',lw=0.16*PPM,zorder=18))
# telhado do térreo (telha colonial)
roof=S([(-47.6,91.5),(-45.4,91.5),(-43.6,86.55),(-29.2,86.55),(-29.2,87.7),(-28.1,87.7),(-28.1,98.0),(-34.0,98.1),(-34.0,96.5),(-47.6,96.5)])
rp=Polygon(roof,fc='#b9876a',ec='#7b5440',lw=1.2,zorder=3); ax.add_patch(rp)
xs=[p[0] for p in roof]; ys=[p[1] for p in roof]
lc=LineCollection([[(min(xs),y),(max(xs),y)] for y in np.arange(min(ys),max(ys),0.22)],colors='#9c6c52',lw=0.7,zorder=3.1); lc.set_clip_path(rp); ax.add_collection(lc)
ax.add_patch(Polygon(roof,fc='white',alpha=0.18,ec='none',zorder=3.2))
for x,y,r,p in [(-26.8,87.4,1.5,True),(-24.0,86.9,1.3,True),(-23.4,89.3,1.0,False),(-50.0,86.4,1.6,False),(-48.0,85.8,1.1,True),(-23.2,97.0,1.1,False),(-36,85.5,0.8,False),(-31,85.5,0.9,False),(-46,85.6,0.9,False)]:
    tree(ax,x,y+DY,r,palm=p)
# laje/beiral do superior
ax.add_patch(Polygon([(x+0.35,y-0.35) for x,y in [(-47.1,109.4),(-45.1,109.4),(-43.3,104.5),(-31.0,104.5),(-31.0,105.6),(-28.5,105.6),(-28.5,111.4),(-28.3,113.65),(-47.1,113.65)]],fc='black',alpha=0.22,ec='none',zorder=3.6))
SOC=('#efe7da',0.9,'#dccfbd'); BED=('#ece5db',0.6,'#d8cfc2'); WET=('#ece4d6',0.6,'#d6cab8')
rooms={
 'Banho 1':([(-46.98,109.55),(-43.8,109.55),(-43.8,113.48),(-46.98,113.48)],WET,'13,31 m²',(-45.1,109.95)),
 'Closet':([(-43.63,109.5),(-41.43,109.5),(-41.43,113.48),(-43.63,113.48)],('#f1eee9',0.6,'#dcd6cc'),'9,23 m²',(-42.53,109.75)),
 'Suíte 2':([(-41.28,109.04),(-37.99,109.04),(-37.99,113.48),(-41.28,113.48)],BED,'14,02 m²',(-39.1,109.75)),
 'Banho 2':([(-37.83,110.23),(-36.38,110.23),(-36.38,113.48),(-37.83,113.48)],WET,'4,71 m²',(-37.4,111.6)),
 'Sala Íntima':([(-36.24,109.48),(-32.19,109.48),(-32.19,113.48),(-36.24,113.48)],SOC,'16,20 m²',(-34.3,112.75)),
 'Circulação':([(-38.92,108.43),(-32.19,108.43),(-32.19,109.48),(-38.92,109.48)],SOC,'7,55 m²',(-35.9,108.95)),
 'Circ2':([(-33.21,108.0),(-32.19,108.0),(-32.19,108.45),(-33.21,108.45)],SOC,None,None),
 'Suíte 1':([(-42.6,104.67),(-37.99,104.67),(-37.99,108.43),(-39.0,108.43),(-39.0,108.89),(-41.43,108.89),(-41.43,109.5),(-42.6,109.5)],BED,'18,90 m²',(-41.3,105.25)),
 'Varanda':([(-45.05,109.48),(-42.74,109.48),(-42.74,104.67),(-43.27,104.67)],('#e2d3bd',0.6,'#c9b79c'),'7,27 m²',(-43.5,106.2)),
 'Suíte 3':([(-32.03,108.45),(-28.64,108.45),(-28.64,113.48),(-30.1,113.48),(-32.03,113.48)],BED,'15,06 m²',(-30.3,109.25)),
 'Sacada':([(-30.09,113.55),(-28.3,113.55),(-28.3,111.86),(-29.42,111.86)],('#e2d3bd',0.6,'#c9b79c'),'2,72 m²',(-28.85,113.0)),
 'Banho 3':([(-31.03,105.74),(-28.64,105.74),(-28.64,108.24),(-31.03,108.24)],WET,'6,00 m²',(-30.1,107.2)),
}
for n,(pts,(c,g,gc),a,lp) in rooms.items(): floor(ax,pts,c,g,gc,z=4)
# vazio (pé-direito duplo)
vz=[(-37.83,104.67),(-33.21,104.67),(-33.21,108.43),(-37.83,108.43)]
floor(ax,[(x-0.1,y-0.1) for x,y in [(-37.83,104.67),(-33.21,104.67),(-33.21,108.43),(-37.83,108.43)]],'#d9d2c6',0.9,'#c6bcae',z=4)
ax.add_patch(Polygon(vz,fc='#ffffff',alpha=0.35,ec='none',zorder=4.3))
rect(ax,-36.3,105.0,2.6,1.8,'#cbbfa9','#a99a82',z=4.4,alpha=0.6); # sala abaixo (sugestão)
# escada
floor(ax,[(-33.21,104.67),(-31.17,104.67),(-31.17,108.0),(-33.21,108.0)],'#efe7da',None,None,z=4)
for k in range(9):
    yy=104.75+k*0.345
    rect(ax,-33.18,yy,1.0,0.31,'#2e2a27','#f2efe9',0.8,z=12); rect(ax,-32.15,yy,0.95,0.31,'#2e2a27','#f2efe9',0.8,z=12)
ax.annotate('',xy=(-32.2,104.9),xytext=(-32.2,107.7),arrowprops=dict(arrowstyle='->',color='#c8a777',lw=1.6),zorder=13)
ax.text(-32.2,107.82,'DESCE',fontsize=7,ha='center',color='#5c564f',weight='bold',zorder=13)
# ---- mobiliário
# suíte 1 (painel ripado amadeirado + papel de parede, fotos)
rect(ax,-38.14,104.8,0.14,3.5,'#8a6240','#5c3f27',z=9.8)
bed(ax,-40.25,107.45,1.93,2.03,-90,throw='#8a9a7b')
for yy in (104.95,107.55): rect(ax,-38.6,yy,0.46,0.42,'#9b7350','#5c4430',z=10.4); ax.add_patch(Circle((-38.37,yy+0.21),0.1,fc='#f4e6c4',ec='#a58a5a',lw=0.6,zorder=10.5))
rug(ax,-41.0,105.2,1.0,2.6,'#e4dacb','#c4b59c',z=9)
armchair(ax,-42.45,107.75,0,'#c9b28f'); 
rect(ax,-41.9,104.72,1.6,0.42,'#9b7350','#5c4430',z=10.4)  # cômoda/TV
# closet (marcenaria branca + tapete, fotos)
wardrobe(ax,-43.6,109.6,0.55,3.85,'#f7f6f3'); wardrobe(ax,-42.0,109.6,0.55,3.85,'#f7f6f3')
rect(ax,-42.95,110.0,0.85,3.0,'#4b4d55','#2f3036',0.8,z=9.5)
# banho 1 (travertino, banheira de hidro, bancada dupla)
rect(ax,-46.95,109.6,1.6,2.45,'#d8c7aa','#9c8a6c',z=9.6)
ax.add_patch(FancyBboxPatch((-46.7,110.0),1.1,1.7,boxstyle='round,pad=0,rounding_size=0.25',fc='#fbfaf7',ec='#8d857c',lw=1,zorder=9.7))
ax.add_patch(FancyBboxPatch((-46.6,110.1),0.9,1.5,boxstyle='round,pad=0,rounding_size=0.2',fc='#bfe3f1',ec='none',alpha=0.7,zorder=9.8))
rect(ax,-46.95,112.3,1.62,1.15,'#e3ddd2','#9a948a',z=9.6); ax.add_patch(Circle((-46.15,112.9),0.12,fc='#bbb',ec='#666',lw=0.6,zorder=9.7))
rect(ax,-44.35,110.55,0.55,2.35,'#d8c7aa','#9c8a6c',z=9.6)
# suíte 2 (cama + escrivaninha + armário de correr)
rect(ax,-41.27,110.2,0.08,2.3,'#e2dccf','#a59e92',z=9.8)
bed(ax,-39.25,110.55,1.6,2.0,90,throw='#c9a77c')
rect(ax,-41.2,110.05,0.45,0.42,'#d8d0c2','#8d857c',z=10.4); rect(ax,-41.2,112.2,0.45,0.42,'#d8d0c2','#8d857c',z=10.4)
wardrobe(ax,-38.62,110.6,0.6,2.8,'#e6dfd2')
rect(ax,-40.6,112.95,1.6,0.5,'#e2dccf','#8d857c',z=10.3); chair(ax,-39.8,112.6,180,c='#5d6b7a')
# sala íntima
rug(ax,-35.3,110.0,2.2,2.7,'#d9cdb9','#b9a98f')
tv(ax,-35.8,110.0,2.6,90)
sofa(ax,-33.15,112.55,2.6,0.92,-90,'#b9b2a6')
rect(ax,-34.6,110.75,0.7,1.1,'#a77c55','#5c4430',z=10.6,r=0.04)
plantpot(ax,-32.55,113.05,0.25)
# suíte 3 (fotos: armário de correr + bancada)
bed(ax,-29.95,110.15,1.6,2.0,90,throw='#a3b5c4')
for yy in (109.7,111.8): rect(ax,-31.98,yy,0.45,0.42,'#e2dccf','#8d857c',z=10.4)
wardrobe(ax,-29.28,108.55,0.6,2.7,'#e6dfd2')
rect(ax,-31.95,112.95,1.6,0.5,'#e2dccf','#8d857c',z=10.3); chair(ax,-31.15,112.6,180,c='#5d6b7a')
# sacada / varanda
chair(ax,-28.95,112.45,0,c='#c9b28f'); chair(ax,-28.55,112.95,-30,c='#c9b28f'); plantpot(ax,-29.7,113.2,0.18)
grass(ax,[(-44.8,108.55),(-42.75,108.55),(-42.75,109.45),(-44.45,109.45)],z=9); 
for x in (-44.1,-43.5,-43.0): shrub(ax,x,109.0,0.3,flowers='#e0566e',z=9.2)
chair(ax,-43.3,107.5,90,c='#c9b28f'); chair(ax,-43.3,106.8,90,c='#c9b28f'); ax.add_patch(Circle((-43.65,107.15),0.22,fc='#a77c55',ec='#5c4430',zorder=11))
# banhos 2/3 bancadas
rect(ax,-36.9,110.3,0.5,1.1,'#d8c7aa','#9c8a6c',z=9.6); rect(ax,-31.0,105.8,0.55,1.5,'#d8c7aa','#9c8a6c',z=9.6)
# ---- paredes e CAD
for (pp,c),l in zip(polys,PL):
    if l=='Parede' and -48<pp[0][0]<-27 and 103<pp[0][1]<115:
        cx=sum(p[0] for p in pp)/len(pp); cy=sum(p[1] for p in pp)/len(pp)
        if cx>-31.0 and cy>110.9: ax.add_patch(Polygon(pp,fc='#d8cdbb',ec='#9c8a6c',lw=0.6,zorder=11))
        else: ax.add_patch(Polygon(pp,fc=WALLC,ec=WALLC,lw=0.5,zorder=19))
cad(ax,['Parede'],(-48,-27,103,115),lw=0.9,col=WALLC,z=19.5)
cad(ax,['Esquadrias','Vidro'],(-48,-27,103,115),lw=0.9,col='#4a443e',z=21)
cad(ax,['Mobiliário','Granito'],(-48,-27,103,115),lw=0.7,col='#5a534c',z=21)
for n,(pts,_,a,lp) in rooms.items():
    if lp: label(ax,lp[0],lp[1],n,a,12)
label(ax,-35.5,108.1,'Vazio',None,12,'#6d645a'); ax.text(-35.5,107.85,'pé-direito duplo sobre a sala',ha='center',va='top',fontsize=9,color='#6d645a',zorder=30)
label(ax,-38,102.0,'Telhado — telha colonial (térreo)',None,10,'#6b4a36')
ax.text(-18.9,112,'RUA DAS TARUMÃS',rotation=90,fontsize=14,weight='bold',color='white',ha='center',va='center',zorder=30)
for i in range(5): rect(ax,-51.5+i,101.6,1,0.18,'#2d2a26' if i%2==0 else 'white','#2d2a26',0.8,z=40)
for i in (0,1,2,5): ax.text(-51.5+i,101.6+0.3,f'{i}',ha='center',fontsize=9,color='#2d2a26',zorder=40)
ax.text(-51.5+5.3,101.6+0.3,'m',fontsize=9,color='#2d2a26',zorder=40)
ax.set_xlim(X0,X1); ax.set_ylim(Y0,Y1); ax.set_aspect('equal'); ax.axis('off')
fig.savefig(sys.argv[1],facecolor='#f7f5f1'); print('ok')
