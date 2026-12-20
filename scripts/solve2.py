import sys, json, numpy as np
S=sys.argv[1]; M,T=75.5,155.8                      # X offsets of part 107 and part 103 in the assembly
# id: (X, |Y|, {view: {side: (u,v)}})   side n=near(-Y) f=far(+Y) c=centre
L={}
def add(i,X,Y,**v):
    L[i]=(X,Y,[(k.split('_')[0],k.split('_')[1],p) for k,p in v.items()])
tk=lambda i,x,y,a,b,**f: add(i,T+x,y,A_n=a,B_n=b,**f)
tk2=lambda i,x,y,**f: add(i,T+x,y,**f)
tk('dot1',24.2,62.5,(1238,822),(1073,719)); tk('dot9',60.7,76.2,(1369,819),(1169.5,708))
tk('t6o',76.6,82.4,(1424,810.5),(1207,700)); tk('t6i',76.6,72.2,(1398,786),(1191,677))
tk('t5o',102.1,100.4,(1536,808.5),(1286.5,697)); tk('t5i',102.1,89.8,(1509,786),(1270.6,674))
tk('t4o',127.3,114,(1649,804),(1367.5,691.5),B_f=(1000.5,516.5)); tk('t4i',127.3,103.5,(1623,781),(1350,672),B_f=(1016.4,516.5))
tk('t3o',152.7,131.6,(1749,787),(1441,677),B_f=(1034,481.7)); tk('t3i',152.7,121.6,(1721,767),(1422.5,658),B_f=(1049,481.7))
tk('t2o',178.4,133,(1825,743.5),(1496,639.5),B_f=(1074,441)); tk('t2i',178.4,122.6,(1798.5,729),(1479,623),B_f=(1094,441))
tk2('slit1A',199,42.3,B_n=(1391.7,505),B_f=(1262,442.7)); tk2('slit6A',199,42.3,A_n=(1584,649),A_f=(1366,622))
tk2('slR1A',234,42.3,B_n=(1452.6,434.4),B_f=(1320.8,372)); tk2('slR6A',234,42.3,A_n=(1717,541),A_f=(1504,512))
tk2('cor1A',234,127,B_n=(1589.7,500),B_f=(1196.7,315)); tk2('cor6A',234,127,A_n=(1949,547),A_f=(1294,457))
tk('grvF',90.2,45.8,(1364,725.5),(1176.6,622),A_f=(1128,696.5),B_f=(1042.4,549.6))
tk('grvR',191.9,82.3,(1722,655.5),(1436.6,549.6),A_f=(1302.5,600.5),B_f=(1187,429.7))
add('cF',T+98.6,0,A_c=(1266,703),B_c=(1127,577)); add('cR',T+177.9,0,A_c=(1479,638),B_c=(1284,502))
add('scC',T+79,0,A_c=(1216,710),B_c=(1085.6,589)); tk('scS',59.2,25.5,(1232,723),(1082.6,617),A_f=(1104,706),B_f=(1011.7,584.5))
add('m20_6A',M+20,53.3,A_n=(984,714)); add('m20_1A',M+20,53.3,B_n=(876,681.4)); add('m73',M+73.3,39,A_n=(1091,741)); add('m12',M+12.3,68.5,B_n=(888,743.5))
add('slF_1A',62.4,49.7,B_n=(858,635)); add('slR_1A',102,37.8,B_n=(928,638))
add('s33F',57.7,32.9,A_n=(826.5,542.5)); add('s33R',94.1,32.9,A_n=(930.5,625)); add('boss',41,66,A_n=(887,702))
add('flF_6A',0,143.5,A_n=(1072,1221)); add('flF_1A',0,143.5,B_n=(901,1105)); add('flR_6A',42.7,133.5,A_n=(1167,1202)); add('flR_1A',42.7,133.5,B_n=(967,1074.5))
dots=[(59.2,7.4),(58.1,14.5),(55.7,21.5),(52.5,28.2),(48.8,34.2),(44.4,39.4),(39.9,44.9),(34.7,49.8),(29.5,54.2),(24.3,58.9),(19.1,63.5),(14.7,68.3),(10.2,73.5),(6.9,78.7),(5,85),(3.5,91),(3.5,96.9)]
dA=[(765,502),(782,511),(794,522),(803,537),(810,553),(813,570.5),(813.5,587),(813,603),(811.5,619),(810,636),(809,652),(810,670),(812,685.5),(815,702),(825,728),(836,769),(854,813.5)]
dB=[(698,525),(709,530),(724.6,538.4),(733,547),(740,559.7),(743.5,574),(745,589),(746,604.6),(744,620),(741.7,634.8),(737.6,650),(733.5,666),(731,682),(730.5,697.4),(732,713),(735,736)]
for i,((x,y),p) in enumerate(zip(dots,dA)): add(f'd{i+1:02d}',x,y,A_n=p)
add('d00',60,0,A_c=(745,497))
def rot(w):
    t=np.linalg.norm(w)+1e-12; k=w/t; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def look(az,el):                                   # camera in front, near side (-X,-Y), above
    d=np.array([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),-np.sin(el)]); r=np.cross(d,[0,0,1]); r/=np.linalg.norm(r); return np.array([r,np.cross(d,r),d])
