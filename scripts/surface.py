import sys, json, re, numpy as np
S=sys.argv[1]; D0=516.; src=open(S+'/scripts/solve2.py',encoding='utf-8').read()
pre=src[:src.index('def look(')]; exec(pre); C0=np.array([200.,0,0])                         # landmarks L and rot()
H=json.load(open(S+'/heights.json')); cam=[(np.array(c['c']),np.array(c['R0'])) for c in H['cams']]
def proj(v,P):
    c,R0=cam[v]; Q=(np.atleast_2d(P)-C0)@(rot(c[:3])@R0).T; s=np.exp(c[3])/(1+c[6]*1e-3*Q[:,2]); return np.c_[s*Q[:,0]+c[4]*100,s*Q[:,1]+c[5]*100]
def zfit(obs):                                                       # obs: (view,X,Y,pixel)
    z=D0+30.
    for _ in range(12):
        a=np.concatenate([proj(v,[X,Y,z])[0]-p for v,X,Y,p in obs]); d=np.concatenate([proj(v,[X,Y,z+.01])[0]-p for v,X,Y,p in obs]); d=(d-a)/.01; z-=(a@d)/(d@d)
    return z-D0, float(np.abs(a).max())
def yzfit(v,X,p):
    q=np.array([-120.,D0-40])
    for _ in range(30):
        f=lambda q:proj(v,[X,q[0],q[1]])[0]-p; a=f(q); J=np.c_[(f(q+[.01,0])-a)/.01,(f(q+[0,.01])-a)/.01]; q=q-np.linalg.solve(J,a)
    return abs(q[0]),q[1]-D0
for j,p in enumerate(dB):
    if 6<=j+1<=14: L[f'd{j+1:02d}'][2].append(('B','n',p))
add('fold',42.7,88.7,B_n=(816,770))
Z={k:zfit([('AB'.index(v),X,{'n':-1,'f':1,'c':0}[s]*Y,np.array(p)) for v,s,p in o])+(X,Y) for k,(X,Y,o) in L.items()}
print('flank corners (|Y|,Z) at fixed X:',{n:tuple(np.round(yzfit(v,X,np.array(p)),1)) for n,v,X,p in (('6A front',0,0,(1072,1221)),('6A rear',0,42.7,(1167,1202)),('1A front',1,0,(901,1105)),('1A rear',1,42.7,(967,1074.5)))})
print('slots in 6A, |Y| candidates (Z,miss) front/rear:',{(n,y):[tuple(np.round(zfit([(0,x,-y,np.array(p))]),1)) for x,p in ((xf,f),(94.1,r))] for n,f,r in (('a',(826.5,542.5),(930.5,625)),('b',(820.6,525),(910,596.5))) for y,xf in ((16,66.3),(24.9,62.9),(32.9,57.7))})
skip={'slit6A','slR6A','cor6A','slF_1A','slR_1A','boss','s33F','s33R','m20_6A','m20_1A','flF_6A','flR_6A','flF_1A','flR_1A'}
pts=[(x,y,z) for k,(z,e,x,y) in Z.items() if k not in skip and e<14]
u=[zfit([(1,62.9,-24.9,np.array((762.4,555.6)))])[0],zfit([(1,94.1,-24.9,np.array((828.6,589.8)))])[0]]
pts+=[(62.9,24.9,u[0]),(94.1,24.9,u[1]),(95.5,53.3,(Z['m20_6A'][0]+Z['m20_1A'][0])/2)]
ED=json.load(open(S+'/edges.json')); cr={}
for n in ('crease 6A','crease 1A'):
    for X,Y,z,r in ED[n]:
        if X>120 and X<376: cr.setdefault(round(X/12),[]).append((X,Y,z-D0))
pts+=[tuple(np.mean(v,axis=0)) for v in cr.values()]+[(98,71,ED['crease 6A'][0][2]-D0)]
fr=[yzfit(1,0,np.array((901,1105))),yzfit(1,42.7,np.array((967,1074.5)))]; z17=Z['d17'][0]
for X,(Y,z) in zip((0,42.7),fr):
    y0,z0=(96.9,z17) if X==0 else (88.7,Z['fold'][0]); m=(z-z0)/(Y-y0); print(f'flank X={X}: slope {m:.2f} -> {np.degrees(np.arctan(-m)):.0f} deg from horizontal')
    for y in (110,127,144): pts.append((X,y,z0+m*(y-y0)))
P=np.array(pts); P=np.r_[P,P[P[:,1]>.5]*[1,-1,1]]
def fit(P,lam):
    n=len(P); K=np.linalg.norm(P[:,None,:2]-P[None,:,:2],axis=2)**3/1e4+lam*np.eye(n); B=np.c_[np.ones(n),P[:,:2]/100]; A=np.block([[K,B],[B.T,np.zeros((3,3))]]); w=np.linalg.solve(A,np.r_[P[:,2],0,0,0])
    return lambda q:(np.linalg.norm(q[:,None]-P[None,:,:2],axis=2)**3/1e4)@w[:n]+np.c_[np.ones(len(q)),q/100]@w[n:]
f=fit(P,-3.0) if np.linalg.norm(fit(P,-3.0)(P[:,:2])-P[:,2])<np.linalg.norm(fit(P,3.0)(P[:,:2])-P[:,2]) else fit(P,3.0)
r=f(P[:,:2])-P[:,2]; print(f'surface through {len(P)} points: rms {np.sqrt((r**2).mean()):.2f} mm, worst {np.abs(r).max():.1f} mm at {P[np.abs(r).argmax()].round(1)}')
xs=np.arange(-6,397,6.); ys=np.arange(-150,151,6.); G=np.array([[x,y] for x in xs for y in ys]); g=f(G).reshape(len(xs),len(ys)); g=(g+g[:,::-1])/2
gx,gy=np.gradient(g,6.,6.); nf=np.sqrt(1+np.minimum(gx**2+gy**2,9.))
json.dump({'xs':xs.tolist(),'ys':ys.tolist(),'z':g.tolist(),'nf':nf.tolist(),'cam':H['cams'],'D0':D0},open(S+'/surface.json','w'))
print('Z table, rows X, cols |Y|\n        '+' '.join(f'{y:6.0f}' for y in range(0,145,18)))
for i in range(1,len(xs),4): print(f'{xs[i]:6.0f}  '+' '.join(f'{g[i,25+k]:6.1f}' for k in range(0,25,3)))
