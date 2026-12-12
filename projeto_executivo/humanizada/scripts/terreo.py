exec(open('human.py').read())
X0,X1,Y0,Y1=-52.6,-18.6,83.4,100.0
W=34; fig=plt.figure(figsize=(W,W*(Y1-Y0)/(X1-X0)),dpi=110); ax=fig.add_axes([0,0,1,1])
PPM=W*72/(X1-X0)  # points per meter
ax.set_facecolor('#f7f5f1')
topy=lambda x: 98.79-(x+51.34)*0.02794
LOT=[(-51.34,98.79),(-22.35,97.98),(-22.49,84.82),(-51.57,84.94)]
# street + sidewalk
rect(ax,-19.3,Y0,X1+19.3,Y1-Y0,'#8d8f91','none',z=0.1)
ax.plot([-18.9,-18.9],[Y0,Y1],color='#f2f2f2',lw=2,dashes=(10,8),zorder=0.2)
pg=Polygon([(-22.4,Y0),(-19.3,Y0),(-19.3,Y1),(-22.3,Y1)],fc='#d6d2cb',ec='none',zorder=0.2); ax.add_patch(pg)
lc=LineCollection([[(-22.4,y),(-19.3,y)] for y in np.arange(Y0,Y1,0.5)],colors='#bfb9af',lw=0.5,zorder=0.3); lc.set_clip_path(pg); ax.add_collection(lc)
rect(ax,-19.45,Y0,0.15,Y1-Y0,'#bdb8b0','#8a857c',z=0.4)
tree(ax,-20.9,85.1,1.1)
grass(ax,LOT)
# ---- exterior pavements
floor(ax,[(-47.2,92.0),(-45.08,92.0),(-43.29,87.04),(-47.2,87.04)],'#e4ddd0',0.5,'#cfc6b6')  # calcada lateral varanda
portuguesa(ax,[(-28.5,92.6),(-22.4,92.6),(-22.35,97.98),(-28.5,98.12)])
portuguesa(ax,[(-28.5,90.36),(-22.4,90.36),(-22.4,92.6),(-28.5,92.6)])
# canteiro curvo (foto)
t=np.linspace(0,1,40)
bed_pts=[(-28.4+3.2*tt,90.36-0.05-1.3*math.sin(math.pi*tt)*0.9) for tt in t]
grass(ax,[(-28.5,86.0),(-22.45,86.0),(-22.45,90.31)]+bed_pts[::-1])
ax.plot(*zip(*bed_pts),color='#2c2622',lw=2.5,zorder=1.5)
exterior_back(ax)
# ---- rooms (floors)
floor(ax,[(-47.15,91.95),(-45.1,91.95),(-43.3,87.0),(-31.0,87.0),(-31.0,88.1),(-29.65,88.1),(-29.65,90.32),(-28.5,90.32),(-28.5,98.12),(-33.6,98.15),(-33.6,96.05),(-47.15,96.05)],'#efe7da',None,None,z=2.9)
SOC=('#efe7da',0.9,'#dccfbd'); BED=('#ece6dd',0.6,'#d8cfc2'); WET=('#eee9e2',0.6,'#d9d1c5'); GAR=('#e7d8bf',0.6,'#cdb994')
rooms={
 'Depósito':([(-47,94.4),(-44.5,94.4),(-44.5,96.0),(-47,96.0)],WET,'3,92 m²',(-45.75,95.4)),
 'Quarto':([(-47,92.0),(-44.5,92.0),(-44.5,94.25),(-47,94.25)],BED,'5,14 m²',(-45.2,93.35)),
 'Circulação':([(-44.45,92.0),(-43.58,92.0),(-43.58,96.0),(-44.45,96.0)],WET,None,None),
 'Banho':([(-43.58,92.4),(-42.1,92.4),(-42.1,96.0),(-43.58,96.0)],WET,'4,88 m²',(-42.85,94.15)),
 'Cozinha':([(-42.0,92.2),(-38.0,92.2),(-38.0,96.0),(-42.0,96.0)],SOC,'15,00 m²',(-40.15,94.6)),
 'Área de Serviço':([(-37.85,94.25),(-33.73,94.25),(-33.73,96.0),(-37.85,96.0)],WET,'7,79 m²',(-36.4,95.2)),
 'Sala':([(-38.9,87.04),(-33.7,87.04),(-33.7,94.07),(-37.95,94.07),(-37.95,92.2),(-38.9,92.2)],SOC,None,None),
 'Hall':([(-33.7,90.4),(-30.1,90.4),(-30.1,92.6),(-33.7,92.6)],SOC,'8,12 m²',(-31.9,91.6)),
 'Escada':([(-33.7,87.04),(-31.05,87.04),(-31.05,90.4),(-33.7,90.4)],SOC,None,None),
 'Lavabo':([(-31.0,88.15),(-29.7,88.15),(-29.7,90.36),(-31.0,90.36)],WET,'2,70 m²',(-30.55,89.0)),
 'Garagem':([(-33.57,92.76),(-28.5,92.76),(-28.5,98.12),(-33.57,topy(-33.57))],GAR,'26,09 m²',(-29.9,93.35)),
 'Entrada':([(-30.02,90.36),(-28.5,90.36),(-28.5,92.76),(-30.02,92.76)],GAR,'3,71 m²',(-29.25,91.25)),
 'Varanda':([(-45.08,92.05),(-38.9,92.05),(-38.9,87.04),(-43.29,87.04)],('#e2d3bd',0.6,'#c9b79c'),'26,27 m²',(-40.6,88.0)),
}
for n,(pts,(c,g,gc),a,lp) in rooms.items(): floor(ax,pts,c,g,gc,z=3)
pebbles(ax,[(-33.65,87.1),(-31.1,87.1),(-31.1,88.05),(-33.65,88.05)],z=3.5)
# ---- furniture
# garagem
car(ax,-31.05,96.75,4.5,1.85,0,'#7d8894'); car(ax,-31.05,94.3,4.4,1.8,0,'#e6e3dd')
# sala de estar
rug(ax,-38.2,87.75,3.3,2.6)
tv(ax,-37.6,87.1,2.4); 
sofa(ax,-37.8,89.95,2.9,0.95,0); sofa(ax,-34.75,90.15,2.2,0.9,-90,'#cfc6b8')
rect(ax,-37.1,88.65,1.2,0.75,'#a77c55','#5c4430',z=10.6,r=0.05); tree(ax,-36.5,89.0,0.12,'#6a9a4a',10.8)
plantpot(ax,-38.45,87.45,0.25); plantpot(ax,-34.2,90.9,0.3)
# jantar
table_rect(ax,-35.9,92.45,2.2,1.0,3,True)
counter(ax,-37.3,93.6,2.6,0.42,'#9b7350')
# cozinha (granito + marcenaria)
counter(ax,-41.95,95.4,3.75,0.6,'#cdbfa9'); counter(ax,-41.95,92.95,0.6,2.45,'#cdbfa9')
rect(ax,-41.88,93.9,0.5,0.6,'#3b3b3b','#111',z=10.5); 
for dx,dy in ((0.13,0.13),(0.37,0.13),(0.13,0.4),(0.37,0.4)): ax.add_patch(Circle((-41.88+dx,93.9+dy),0.08,fc='none',ec='#888',lw=0.8,zorder=10.6))
rect(ax,-41.9,92.28,0.75,0.62,'#d7dbde','#59606a',z=10.5); ax.text(-41.52,92.59,'GEL.',fontsize=6,ha='center',va='center',zorder=10.6,color='#59606a')
counter(ax,-40.56,92.25,0.8,1.47,'#cdbfa9')
for k in range(3): chair(ax,-39.55,92.55+k*0.42,-90,c='#7f6a58')
# area de servico
for k,(t_,c_) in enumerate((('MLR','#e9edf0'),('SEC','#e9edf0'))): rect(ax,-37.75+k*0.65,95.35,0.6,0.6,c_,'#59606a',z=10.5); ax.add_patch(Circle((-37.45+k*0.65,95.65),0.2,fc='#cfd8df',ec='#59606a',lw=0.6,zorder=10.6))
counter(ax,-36.4,95.4,1.4,0.55,'#cdbfa9')
# varanda gourmet
table_round(ax,-41.3,89.6,0.6,6)
sofa(ax,-44.0,87.25,2.2,0.85,0,'#e7dfd1'); rect(ax,-43.3,88.3,0.9,0.55,'#a77c55','#5c4430',z=10.6,r=0.04)
armchair(ax,-40.2,87.2,0,'#c9b28f'); armchair(ax,-39.2,87.2,0,'#c9b28f')
plantpot(ax,-39.25,91.65,0.3); plantpot(ax,-44.6,91.6,0.3)
# quarto
bed(ax,-46.95,92.1,0.9,1.95,0,throw='#a3b5c4'); wardrobe(ax,-46.3,93.65,1.6,0.55)
rect(ax,-45.95,92.05,0.45,0.4,'#b08c68','#6b4a2e',z=10.4)
# deposito prateleiras
for yy in (95.55,): rect(ax,-46.95,yy,2.3,0.4,'#d4cdc2','#6d645a',z=10)
# hall / entrada
rect(ax,-33.6,92.05,1.3,0.4,'#9b7350','#5c4430',z=10.5); plantpot(ax,-31.0,92.25,0.22)
plantpot(ax,-28.8,92.35,0.28); plantpot(ax,-28.8,90.8,0.28)
# jardim / paisagismo
for (x,y,r,p) in [(-26.8,87.4,1.5,True),(-24.0,86.9,1.3,True),(-23.4,89.3,1.0,False),(-27.6,85.4,0.9,False),(-25.4,85.3,0.8,False),
                  (-50.0,86.4,1.6,False),(-48.0,85.8,1.1,True),(-46.0,85.6,0.9,False),(-36.0,85.5,0.8,False),(-31.0,85.5,0.9,False),
                  (-23.2,97.0,1.1,False),]:
    tree(ax,x,y,r,palm=p)
