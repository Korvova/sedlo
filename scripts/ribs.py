# is there really a rib? thickness measured vertically on the mesh, on the rib and just beside it
import sys, struct, numpy as np
S=sys.argv[1]; bad=0
def load(n):
    b=open(f'{S}/v6/parts/{n}.stl','rb').read(); m=struct.unpack('<I',b[80:84])[0]; return np.frombuffer(b,np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]),m,84)['v'].reshape(-1,3,3).astype(float)
def th(t,x,y):
    a,u,w=t[:,0],t[:,1]-t[:,0],t[:,2]-t[:,0]; d=u[:,0]*w[:,1]-u[:,1]*w[:,0]; ok=np.abs(d)>1e-9; dd=np.where(ok,d,1); q=np.array([x,y])-a[:,:2]
    s=(q[:,0]*w[:,1]-q[:,1]*w[:,0])/dd; r=(u[:,0]*q[:,1]-u[:,1]*q[:,0])/dd; m=ok&(s>=0)&(r>=0)&(s+r<=1); z=a[m,2]+s[m]*u[m,2]+r[m]*w[m,2]; return z.max()-z.min() if m.any() else 0.
for n,off,L in (('103_seat',155.8,(('long rib',130,21.8,130,12),('outer rib',126.7,77.7,126.7,70),('diagonal rib',120,57,120,48),('cross rib front',90,30,96,30),('cross rib rear',203.2,55,209,55),('pad frame',186.5,15,192,15))),
 ('107_mid',75.5,(('long rib',105,14,105,7),('centre rib',105,0,105,7),('cross rib',98,20,105,20))),('105_head',0,(('rib 1',110,12.2,110,17.5),('rib 2',120,25.6,120,18)))):
    t=load(n)
    for lab,x,y,x2,y2 in L:
        for s in (1,-1):
            a,b=th(t,off+x+.03,s*y+.02),th(t,off+x2+.03,s*y2+.02); ok=a-b>1.5; bad+=not ok; print(f'{n:9s} {lab:16s} y={s*y:6.1f}: on rib {a:.1f} mm, beside {b:.1f} mm','' if ok else '  <-- NO RIB')
print('missing ribs:',bad)
