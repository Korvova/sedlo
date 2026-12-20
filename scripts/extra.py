# runs inside solve2: one-unknown (Z) fits for edges and slots, using the solved cameras
def zfit(v,X,Y,p):
    z0=820.; f=lambda q: proj(*cam[v],np.array([[X,Y,q]]))[0]-np.array(p)
    for _ in range(6): a=f(z0); d=(f(z0+.01)-a)/.01; z0-=(a@d)/(d@d)
    return z0,float(np.linalg.norm(f(z0)))
def outline(n,off):
    P=np.array(json.load(open(f'{S}/contours/{n}.json'))['points']); xs=np.arange(P[:,0].min()+.5,P[:,0].max(),1.)
    return [(x+off,np.abs(P[np.abs(P[:,0]-x)<.8,1]).max()) for x in xs]
E=[q for q in outline('head_1G',0) if q[0]<100]+[q for q in outline('mid_1E',M) if 100<=q[0]<T]+outline('seat_1E',T)
edges={'crease 6A':(0,[(1042,841.5),(1150,834),(1237,829),(1350,825),(1500,819),(1650,812),(1750,800),(1800,785),(1850,757),(1900,700),(1925,640),(1935,550)]),
 'lower  6A':(0,[(1042,873),(1173,861.5),(1300,853),(1500,847),(1600,845),(1700,838),(1800,817),(1850,795),(1900,760),(1935,720)]),
 'crease 1A':(1,[(1023,742),(1100,727),(1200,716),(1300,710),(1400,699),(1475,675),(1530,630),(1565,560)]),
 'lower  1A':(1,[(1023,747.6),(1100,737),(1200,727),(1300,723),(1400,713),(1475,690),(1530,655),(1574,610)])}
ED={}
print('== near side edges: X, |Y|, Z, miss px')
for n,(v,pts) in edges.items():
    o=[]
    for p in pts:
        c=[(zfit(v,X,-Y,p),X,Y) for X,Y in E]; (z1,r1),X,Y=min(c,key=lambda q:q[0][1]); o.append((X,Y,z1,r1))
    ED[n]=o; print(n,' | '.join(f'{X:.0f} {Y:.0f} {z1:.1f} ({r1:.1f})' for X,Y,z1,r1 in o))
print('== head side step (X=42.7, |Y|=88.7), Fig 1A: crease/lower', [tuple(np.round(zfit(1,42.7,-88.7,p),1)) for p in ((826,801),(840.6,831.6))])
print('== which slot is drawn in Fig 1A: candidates by |Y|, (Z, miss px) at front and rear end')
for nm,f,r in (('upper',(762.4,555.6),(828.6,589.8)),('lower',(764,576),(839,613))):
    for Y,xf,xr in ((5.9,67.7,94.1),(16,66.3,94.1),(24.9,62.9,94.1),(32.9,57.7,94.1)):
        print(f'  {nm} |Y|={Y:4.1f}', np.round(zfit(1,xf,-Y,f),1), np.round(zfit(1,xr,-Y,r),1))
json.dump(ED,open(S+'/edges.json','w'))