for (x,y,f) in [(-29.2,86.4,'#e0566e'),(-28.2,89.1,'#f2c14e'),(-22.9,91.5,None),(-25.3,89.6,'#e0566e'),(-33.0,85.4,None),(-38.5,85.5,'#f2c14e'),(-42.5,85.6,None)]:
    shrub(ax,x,y,0.45,flowers=f)
# ---- walls / CAD
lwW=0.16*PPM
cad(ax,['Parede','PAREDE_CONTORNO'],(X0,X1,Y0,Y1),lw=lwW,col=WALLC,z=19)
manual=[[(-38.9,87.04),(-33.4,87.04)],[(-29.7,88.15),(-29.7,90.36)]]
ax.add_collection(LineCollection(manual,colors='#7fb3cf',linewidths=0.06*PPM,zorder=19))
cad(ax,['Esquadrias','Vidro'],(X0,X1,Y0,Y1),lw=0.9,col='#4a443e',z=21)
cad(ax,['Mobiliário','Granito','0'],(X0,X1,Y0,Y1),lw=0.7,col='#5a534c',z=21)
for k in range(8):
    yy=88.15+k*0.28
    rect(ax,-32.3,yy,1.2,0.24,'#2e2a27','#f2efe9',0.8,z=12,alpha=0.92)
    rect(ax,-33.62,yy+0.14,1.2,0.24,'#2e2a27','#f2efe9',0.8,z=12,alpha=0.92)
