# unfold the skirts (doubly curved) and the flaps (rolled) into flat patterns; report size and stretch
import sys, numpy as np
S=sys.argv[sys.argv.index('--')+1]; src=open(S+'/scripts/saddle18.py',encoding='utf-8').read(); i=src.index("R=7.6; V=[]"); j=src.index("FR=[(0,-8)"); k=src.index("top=lambda X,s"); exec(src[:i]); exec(src[src.index("def leaf("):k])
A0,A1=limA
def rnd(a): a=np.atleast_1d(np.array(a,float)); e=np.clip(np.minimum((a-A0)/22,(A1-a)/16),0,1); return np.sqrt(np.clip(2*e-e*e,0,1))
wid=lambda a: lim(np.clip(a,A0,A1))*rnd(a)
def unfold(P):                                               # grid of 3D points -> flat points of the same true size
    n,m=P.shape[:2]; i=np.arange(n*m).reshape(n,m); F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); me=bpy.data.meshes.new('u'); me.from_pydata((P.reshape(-1,3)/1000).tolist(),[],F.tolist()); o=bpy.data.objects.new('u',me); sc.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; me.uv_layers.new(name='UVMap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',margin=0.,iterations=200,no_flip=True); bpy.ops.object.mode_set(mode='OBJECT')
    uv=np.zeros(2*len(me.loops)); me.uv_layers[0].data.foreach_get('uv',uv); li=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',li); Q=np.zeros((n*m,2)); Q[li]=uv.reshape(-1,2); Q=Q.reshape(n,m,2); bpy.data.objects.remove(o)
    l3=np.r_[np.linalg.norm(np.diff(P,axis=0),axis=2).ravel(),np.linalg.norm(np.diff(P,axis=1),axis=2).ravel()]; l2=lambda Q:np.r_[np.linalg.norm(np.diff(Q,axis=0),axis=2).ravel(),np.linalg.norm(np.diff(Q,axis=1),axis=2).ravel()]; ok=l3>.3; Q*=l3[ok].sum()/l2(Q)[ok].sum(); r=l3[ok]/l2(Q)[ok]; return Q,r,l3[ok]
def box(Q):                                                  # smallest box over all turns
    p=Q.reshape(-1,2); b=None
    for t in np.radians(np.arange(0,90,1)): c,s=np.cos(t),np.sin(t); q=p@np.array([[c,-s],[s,c]]); w=np.ptp(q,axis=0); b=min(b,(max(w),tuple(w.round()),int(np.degrees(t)))) if b else (max(w),tuple(w.round()),int(np.degrees(t)))
    return b
def skirt_grid(a0,a1,nb=40):
    av=np.linspace(a0,a1,int((a1-a0)/4)+1); R=[]
    for a in av:
        u=float(np.interp(a,ca,np.linspace(0,1,NU))); w0=float(wid(a)[0]) if A0<a<A1 else 0.; v0=ab(np.array([a]),np.array([w0+1e-6]))[1][0]; R.append(on_seat(np.full(nb,u),np.linspace(v0,1,nb),0.))
    return np.array(R)
print('#seat length along the middle',round(LA),'pad from',round(A0),'to',round(A1))
for cuts in ((0,.5,1),(0,.36,.70,1),(0,.40,.72,1)):
    for x,y in zip(cuts,cuts[1:]): P=skirt_grid(x*LA+.01,y*LA-.01); Q,r,w=unfold(P); o=np.argsort(r); cw=np.cumsum(w[o])/w.sum(); pc=lambda f:r[o][np.searchsorted(cw,f)]; print(f'#skirt {x:.2f}-{y:.2f}: box {box(Q)}, stretch 2%..98% of length: {100*(pc(.02)-1):+.1f}..{100*(pc(.98)-1):+.1f} %, worst {100*(r.min()-1):+.0f}..{100*(r.max()-1):+.0f} %')
X,s,P=leaf(FR,RE,430,lambda X,s:10.+0*s,s0=0.); Q=np.stack([X,s],-1); l3=np.r_[np.linalg.norm(np.diff(P,axis=0),axis=2).ravel(),np.linalg.norm(np.diff(P,axis=1),axis=2).ravel()]; l2=np.r_[np.linalg.norm(np.diff(Q,axis=0),axis=2).ravel(),np.linalg.norm(np.diff(Q,axis=1),axis=2).ravel()]; ok=l2>.5; r=l3[ok]/l2[ok]; print(f'#flap laid flat: box {box(Q)}, stretch {100*(np.percentile(r,2)-1):+.1f}..{100*(np.percentile(r,98)-1):+.1f} %')