def build(shift):
    D={k:(a,b,list(o)) for k,(a,b,o) in L.items()}
    if shift is not None:
        for j,p in enumerate(dB):
            i=j+1+shift
            if 6<=i<=14: D[f'd{i:02d}'][2].append(('B','n',p))
    ids=list(D); rows=[]
    for n,k in enumerate(ids):
        for v,s,p in D[k][2]: rows.append((n,'AB'.index(v),D[k][0],{'n':-1,'f':1,'c':0}[s]*D[k][1],p[0],p[1]))
    return ids,np.array(rows,float)
C0=np.array([200.,0,0])
def proj(c,R0,P):
    Q=(P-C0)@(rot(c[:3])@R0).T; s=np.exp(c[3])/(1+c[6]*1e-3*Q[:,2]); return np.c_[s*Q[:,0]+c[4]*100,s*Q[:,1]+c[5]*100]
def solve(shift,persp,az,el):
    ids,O=build(shift); n=len(ids); I=O[:,0].astype(int); V=O[:,1].astype(int); R0=[look(az,el),look(az+.1,el+.1)]
    th=np.r_[np.tile([0,0,0,np.log(2.6),13,7,0],2),np.zeros(n)]; free=np.ones(th.size,bool)
    if not persp: free[[6,13]]=False
    def res(t):
        P=np.c_[O[:,2],O[:,3],t[14:][I]*10]; E=np.zeros((len(O),2))
        for v in (0,1): m=V==v; E[m]=proj(t[7*v:7*v+7],R0[v],P[m])-O[m,4:6]
        return E
    def vec(t):
        e=res(t); r=np.linalg.norm(e,axis=1); w=1/np.sqrt(1+(r/8)**2)
        return np.r_[(e*w[:,None]).ravel(),(t[14:])*1e-3,t[[6,13]]*1e-1]
    lam,f=1e-2,vec(th); idx=np.where(free)[0]
    for _ in range(250):
        J=np.empty((f.size,idx.size))
        for a,i in enumerate(idx): q=th.copy(); q[i]+=1e-5; J[:,a]=(vec(q)-f)/1e-5
        A=J.T@J; g=J.T@f
        for _ in range(12):
            q=th.copy(); q[idx]-=np.linalg.solve(A+lam*np.diag(np.diag(A)+1e-9),g); fn=vec(q)
            if fn@fn<f@f: break
            lam*=4
        else: break
        done=f@f-fn@fn<1e-9*(f@f); th,f=q,fn; lam=max(lam/6,1e-9)
        if done: break
    return f@f,th,ids,O,res(th),R0
def best(shift,persp): return min((solve(shift,persp,a,e) for a in (.5,.9) for e in (.25,.5)),key=lambda r:r[0])
sh=0
for persp in (False,True):
    c,th,ids,O,E,R0=best(sh,persp); r=np.linalg.norm(E,axis=1); sc=np.exp(th[[3,10]])
    print(f"{'perspective' if persp else 'parallel'}: rms={np.sqrt((r**2).mean()):.2f} px = {np.sqrt((r**2).mean())/sc.mean():.2f} mm, median={np.median(r):.2f} px, scale px/mm={np.round(sc,3)}, k={np.round(th[[6,13]],3)}")
z=th[14:]*10; B=build(sh)[1]
print('shift used',sh,'\n id       X     |Y|      Z   worst residual, px')
for n,k in enumerate(ids):
    m=O[:,0]==n; print(f'{k:7s}{O[m][0,2]:7.1f}{abs(O[m][0,3]):7.1f}{z[n]:8.1f}   {r[m].max():5.1f}  ({m.sum()} obs)')
# cantle: X and Z both free, twins share them
cam=[(th[7*v:7*v+7],R0[v]) for v in (0,1)]
def free2(obs,x0):
    q=np.array(x0,float)
    f=lambda q: np.concatenate([(proj(*cam[v],np.array([[q[0],y,q[1]]]))[0]-p) for v,y,p in obs])
    for _ in range(40):
        a=f(q); J=np.c_[(f(q+[1e-3,0])-a)/1e-3,(f(q+[0,1e-3])-a)/1e-3]; q=q-np.linalg.lstsq(J,a,rcond=None)[0]
    return q,np.abs(f(q)).max()
for nme,v,obs in (('cantle boss',85,[(0,0,(1650,359))]),('cover outer corner',56,[(0,-120,(1940,497)),(0,120,(1314,414))]),('cover inner corner',36,[(0,-42.3,(1717,541)),(0,42.3,(1504,512))])):
    q,e=free2(obs,(400,60)); print(f'{nme:20s} height on cantle {v:3d}  X={q[0]:.1f} Z={q[1]:.1f}  resid={e:.1f} px')
exec(open(S+'/scripts/extra.py',encoding='utf-8').read())
json.dump({'ids':ids,'X':[float(O[O[:,0]==n][0,2]) for n in range(len(ids))],'Y':[float(abs(O[O[:,0]==n][0,3])) for n in range(len(ids))],'Z':z.tolist(),'cams':[{'c':th[7*v:7*v+7].tolist(),'R0':R0[v].tolist()} for v in (0,1)]},open(S+'/heights.json','w'))