rect(ax,-33.62,90.42-0.1,2.52,0.12,'#bfc3c6','#7c8186',0.6,z=12.2)
ax.annotate('',xy=(-31.7,90.3),xytext=(-31.7,88.2),arrowprops=dict(arrowstyle='->',color='#c8a777',lw=1.5),zorder=13)
ax.text(-31.7,87.95,'SOBE',fontsize=7,ha='center',color='#5c564f',zorder=13,weight='bold')
ax.add_patch(Polygon([LOT[1],LOT[0],LOT[3],LOT[2]],closed=False,fill=False,ec='#4d4741',lw=0.16*PPM,zorder=18,joinstyle='miter'))
ax.plot([-22.35,-22.49],[97.98,84.82],color='#4d4741',lw=1.2,dashes=(8,5),zorder=18)
# janelas/portas em branco sobre paredes
# ---- labels
for n,(pts,_,a,lp) in rooms.items():
    if lp: label(ax,lp[0],lp[1],n,a,12)
label(ax,-35.7,89.35,'Sala de Estar','27,39 m²',13); label(ax,-36.0,93.65,'Jantar','8,38 m²',11)
label(ax,-32.4,87.55,'Escada','6,42 m²',10); label(ax,-49.45,95.3,'Piscina',None,12,'#0b3a5e'); label(ax,-50.25,98.45,'Spa',None,9,'#0b3a5e'); label(ax,-49.3,92.2,'Deck granito',None,9,'#6b4a1e')
label(ax,-25.5,95.2,'Acesso de veículos',None,11); label(ax,-38.5,96.6,'Corredor lateral',None,10,'#6d645a'); label(ax,-44.6,97.3,'Pergolado',None,11,'#5c3f27')
label(ax,-34,85.8,'Jardim',None,11,'#3e6b2c'); label(ax,-20.9,92,'Passeio',None,10,'#6d645a')
ax.text(-18.9,96,'RUA DAS TARUMÃS',rotation=90,fontsize=14,weight='bold',color='white',ha='center',va='center',zorder=30)
for i in range(5): rect(ax,-51.5+i,84.1,1,0.18,'#2d2a26' if i%2==0 else 'white','#2d2a26',0.8,z=40)
for i in (0,1,2,5): ax.text(-51.5+i,84.1+0.3,f'{i}',ha='center',fontsize=9,color='#2d2a26',zorder=40)
ax.text(-51.5+5.3,84.1+0.3,'m',fontsize=9,color='#2d2a26',zorder=40)
ax.set_xlim(X0,X1); ax.set_ylim(Y0,Y1); ax.set_aspect('equal'); ax.axis('off')
fig.savefig(sys.argv[1],facecolor='#f7f5f1'); print('ok')
