# measured depth of every kind of cut on the seat mesh, left and right, against the untouched surface next to it
import sys, struct, json, numpy as np
S,v=sys.argv[1:3]; b=open(f'{S}/v6/seat_{v}/103_seat.stl','rb').read(); n=struct.unpack('<I',b[80:84])[0]
t=np.frombuffer(b,np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]),n,84)['v'].reshape(-1,3,3).astype(float); T=155.8
J=json.load(open(S+'/surface2.json')); xs,ys,g=map(np.array,(J['xs'],J['ys'],J['z']))
def nom(x,y):
    i=int((x-xs[0])//6); j=int((y-ys[0])//6); a=(x-xs[i])/6; c=(y-ys[j])/6; return (1-a)*(1-c)*g[i,j]+a*(1-c)*g[i+1,j]+(1-a)*c*g[i,j+1]+a*c*g[i+1,j+1]
a,u,w=t[:,0],t[:,1]-t[:,0],t[:,2]-t[:,0]; d=u[:,0]*w[:,1]-u[:,1]*w[:,0]; ok=np.abs(d)>1e-9; dd=np.where(ok,d,1)
def top(x,y):
    q=np.array([x,y])-a[:,:2]; s=(q[:,0]*w[:,1]-q[:,1]*w[:,0])/dd; r=(u[:,0]*q[:,1]-u[:,1]*q[:,0])/dd; m=ok&(s>=0)&(r>=0)&(s+r<=1); z=a[m,2]+s[m]*u[m,2]+r[m]*w[m,2]; return z.max() if m.any() else None
def depth(x,y,ref):
    z=top(x,y); r=top(*ref); return None if z is None else (nom(x,y)-z)-(nom(*ref)-r)
vol=abs(np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()/6000)
k=np.round(t.reshape(-1,3),4); _,id_=np.unique(k,axis=0,return_inverse=True); f=id_.reshape(-1,3); f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]; e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1); _,c=np.unique(e,axis=0,return_counts=True)
print(f'variant {v}: mesh volume {vol:.2f} cm3, {n} triangles, edges not shared by exactly two faces: {(c!=2).sum()}')
bad=0
def row(name,pts,lo,hi,through=False):
    global bad
    for x,y,dx,dy in pts:
        for s in ((1,-1) if y else (1,)):
            q=depth(T+x+.03,s*y+.02,(T+x+dx,s*(y+dy)+.02)); good=(q is None) if through else (q is not None and lo<=q<=hi); bad+=not good
            print(f'  {name:16s} x={x:6.1f} y={s*y:7.1f} ->','through' if q is None else f'{q:.2f} mm','' if good else '   <-- WRONG')
row('centre groove',[(120,0,0,4),(150,0,0,4)],.3,.9); row('side groove',[(119,59.6,0,5),(172,79.5,0,5)],.3,.9)
row('inch tick',[(76.6,77.3,4,0),(102.1,95.1,4,0),(127.3,108.8,4,0),(152.7,126.4,4,0),(178.4,127.8,4,0)],.3,1.0); row('half tick',[(89.4,88,3,0),(114.9,105.6,3,0),(140,122.6,3,0),(165.5,130.5,3,0)],.3,1.0)
row('small pocket',[(24.2,62.5,0,-5),(60.7,76.2,0,-5),(232,13.6,-5,0)],.9,2.4); row('screw pocket',[(217,58.3,-10,0),(217,90.9,-10,0),(217,25.3,-10,0)],1.1,2.4); row('screw seat',[(59.2,22.4,0,-5)],1.1,2.4)
row('screw hole',[(59.2,25.5,0,-9),(79,0,0,9),(222.5,58.3,-16,0)],0,0,True); row('slit',[(215,42.3,0,6),(199,42.3,0,8)],0,0,True)
print('wrong features:',bad); sys.exit(1 if bad else 0)
