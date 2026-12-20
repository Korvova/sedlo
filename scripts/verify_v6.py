import sys, json, struct, numpy as np
S=sys.argv[1]; J=json.load(open(S+'/surface2.json')); xs,ys,g=map(np.array,(J['xs'],J['ys'],J['z'])); T,M=155.8,75.5
src=open(S+'/scripts/solve2.py',encoding='utf-8').read(); exec(src[:src.index('def look(')]); T=155.8; cam=[(np.array(c['c']),np.array(c['R0'])) for c in J['cam']]
def proj(v,P): c,R0=cam[v]; Q=(np.atleast_2d(P)+[0,0,J['D0']]-[200,0,0])@(rot(c[:3])@R0).T; s=np.exp(c[3])/(1+c[6]*1e-3*Q[:,2]); return np.c_[s*Q[:,0]+c[4]*100,s*Q[:,1]+c[5]*100][0],s[0]
def z(x,y):
    i=int(np.clip((x-xs[0])//6,0,len(xs)-2)); j=int(np.clip((y-ys[0])//6,0,len(ys)-2)); a=(x-xs[i])/6; b=(y-ys[j])/6; return (1-a)*(1-b)*g[i,j]+a*(1-b)*g[i+1,j]+(1-a)*b*g[i,j+1]+a*b*g[i+1,j+1]
for j,p in enumerate(dB):
    if 6<=j+1<=14: L[f'd{j+1:02d}'][2].append(('B','n',p))
SKIP={'slit6A'}|{k for k in L if k.startswith('fl')}; R={'A':[],'B':[]}
for k,(X,Y,o) in L.items():
    if k in SKIP: continue
    for v,s,p in o: q,sc=proj('AB'.index(v),[X,{'n':-1,'f':1,'c':0}[s]*Y,z(X,{'n':-1,'f':1,'c':0}[s]*Y)]); R[v].append((np.linalg.norm(q-p)/sc,k+'_'+s))
out={}
for v,n in (('A','6A'),('B','1A')): e=np.array([r[0] for r in R[v]]); out['fig'+n]=dict(points=len(e),median_mm=round(float(np.median(e)),1),p90_mm=round(float(np.percentile(e,90)),1),worst=[(k,round(float(d),1)) for d,k in sorted(R[v],reverse=True)[:4]]); print('Figure',n,out['fig'+n])
def stl(n): b=open(f'{S}/v6/parts/{n}.stl','rb').read(); m=struct.unpack('<I',b[80:84])[0]; return np.frombuffer(b,np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]),m,84)['v'].reshape(-1,3,3).astype(float)
def dense(t,h=.7):
    e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); L_=np.linalg.norm(e[:,1]-e[:,0],axis=1); k=np.maximum(np.ceil(L_/h).astype(int),1); o=[e[:,0]]
    for m in np.unique(k[k>1]): q=e[k==m]; f=np.arange(1,m)[None,:,None]/m; o.append((q[:,0][:,None]*(1-f)+q[:,1][:,None]*f).reshape(-1,3))
    return np.concatenate(o)
for n,c,off,st in (('103_seat','seat_1E',T,np.arange(T+6,T+234,6)),('107_mid','mid_1E',M,np.arange(M+6,M+166,6))):
    P=dense(stl(n)); Q=np.array(json.load(open(f'{S}/contours/{c}.json'))['points']); d=np.array([np.abs(P[np.abs(P[:,0]-x)<.8,1]).max()-np.abs(Q[np.abs(Q[:,0]+off-x)<.8,1]).max() for x in st]); out[n]=dict(rms_mm=round(float(np.sqrt((d**2).mean())),2),worst_mm=round(float(np.abs(d).max()),2)); print('plan outline',n,out[n])
json.dump(out,open(S+'/v6/verify.json','w'),indent=1)
