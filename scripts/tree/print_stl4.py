# print-ready STL at 1:1: cantle parts laid flat, every file on Z=0, closed mesh and bed size checked
import sys, struct, json, os, numpy as np
S=sys.argv[1]; D0=S+'/v6/r3/'; O0=S+'/v6/out3/stl/'; T=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]); c,s=np.cos(np.radians(20.6)),np.sin(np.radians(20.6)); R=np.array([[s,0,c],[0,1,0],[-c,0,s]]); res={}; bad=0
def comps(t):
    _,i=np.unique(np.round(t.reshape(-1,3),3),axis=0,return_inverse=True); f=i.reshape(-1,3); p=np.arange(i.max()+1)
    while True:
        m=p[f].min(1); q=p.copy(); np.minimum.at(q,f.ravel(),np.repeat(m,3)); q=q[q]
        if (q==p).all(): return f,p[f[:,0]]
        p=q
JOBS=[(D0,O0+'Основной комплект, сиденье 17.5/','',x) for x in (('105_head_L',1),('105_head_R',1),('107_mid',1),('103_seat_L',1),('103_seat_R',1),('301_seat_splice',1),('281_inserts',2),('595_cantle_body',1),('596_cantle_cover',1),('594_cantle_sides',2),('117_points',2),('302_spacers_top',2),('303_spacers_bottom',2))]
JOBS+=[(f'{S}/v6/b3_s{z}/',f'{O0}Сиденье {z[:2]}.{z[2]}/','_'+z,x) for z in ('170','180','185') for x in (('103_seat_L',1),('103_seat_R',1),('301_seat_splice',1),('281_inserts',2))]
def fit(q):                                                  # turn the part on the bed if it is too long
    if max(np.ptp(q[...,0]),np.ptp(q[...,1]))<=250: return q,0
    P=q.reshape(-1,3)[:,:2]; best=min(((max(np.ptp(P@[np.cos(a),np.sin(a)]),np.ptp(P@[-np.sin(a),np.cos(a)])),a) for a in np.radians(np.arange(0,180,1.))),key=lambda t:t[0]); a=best[1]; M=np.array([[np.cos(a),np.sin(a),0],[-np.sin(a),np.cos(a),0],[0,0,1]]); return q@M.T,round(np.degrees(a))
for D,O,SF,(n,k) in JOBS:
    os.makedirs(O,exist_ok=True)
    b=open(D+n+'.stl','rb').read(); m=struct.unpack('<I',b[80:84])[0]; t=np.frombuffer(b,T,m,84)['v'].reshape(-1,3,3).astype(float); f,l=comps(t); ids=np.unique(l)
    for j,i in enumerate(ids):
        q=t[l==i]; e=f[l==i]; e=e[(e[:,0]!=e[:,1])&(e[:,1]!=e[:,2])&(e[:,0]!=e[:,2])]; e=np.sort(np.concatenate([e[:,[0,1]],e[:,[1,2]],e[:,[2,0]]]),1); op=int((np.unique(e,axis=0,return_counts=True)[1]!=2).sum())
        if n[0:2]=='59': q=q@R.T
        q,rot=fit(q)
        q=q-np.array([(q[...,0].max()+q[...,0].min())/2,(q[...,1].max()+q[...,1].min())/2,q[...,2].min()]); nm=n if k==1 else n+('_L' if t[l==i][...,1].mean()<0 else '_R'); sz=np.ptp(q.reshape(-1,3),axis=0); vol=np.einsum('ij,ij->i',q[:,0],np.cross(q[:,1],q[:,2])).sum()/6000
        a=np.zeros(len(q),T); nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); a['n']=nn/(np.linalg.norm(nn,axis=1)[:,None]+1e-12); a['v']=q.reshape(-1,9); open(O+nm+'.stl','wb').write(b'\0'*80+struct.pack('<I',len(q))+a.tobytes())
        ok=op==0 and sz.max()<=254 and vol>0; bad+=not ok; res[nm+SF]=dict(rot=rot,size=[round(float(x),1) for x in sz],cm3=round(float(vol),1),open_edges=op); print(f'#{nm+SF:24s} {sz.round(1)} mm, {vol:.1f} cm3, open edges {op}','' if ok else '  <-- PROBLEM')
    if len(ids)!=k: bad+=1; print('#',n,'has',len(ids),'pieces, expected',k)
json.dump(res,open(S+'/media3/print.json','w')); print('#problems:',bad); sys.exit(1 if bad else 0)
