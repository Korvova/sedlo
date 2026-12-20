import sys, json, numpy as np
S=sys.argv[1]; J=json.load(open(S+'/surface.json')); src=open(S+'/scripts/pairs.py',encoding='utf-8').read(); exec(src[:src.index('pairs=[')])
xs=np.array(J['xs']); y0=np.array(J['ys']); g0=np.array(J['z']); ys=np.arange(-198,199,6.)
pad=(len(ys)-len(y0))//2; old=np.zeros((len(xs),len(ys))); old[:,pad:pad+len(y0)]=g0
for i in range(1,pad+1): old[:,pad-i]=old[:,pad]+i*(g0[:,0]-g0[:,1]); old[:,pad+len(y0)-1+i]=old[:,pad+len(y0)-1]+i*(g0[:,-1]-g0[:,-2])
s2=open(S+'/scripts/solve.py',encoding='utf-8').read(); exec(s2[s2.index('dots=['):s2.index('dA=[')])
zd=[101.9,100.3,98.2,95.2,91.9,88.4,85.1,81.8,78.4,75,71.7,67.9,64.5,60.9,54.8,44.4,32.9]
P=[(60,0,102.5)]+[(x,y,z) for (x,y),z in zip(dots,zd)]+[(0,104.5,10.5),(0,145,-31.5),(0,185.5,-73.5),(42.7,100,8),(42.7,138,-35),(42.7,177,-76),(45.3,77.6,47),(45.3,86.1,17),(71.7,61.7,45),(71.7,78.7,16),
 (62.9,24.9,96),(94.1,24.9,73),(57.7,32.9,92.5),(94.1,32.9,66),(95.5,53.3,41),(87.8,68.5,16),(98,71,10),(148.8,39,27.5)]
P+=[(x,y,old[i,j]) for i,x in enumerate(xs) if 149<x<205 and i%2==0 for j,y in enumerate(ys) if 0<=y<=66 and j%2==0]
P=np.array(P,float); P=np.r_[P,P[P[:,1]>.5]*[1,-1,1]]
def fit(P,lam):
    n=len(P); K=np.linalg.norm(P[:,None,:2]-P[None,:,:2],axis=2)**3/1e4+lam*np.eye(n); B=np.c_[np.ones(n),P[:,:2]/100]; w=np.linalg.solve(np.block([[K,B],[B.T,np.zeros((3,3))]]),np.r_[P[:,2],0,0,0])
    return lambda q:np.concatenate([(np.linalg.norm(c[:,None]-P[None,:,:2],axis=2)**3/1e4)@w[:n]+np.c_[np.ones(len(c)),c/100]@w[n:] for c in np.array_split(q,20)])
c=[]
for lam in (-.5,-1.5,.5,1.5): f=fit(P,lam); r=f(P[:,:2])-P[:,2]; c.append((np.sqrt((r**2).mean()),lam,f,r))
rms,lam,f,r=min(c,key=lambda t:t[0]); w=np.abs(r).argsort()[::-1][:5]; print(f'head surface: rms {rms:.2f} mm (lambda {lam}); worst',[(P[i].round(0).tolist(),round(float(r[i]),1)) for i in w])
G=np.array([[x,y] for x in xs for y in ys]); g=f(G).reshape(old.shape); g=(g+g[:,::-1])/2; t=np.clip((138-xs)/(138-102),0,1); t=(t*t*(3-2*t))[:,None]; g=t*g+(1-t)*old
print('change where seat and cantle sit (X>=150, |Y|<=144): max %.4f mm'%np.abs(g-old)[xs>=150][:,np.abs(ys)<=144].max()); assert np.abs(g-old)[xs>=150][:,np.abs(ys)<=144].max()<1e-6
gx,gy=np.gradient(g,6.,6.); json.dump({'xs':xs.tolist(),'ys':ys.tolist(),'z':g.tolist(),'nf':np.sqrt(1+np.minimum(gx**2+gy**2,9.)).tolist(),'cam':J['cam'],'D0':J['D0']},open(S+'/surface2.json','w'))
def inv(p,Y): q,e=lsq(lambda q:proj(0,[q[0],-Y,q[1]])-np.array(p,float),(70,20)); return [round(float(q[0]),1),Y,round(float(q[1]),1)]
B={n:inv(p,Y) for n,p,Y in (('low1',(962,888),113),('low2',(984,920),120),('hookA',(1012,935),118),('hookB',(1048,945),118),('hookC',(1092,922),118),('tip',(1095,885),118),('rTop',(1030,790),70),('rMid',(1022,835),92),('rBot',(1018,885),114))}
print('stirrup bar from Fig 6A (X,|Y|,Z):',B); json.dump(B,open(S+'/stirrup.json','w'))
