# futuristic saddle over the real tree; units: model in mm, scene in metres
import bpy, bmesh, sys, math, os, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:]; S,OUT=A[0],A[1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def spl(X,Y,q):                                               # natural cubic through points, columns independent
    X=np.array(X,float); Y=np.array(Y,float); Y=Y if Y.ndim>1 else Y[:,None]; n=len(X); h=np.diff(X); M=np.eye(n); R=np.zeros_like(Y)
    for i in range(1,n-1): M[i,i-1:i+2]=h[i-1],2*(h[i-1]+h[i]),h[i]; R[i]=6*((Y[i+1]-Y[i])/h[i]-(Y[i]-Y[i-1])/h[i-1])
    m=np.linalg.solve(M,R); q=np.atleast_1d(np.array(q,float)); i=np.clip(np.searchsorted(X,q)-1,0,n-2); a=(X[i+1]-q)[:,None]; b=(q-X[i])[:,None]; H=h[i][:,None]
    return (m[i]*a**3+m[i+1]*b**3)/(6*H)+(Y[i]/H-m[i]*H/6)*a+(Y[i+1]/H-m[i+1]*H/6)*b
def mat(n,c,r,me=0,em=0,coat=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=me; b.inputs['Coat Weight'].default_value=coat
    if em: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=em
    m.diffuse_color=(*[max(x,.02) for x in c],1); return m
TPU=mat('TPU чёрный',(.0065,.007,.008),.46,coat=.10); TP2=mat('TPU графит',(.015,.016,.018),.60); HEX=mat('TPU соты',(.011,.0115,.013),.50); DK=mat('Основа под сотами',(.004,.004,.005),.9); KNEE=mat('TPU глянец',(.010,.011,.012),.22,coat=.5); SIL=mat('PETG серебро',(.62,.63,.65),.30,me=.85); RED=mat('Ткань светоотражающая красная',(.72,.004,.004),.48,em=.22); WHT=mat('Ткань светоотражающая белая',(.82,.86,.90),.48,em=.75); THR=mat('Строчка',(.11,.115,.12),.7); STL=mat('Сталь',(.55,.56,.58),.25,me=1); TREE=mat('Ленчик',(.10,.22,.42),.5)
COL={}
def link(o,c):
    if c not in COL: COL[c]=bpy.data.collections.new(c); sc.collection.children.link(COL[c])
    COL[c].objects.link(o); return o
def mesh(name,V,F,m,c,smooth=True,sub=0,thick=0):
    me=bpy.data.meshes.new(name); me.from_pydata((np.array(V)/1000).tolist(),[],[list(map(int,f)) for f in F]); me.update(); me.materials.append(m); o=link(bpy.data.objects.new(name,me),c); me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons))
    if thick: t=o.modifiers.new('Толщина','SOLIDIFY'); t.thickness=abs(thick)/1000; t.offset=-1 if thick>0 else 1; t.use_rim=True
    if sub: s=o.modifiers.new('Сглаживание','SUBSURF'); s.levels=s.render_levels=sub
    return o
def grid(name,P,m,c,thick=0,sub=1,flip=False):
    a,b=P.shape[:2]; i=np.arange(a*b).reshape(a,b); F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); F=F[:,::-1] if flip else F; return mesh(name,P.reshape(-1,3),F,m,c,True,sub,thick)
def normals(P,out):
    n=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)); n/=np.linalg.norm(n,axis=2)[...,None]+1e-9; s=np.sign((n*out).sum(2)); return n*np.where(s==0,1,s)[...,None]
def tube(name,C,r,m,c,k=12,flat=1.,up=(0,0,1)):
    C=np.array(C,float); r=np.broadcast_to(np.array(r,float),(len(C),)); t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; a=np.cross(t,up); a/=np.linalg.norm(a,axis=1)[:,None]+1e-9; b=np.cross(a,t); q=np.linspace(0,2*np.pi,k,endpoint=False); V=(C[:,None]+(np.cos(q)[None,:,None]*a[:,None]+np.sin(q)[None,:,None]*b[:,None]*flat)*r[:,None,None]).reshape(-1,3); n=len(C)
    F=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]+[tuple(range(k))[::-1],tuple((n-1)*k+j for j in range(k))]; return mesh(name,V,F,m,c)
mir=lambda P:P*np.array([1,-1,1])
def sharp(o,a=.5): o.data.set_sharp_from_angle(angle=a); return o
def unit(v): v=np.array(v,float); return v/np.linalg.norm(v)
def offs(q,d):                                                # convex counter-clockwise polygon moved out by d, corners stay corners
    n=len(q); e=np.roll(q,-1,0)-q; e/=np.linalg.norm(e,axis=1)[:,None]; N=np.c_[e[:,1],-e[:,0]]; return np.array([np.linalg.solve(np.array([N[i-1],N[i]]),np.array([N[i-1]@q[i-1]+d,N[i]@q[i]+d])) for i in range(n)])
def lamp(nm,C3,o,n,et,m,fw=4.,dep=6.,hi=3.,pitch=7.,amp=1.8):
    n=unit(n); et=unit(np.array(et,float)-n*np.dot(et,n)); eu=np.cross(et,n); q=np.stack([(np.array(C3)-o)@eu,(np.array(C3)-o)@et],1); ar=np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]); q=q if ar>0 else q[::-1]; W=lambda p,h:o+p[:,:1]*eu+p[:,1:]*et+np.reshape(h,(-1,1))*n; k=len(q); one=np.ones(k)
    R=[W(offs(q,fw),-dep*one),W(offs(q,fw),(hi-1.2)*one),W(offs(q,fw-1.2),hi*one),W(q,hi*one),W(q,-1.5*one)]; mesh(f'Рамка: {nm}',np.concatenate(R),[(a*k+i,a*k+(i+1)%k,(a+1)*k+(i+1)%k,(a+1)*k+i) for a in range(4) for i in range(k)],BZ,'4 Отражатели',smooth=False)
    t0,t1=q[:,1].min(),q[:,1].max(); c=max(2,2*int(round((t1-t0)/pitch))); L=np.linspace(t0,t1,c+1); H=np.where(np.arange(c+1)%2,amp,0.); T=np.unique(np.r_[L,q[:,1]].round(6)); T=T[np.r_[True,np.diff(T)>1e-4]]; V=[]
    for t in T:
        u=[]
        for i in range(k):
            a,b=q[i],q[(i+1)%k]
            if min(a[1],b[1])-1e-4<=t<=max(a[1],b[1])+1e-4: u+=[a[0],b[0]] if abs(a[1]-b[1])<1e-3 else [a[0]+(b[0]-a[0])*(t-a[1])/(b[1]-a[1])]
        V+=[(min(u),t),(max(u),t)]
    h=np.repeat(np.interp(T,L,H),2); return mesh(f'Отражатель: {nm}',W(np.array(V),h),[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(T)-1)],m,'4 Отражатели',smooth=False)
def skin(o):                                                  # the part as it really is, with its thickness
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); t=BVHTree.FromPolygons([v.co.copy() for v in m.vertices],[list(p.vertices) for p in m.polygons]); e.to_mesh_clear(); return t
def patch(nm,P,N,t,m,h=.5):                                   # P,N: rows x columns x 3; dropped on the surface t, h mm above it
    a,b=P.shape[:2]; N=N/np.linalg.norm(N,axis=2)[...,None]; Q=np.zeros_like(P)
    for i in range(a):
        for j in range(b): g=t.ray_cast(Vector((P[i,j]+N[i,j]*14)/1000),Vector(-N[i,j]),.04); assert g[0] is not None,nm+': no surface under the fabric'; Q[i,j]=np.array(g[0])*1000
    idx=np.arange(a*b).reshape(a,b); F=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4); V=(Q+N*h).reshape(-1,3); F=[f for f in F.tolist() if np.linalg.norm(np.cross(V[f[2]]-V[f[0]],V[f[3]]-V[f[1]]))>1e-3]; ed=np.r_[idx[0],idx[1:,-1],idx[-1,-2::-1],idx[-2:0:-1,0]]; n0=len(V); V=np.concatenate([V,(Q-N*.6).reshape(-1,3)[ed],V[ed]]); m_=len(ed); F+=[[n0+x,n0+(x+1)%m_,n0+m_+(x+1)%m_,n0+m_+x] for x in range(m_)]; o=sharp(mesh(f'Ткань: {nm}',V,F,m,'4 Отражатели'),.6); ar=sum(np.linalg.norm(np.cross(V[f[2]]-V[f[0]],V[f[3]]-V[f[1]]))/2 for f in F[:len(F)-m_]); print(f'#  fabric {nm}: {ar/100:.1f} cm2'); return o
def bar(nm,S_,n,w,slant,m,fw=3.):                             # straight bar laid over a curved surface given by samples along it
    S_=np.array(S_); a=unit(S_[-1]-S_[0]); n=np.array(n,float); n=unit(n-a*np.dot(n,a)); b=np.cross(n,a); sag=((S_-S_[0])@n).max(); o=S_[0]+n*(sag+.6); P1=o+a*np.linalg.norm(S_[-1]-S_[0]); C=[o-b*w/2-a*slant,P1-b*w/2-a*slant,P1+b*w/2+a*slant,o+b*w/2+a*slant]; print(f'#  bar {nm}: {np.linalg.norm(P1-o):.0f} x {w} mm, surface bows {sag:.1f} mm under it'); return lamp(nm,C,o,n,b,m,fw,dep=sag+7,hi=2.6,pitch=w,amp=1.8)
BZ=mat('Рамка отражателя',(.02,.021,.023),.35)
# ---------------------------------------------------------------- seat with skirts: rows along the horse, 7 control points each side
BF=np.array([(98,24),(150,-36),(198,-92),(234,-152),(256,-216),(266,-288),(266,-362),(257,-445)],float); BR=np.array([(112,0),(160,-48),(202,-100),(236,-158),(257,-222),(267,-292),(267,-366),(258,-447)],float)
def side(x,s,off):                                            # x along the horse, s down the side in mm
    x=np.array(x,float); s=np.array(s,float); f=np.clip((x-40)/220,-.35,1.2)[...,None]; P=[]; 
    for B in (BF,BR): d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(B,axis=0),axis=1))]; P.append(spl(d,B,s.ravel()).reshape(*s.shape,2))
    Q=P[0]*(1-f)+P[1]*f; D=[]
    for B in (BF,BR): d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(B,axis=0),axis=1))]; D.append((spl(d,B,s.ravel()+1)-spl(d,B,s.ravel()-1)).reshape(*s.shape,2))
    T=D[0]*(1-f)+D[1]*f; T/=np.linalg.norm(T,axis=-1)[...,None]; n=np.stack([-T[...,1],T[...,0]],-1); Q=Q+n*np.array(off)[...,None] if np.ndim(off) else Q+n*off; return np.concatenate([x[...,None],Q],-1)
RW=[(50,116,40,98,86,60,35,90),(88,101,42,82,95,36,40,120),(140,73,46,59,102,20,42,130),(200,53,60,44,110,10,36,104),(250,47,78,42,128,8,24,66),(300,51,96,49,151,13,164,-3,167,-18),(340,63,101,64,157,24,169,6,169,-9),(370,85,99,87,151,41,163,21,162,4),(396,119,93,117,141,60,152,40,149,22),(415,150,81,143,129,80,139,60,135,44),(431,176,67,164,121,98,130,79,126,64)]
def skirt(q):                                                 # front rows: the last two points are lengths down the side, 22 mm off it
    if len(q)==10: return q
    p=[side(np.array([float(q[0])]),np.array([float(k)]),22.)[0] for k in q[6:]]; return tuple(q[:6])+(p[0][1],p[0][2],p[1][1],p[1][2])
RW=[skirt(q) for q in RW]
U0=np.cumsum([0]+[math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(RW,RW[1:])]); U0/=U0[-1]; NU,NV=150,121; vs=np.linspace(-1,1,NV)
ctl=np.array(RW,float); cu=spl(U0,ctl,np.linspace(0,1,NU))
def section(r,v):
    x,zc,ys,zs,ye,ze,y1,z1,y2,z2=r; p=np.array([(-y2,z2),(-y1,z1),(-ye,ze),(-ys,zs),(0,zc),(ys,zs),(ye,ze),(y1,z1),(y2,z2)]); d=np.r_[0,np.cumsum(np.sqrt(np.linalg.norm(np.diff(p,axis=0),axis=1)))]; d=d/d[-1]*2-1; q=spl(d,p,v); return np.c_[np.full(len(q),x),q]
SEATP=np.array([section(r,vs) for r in cu]); fu=np.clip(1-np.linspace(0,1,NU)/.24,0,1)**1.6; wv=np.clip((np.abs(vs)-.12)/.55,0,1); wv=wv*wv*(3-2*wv); SEATP[...,0]-=63*fu[:,None]*wv[None]; lean=np.clip((SEATP[...,2]-60)/110,0,1)*(np.linspace(0,1,NU)[:,None]>.6); SN=normals(SEATP,np.stack([np.zeros((NU,NV)),SEATP[...,1],np.full((NU,NV),60.)],-1))
grid('Сиденье, основа TPU',SEATP,TPU,'1 Сиденье',thick=4)
def on_seat(u,v,off=0.):                                      # u,v in 0..1 / -1..1 -> point on the seat, off along the normal
    a=np.clip(np.array(u)*(NU-1),0,NU-1.001); b=np.clip((np.array(v)+1)/2*(NV-1),0,NV-1.001); i=a.astype(int); j=b.astype(int); f=(a-i)[...,None]; g=(b-j)[...,None]; L=lambda G:(G[i,j]*(1-f)+G[i+1,j]*f)*(1-g)+(G[i,j+1]*(1-f)+G[i+1,j+1]*f)*g; n=L(SN); n/=np.linalg.norm(n,axis=-1)[...,None]; return L(SEATP)+n*np.array(off)[...,None] if np.ndim(off) else L(SEATP)+n*off
# the front edge of the skirt swells, its front is cut to face forward and carries the white reflector
EL=[]
def edge_lamp(g,nm,q0=.12,q1=1.,l0=.42,l1=.80,H=9.5,FWD=8.):
    n=170; vj=np.linspace(0,1,260); E0=on_seat(np.zeros(260),g*vj); cum=np.r_[0,np.cumsum(np.linalg.norm(np.diff(E0,axis=0),axis=1))]; T_=cum[-1]; q=np.linspace(q0,q1,n); ss=q*T_; v=g*np.interp(ss,cum,vj); E=on_seat(np.zeros(n),v); un=lambda a:a/np.linalg.norm(a,axis=1)[:,None]; dot=lambda a,b:(a*b).sum(1)[:,None]
    t=un(np.gradient(E,axis=0)); N=on_seat(np.full(n,.004),v,1.)-on_seat(np.full(n,.004),v,0.); N=un(N-t*dot(N,t)); fw=E-on_seat(np.full(n,.02),v); fw=un(fw-t*dot(fw,t)-N*dot(fw,N)); k=np.clip(np.minimum((q-q0)/.27,(q1-q)/.18),0,1); k=k*k*(3-2*k)
    uu=np.linspace(0,.16,50); G_=on_seat(uu[:,None]+0*v[None],0*uu[:,None]+v[None]); dc=np.concatenate([np.zeros((1,n)),np.cumsum(np.linalg.norm(np.diff(G_,axis=0),axis=2),axis=0)])
    def at(f,o): f=np.broadcast_to(np.array(f,float),(n,)); o=np.broadcast_to(np.array(o,float),(n,)); u=np.array([np.interp(max(-f[i],0),dc[:,i],uu) for i in range(n)]); return on_seat(u,v,o)+fw*np.clip(f,0,None)[:,None]
    R=[at(-40+38*x,-.5+(H+.5)*k*x*x*(3-2*x)+.45*k*min(x*8,1)) for x in np.linspace(0,1,12)]; A_=R[-1]; B_=at(-1+FWD*k,-1.2+.2*k); R+=[B_,at(-1+(FWD-2.5)*k,-2.-1.*k),at(-9,-2.5-.5*k)]; sharp(grid(f'Утолщение под отражатель {nm} TPU',np.array(R),TPU,'1 Сиденье',sub=0),.5)
    d_=B_-A_; W_=np.linalg.norm(d_,axis=1); d_=d_/W_[:,None]; NF=un(np.cross(t,d_)); NF*=np.sign(dot(NF,fw+N)); ip=lambda a,G:np.stack([np.interp(a,ss,G[:,i]) for i in range(3)],1); Wm=float(np.interp((l0+l1)/2*T_,ss,W_))
    def lay(ab,h): ab=np.array(ab,float).reshape(-1,2); return ip(ab[:,0],A_)+un(ip(ab[:,0],d_))*ab[:,1:]+un(ip(ab[:,0],NF))*np.broadcast_to(np.array(h,float).reshape(-1),(len(ab),))[:,None]
    c0,c1,a0,a1,sl=1.8,Wm-1.8,l0*T_,l1*T_,13.; x=np.linspace(0,1,60); pg=np.r_[np.c_[a0+sl+(a1-a0-sl)*x,np.full(60,c0)],np.c_[a1-sl*.6-(a1-a0-sl*.6)*x,np.full(60,c1)]]; ar=np.sum(pg[:,0]*np.roll(pg[:,1],-1)-np.roll(pg[:,0],-1)*pg[:,1]); pg=pg if ar<0 else pg[::-1]
    def grow(q,d): e=np.roll(q,-1,0)-q; e/=np.linalg.norm(e,axis=1)[:,None]; M_=np.c_[-e[:,1],e[:,0]]; L_=np.roll(M_,1,0); return q+d*(L_+M_)/(1+(L_*M_).sum(1))[:,None]
    ys=np.linspace(0,1,9); xx=np.linspace(0,1,90); flat=[np.c_[a0+sl*(1-y)+(a1-sl*.6*y-a0-sl*(1-y))*xx,np.full(90,c0+(c1-c0)*y)] for y in ys]; P=np.array([lay(f,0.) for f in flat]); P1=np.array([lay(f,1.) for f in flat]); patch(f'белая {nm}',P,P1-P,skin(bpy.data.objects[f'Утолщение под отражатель {nm} TPU']),WHT); rows=P[::2]; mid=(q>l0)&(q<l1); EL.append((nm,np.array(rows).reshape(-1,3),NF[mid].mean(0))); print(f'#  front lamp {nm}: lens {a1-a0:.0f} x {c1-c0:.0f} mm, face {Wm:.0f} mm wide, its normal {NF[mid].mean(0).round(2)}, edge swells {H:.0f} mm out and {FWD-1:.0f} mm forward')
# honeycomb: hexagons laid out in true millimetres along the seat and across it
ca=np.r_[0,np.cumsum(np.linalg.norm(np.diff(SEATP[:,NV//2],axis=0),axis=1))]; cr=np.stack([np.r_[0,np.cumsum(np.linalg.norm(np.diff(SEATP[i,NV//2:],axis=0),axis=1))] for i in range(NU)]); LA=ca[-1]
def ab(a,b):
    u=np.interp(a,ca,np.linspace(0,1,NU)); i=np.clip((u*(NU-1)).round().astype(int),0,NU-1); v=np.array([np.interp(abs(q),cr[k],np.linspace(0,1,NV-NV//2)) for q,k in zip(b,i)])*np.sign(b); return u,v
limA=(.085*LA,.952*LA); lim=lambda a: spl([0,.085,.18,.32,.48,.62,.75,.865,.952,1],[20,27,39,48,64,86,99,96,80,66],np.clip(np.atleast_1d(a)/LA,0,1))[:,0]
R=7.6; V=[]; F=[]; cells=0
for ia in range(int(LA/(R*1.5))+2):
    for ib in range(-16,17):
        a=ia*R*1.5; b=(ib+.5*(ia%2))*R*math.sqrt(3); e=min((a-limA[0])/22,(limA[1]-a)/16); 
        if e<.25 or abs(b)>float(lim(a)[0])*min(1,math.sqrt(max(e,0)*2-e*e) if e<1 else 1)-R*.8: continue
        q=np.radians(np.arange(0,360,60)); cells+=1; k=len(V)
        for s,off in ((1.,3.6),(.80,4.6),(.66,3.8),(.60,.3)):
            u,v=ab(a+R*s*np.cos(q),b+R*s*np.sin(q)); V+=on_seat(u,v,off).tolist()
        for l in range(3): F+=[(k+l*6+j,k+l*6+(j+1)%6,k+l*6+6+(j+1)%6,k+l*6+6+j) for j in range(6)]
mesh('Сиденье, соты TPU',V,F,HEX,'1 Сиденье',smooth=False)
aa=np.linspace(limA[0],limA[1],70); e=np.minimum(1,np.minimum((aa-limA[0])/22,(limA[1]-aa)/16)); bb=lim(aa)*np.sqrt(np.clip(2*e-e*e,0,1)); loop_a=np.r_[aa,aa[::-1]]; loop_b=np.r_[bb,-bb[::-1]]; u,v=ab(loop_a,loop_b+1e-6); ring=on_seat(u,v,1.5); ring=np.r_[ring,ring[:1]]
d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ring,axis=0),axis=1))]; ring=np.stack([np.interp(np.linspace(0,d[-1],260),d,ring[:,i]) for i in range(3)],1); tube('Сиденье, кант',ring,3.4,TP2,'1 Сиденье',k=10)
# ---------------------------------------------------------------- sides of the horse and flaps
def leaf(fr,re,L,off,ns=70,nx=46,s0=0.):                      # a flap given by its front and rear edge
    th=np.linspace(0,1,ns); s=s0+(L-s0)*(1-(1-th)**1.6); a=spl(*zip(*fr),s)[:,0]; b=spl(*zip(*re),s)[:,0]; k=np.sqrt(np.clip((L-s)/60,0,1)*(2-np.clip((L-s)/60,0,1))); m=(a+b)/2; a=m+(a-m)*k; b=m+(b-m)*k; w=np.linspace(0,1,nx); X=a[:,None]*(1-w)+b[:,None]*w; SS=np.repeat(s[:,None],nx,1); return X,SS,side(X,SS,off(X,SS) if callable(off) else off)
FR=[(0,-8),(60,-14),(130,-30),(200,-40),(270,-32),(330,0),(385,50),(430,102)]; RE=[(0,250),(100,252),(200,251),(290,246),(350,232),(400,208),(430,182)]
top=lambda X,s:10.+0*s
for g,nm in ((1,'правое'),(-1,'левое')):
    M=(lambda P:P) if g>0 else mir
    X,s,P=leaf(FR,RE,430,top,s0=46.); grid(f'Крыло {nm} TPU',M(P),TPU,'2 Крылья',thick=5*g,flip=False)
    X,s,P=leaf([(a,b-15) for a,b in FR],[(a,b-34) for a,b in RE],418,lambda X,s:3.+0*s,s0=52.); grid(f'Подкрылок {nm} TPU',M(P),TP2,'2 Крылья',thick=7*g)
    # knee block: a smooth raised pad
    t=np.linspace(0,1,26); q=np.linspace(0,2*np.pi,72); T_,Q_=np.meshgrid(t,q,indexing='ij'); ex,es=50,112; ang=.30; a=T_*ex*np.cos(Q_)*(1+.10*np.sin(Q_)); b=T_*es*np.sin(Q_); X=34+a*math.cos(ang)-b*math.sin(ang)*-.35; s=212+b; h=26*(1-T_**2.6)**.75; P=side(X,s,top(X,s)+h+.4); grid(f'Упор под колено {nm} TPU',M(P),KNEE,'2 Крылья',sub=1)
    def line(nme,pts,off,r,m,c,n=160): p=np.array(pts,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; w=spl(d,p,np.linspace(0,d[-1],n)); tube(nme,M(side(w[:,0],w[:,1],top(w[:,0],w[:,1])+off)),r,m,c,k=8)
    line(f'Строчка передняя {nm}',[(b+11,a) for a,b in FR[1:7]],5.5,.9,THR,'6 Детали'); line(f'Строчка задняя {nm}',[(b-11,a) for a,b in RE[1:6]],5.5,.9,THR,'6 Детали'); line(f'Шов панели {nm}',[(106,92),(128,170),(170,262),(205,340),(212,392)],5.3,1.1,THR,'6 Детали'); line(f'Шов упора {nm}',[(70,84),(104,150),(112,230),(92,312),(60,352)],5.3,1.1,THR,'6 Детали')
    def strap(nme,pts,off,w,th,m,c,n=90):                     # flat strap lying on the side of the horse
        p=np.array(pts,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; c_=spl(d,p,np.linspace(0,d[-1],n)); t=np.gradient(c_,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; nn=np.c_[-t[:,1],t[:,0]]; w_=np.linspace(-w/2,w/2,5); X=c_[:,:1]+nn[:,:1]*w_; s=c_[:,1:]+nn[:,1:]*w_; return grid(nme,M(side(X,s,top(X,s)+off)),m,c,thick=th*g,sub=1)
    strap(f'Путлище {nm} TPU',[(112,104),(116,170),(122,300),(126,420),(128,497)],7.6,27,4,TPU,'5 Ремни и стремена'); strap(f'Ремешок {nm} TPU',[(128,112),(160,142),(205,186),(240,220)],7.4,21,3.5,TP2,'5 Ремни и стремена'); strap(f'Шлёвка {nm}',[(186,165),(202,181)],11.5,30,3,TPU,'5 Ремни и стремена',n=12)
    for i_,x in enumerate((96,150)): strap(f'Приструга {i_+1} {nm} TPU',[(x,330),(x+3,420),(x+5,500)],-9,25,4,TPU,'5 Ремни и стремена',n=40)
    # stirrup iron
    o=side(np.array([128.]),np.array([497.]),top(np.array([128.]),np.array([497.]))+8)[0]; q=np.linspace(-.12,np.pi+.12,60); arch=np.stack([o[0]+60*np.cos(q),np.full(60,o[1]),o[2]-112+104*np.sin(q)**.8 if False else o[2]-112+104*np.abs(np.sin(q))**.75*np.sign(np.sin(q))],1); tube(f'Стремя, дуга {nm}',M(arch),5.2,STL,'5 Ремни и стремена',k=12,up=(0,1,0)); w=np.linspace(-62,62,16); tube(f'Стремя, подножка {nm}',M(np.stack([o[0]+w,np.full(16,o[1]),np.full(16,o[2]-118)],1)),21,TP2,'5 Ремни и стремена',k=16,flat=.32,up=(0,0,1))
    uu=np.linspace(.02,.70,150); tube(f'Строчка юбки {nm}',on_seat(uu,np.full(150,g*.965),.6),.9,THR,'6 Детали',k=8)
    # white reflector at the front, red ones behind, rivet
    edge_lamp(g,nm); u_=on_seat(np.array([.085]),np.array([g*.56]),1.)[0]; n_=on_seat(np.array([.085]),np.array([g*.56]),3.)[0]-u_; bpy.ops.mesh.primitive_uv_sphere_add(radius=.0062,location=Vector(u_/1000),segments=24,ring_count=12); r=bpy.context.object; r.name=f'Кнопка {nm}'; r.scale=(1,1,.45); r.rotation_euler=Vector(n_).to_track_quat('Z','Y').to_euler(); r.data.materials.append(STL); sc.collection.objects.unlink(r); link(r,'6 Детали')
# ---------------------------------------------------------------- cantle cover: wraps the top of the seat and goes down behind the cantle
vv=np.linspace(-1,1,NV); VO=.82; a=np.linspace(.715,1,40)
def pad_v(u): A_=np.interp(u,np.linspace(0,1,NU),ca); return ab(np.array([A_]),np.array([float(lim(A_)[0])+7.]))[1][0]
inner=np.array([VO+(pad_v(u)-VO)*(lambda t:t*t*(3-2*t))(min(max((u-.715)/.17,0),1)) for u in a]); top_=np.clip((a-.955)/.03,0,1); inner=inner*(1-top_)                       # above the pad both halves meet
for g in (1,-1):
    w=np.linspace(0,1,30); U=np.repeat(a[:,None],30,1); Vv=g*(inner[:,None]*(1-w)+VO*w); grid(f'Накладка луки {"правая" if g>0 else "левая"} PETG',on_seat(U,Vv,3.4),SIL,'3 Накладка луки',thick=3.2*g)
rim=on_seat(np.full(NV,1.),vv*VO,3.4); low=np.stack([451-26*np.abs(vv)**2.6,rim[:,1]*.955,64-29*np.abs(vv)**1.8],1); KN=rim+np.stack([15*(1-.35*np.abs(vv)**3),-3*vv,-10+0*vv],1); BK=np.concatenate([rim[None]+(KN-rim)[None]*(np.arange(5)/5)[:,None,None],KN[None]+(low-KN)[None]*np.linspace(0,1,35)[:,None,None]+np.sin(np.pi*np.linspace(0,1,35))[:,None,None]*np.array([3.,0,0])])
_N=lambda:normals(BK,np.stack([np.full((40,NV),80.),BK[...,1]*.5,np.full((40,NV),10.)],-1)); BN=_N()
def on_back(p,v,off): i=np.clip(p*39,0,38.99); j=np.clip((v+1)/2*(NV-1),0,NV-1.01); i0=i.astype(int); j0=j.astype(int); f=(i-i0)[...,None]; h=(j-j0)[...,None]; L=lambda G:(G[i0,j0]*(1-f)+G[i0+1,j0]*f)*(1-h)+(G[i0,j0+1]*(1-f)+G[i0+1,j0+1]*f)*h; return L(BK)+L(BN)*off
M1,M2,FW,CUT,SIDE=17.,13.,4.,9.,15.                                     # lens to upper edge, lens to lower edge, frame width, height of the outer end
def curved_lamp(g,nm):                                        # outline is drawn from the cover's own edges, then laid on the surface
    P_=lambda t:(5+34*np.array(t,float))/39; tt,vs_=np.meshgrid(np.linspace(.2,.84,14),np.linspace(.27,.85,18),indexing='ij'); Q_=on_back(P_(tt),g*vs_,0.).reshape(-1,3); o=Q_.mean(0); n=np.linalg.svd(Q_-o)[2][2]; n=n*np.sign(n[0]); et=unit(np.array([0,0,1.])-n*n[2]); eu=np.cross(et,n)*g
    ch=lambda P:np.stack([(P-o)@eu,(P-o)@et],-1); X2=ch(BK)     # chart: a runs outwards, b upwards, in mm
    def lay(ab,h):                                            # chart point -> point h mm above the cover
        ab=np.array(ab,float).reshape(-1,2); h=np.broadcast_to(np.array(h,float).reshape(-1),(len(ab),)); p=np.zeros(len(ab)); v=np.zeros(len(ab))
        for k in range(0,len(ab),400):
            d=((X2[None]-ab[k:k+400,None,None])**2).sum(-1).reshape(len(ab[k:k+400]),-1).argmin(1); p[k:k+400]=(d//NV)/39; v[k:k+400]=(d%NV)/(NV-1)*2-1
        f=lambda p,v:ch(on_back(p,v,0.))
        for _ in range(25):
            r=ab-f(p,v); e=.003; sp=np.where(p>.5,-e,e); sv=np.where(v>0,-e,e); Jp=(f(p+sp,v)-f(p,v))/sp[:,None]; Jv=(f(p,v+sv)-f(p,v))/sv[:,None]; dt=Jp[:,0]*Jv[:,1]-Jp[:,1]*Jv[:,0]; p=np.clip(p+.8*(r[:,0]*Jv[:,1]-r[:,1]*Jv[:,0])/dt,0,1); v=np.clip(v+.8*(Jp[:,0]*r[:,1]-Jp[:,1]*r[:,0])/dt,-1,1)
        er=np.linalg.norm(ab-f(p,v),axis=1).max(); assert er<.15,f'off the surface by {er:.2f} mm'; return on_back(p,v,h[:,None])
    sel=np.where(g*vv>=-.05)[0]; sel=sel[np.argsort(g*vv[sel])]; dn=lambda q,k:spl(np.linspace(0,1,len(q)),q,np.linspace(0,1,k))[:,0]
    cr_=np.stack([dn(ch(BK[5])[sel][:,i],400) for i in (0,1)],1); lo_=np.stack([dn(ch(BK[-1])[sel][:,i],400) for i in (0,1)],1)
    def off2(c,d): t=np.gradient(c,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; return c+np.c_[-t[:,1],t[:,0]]*d
    CO=off2(cr_,-M1); LO=off2(lo_,M2); base=lambda a:np.interp(a,LO[:,0],LO[:,1]); a_in=ch(on_back(np.array([.6]),np.array([g*.25]),0.))[0,0]
    q=np.c_[CO[:,0],CO[:,1]-base(CO[:,0])]; k0=np.argmax(q[:,0]>a_in); q=np.r_[[[a_in,np.interp(a_in,q[k0-1:k0+1,0],q[k0-1:k0+1,1])]],q[k0:]]; a_lim=ch(BK[-1])[sel][:,0].max()-SIDE; stop=(q[:,1]<CUT)|(q[:,0]>a_lim)|np.r_[False,np.diff(q[:,0])<.02]; stop[:8]=False; k1=np.argmax(stop); assert k1>20,'no outer end'; end=q[k1-1]; q=q[:k1]; print(f'#  outer end of the patch is {end[1]:.0f} mm high, {a_lim+SIDE-end[0]:.0f} mm from the side of the cover')
    L=np.linspace(0,1,50); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]/1.; top=np.stack([np.interp(L*d[-1],d,q[:,i]) for i in (0,1)],1); bot=np.c_[np.linspace(end[0],a_in,40),np.zeros(40)]; pg=np.r_[top,bot]                                   # sheared: the lower side is level here
    real=np.c_[pg[:,0],pg[:,1]+base(pg[:,0])]
    def grow(q,d): e=np.roll(q,-1,0)-q; e/=np.linalg.norm(e,axis=1)[:,None]; N=np.c_[-e[:,1],e[:,0]]; A_=np.roll(N,1,0); return q+d*(A_+N)/(1+(A_*N).sum(1))[:,None]          # clockwise outline, corners stay mitred
    ae=end[0]; nx=90; ax=np.linspace(a_in,ae,nx); tp=np.interp(ax,q[:,0],q[:,1]); Y=np.linspace(0,1,50)[:,None]*tp[None]; X=np.repeat(ax[None],50,0); ab=np.stack([X,Y+base(X)],-1).reshape(-1,2); P=lay(ab,0.); P1=lay(ab,1.); patch(f'красная угловая {nm}',P.reshape(50,nx,3),(P1-P).reshape(50,nx,3),skin(bo),RED); top=q
    edge=lay(real,0.); near=lambda P,C:np.linalg.norm(P[:,None]-C[None],axis=2).min(1); u_=near(edge[2:49],BK[5]); l_=near(edge[52:88],BK[-1]); print(f'#  lamp {nm}: lens {np.ptp(pg[:,0]):.0f} x {top[0,1]:.0f} mm; lens to the upper edge {u_.min():.1f}..{u_.max():.1f} mm, to the lower edge {l_.min():.1f}..{l_.max():.1f} mm')
bo=grid('Накладка луки, задняя часть PETG',BK,SIL,'3 Накладка луки',thick=-3,sub=0); ed=np.zeros(2*len(bo.data.edges),int); bo.data.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2)//NV; bo.data.attributes.new('sharp_edge','BOOLEAN','EDGE').data.foreach_set('value',(ed==5).all(1)); low=BK[-1]; bw=np.linspace(0,1,8)[:,None]; sharp(grid('Арка под накладкой TPU',low[None]+np.stack([-3-5*bw+0*vv[None],0*bw*vv[None],2-18*bw+0*vv[None]],-1),TPU,'3 Накладка луки',thick=4,sub=0))
curved_lamp(1,'правый'); curved_lamp(-1,'левый')
# ---------------------------------------------------------------- panels under the tree
for g,nm in ((1,'правая'),(-1,'левая')):
    M=(lambda P:P) if g>0 else mir; c_=spl(np.linspace(0,1,7),[(6,150,-62),(50,112,-28),(120,92,-36),(210,98,-40),(300,122,-36),(365,112,-20),(402,78,-2)],np.linspace(0,1,70)); tube(f'Подушка нижняя {nm} TPU',M(c_),np.interp(np.linspace(0,1,70),[0,.1,.35,.7,.9,1],[16,25,31,36,31,18]),TP2,'7 Нижние подушки',k=28,flat=.62)
c_=spl(np.linspace(0,1,11),[(262,158,-34),(312,174,-34),(362,170,-21),(403,143,0),(428,84,25),(435,0,34),(428,-84,25),(403,-143,0),(362,-170,-21),(312,-174,-34),(262,-158,-34)],np.linspace(0,1,150)); rr=np.interp(np.linspace(0,1,150),[0,.12,.3,.5,.7,.88,1],[8,19,25,25,25,19,8]); ROLL={}; CH=50.                                                        # half width of the channel over the spine
for g in (1,-1):
    q_=(c_[:,1]*g>CH)&((np.arange(150)<75) if g>0 else (np.arange(150)>=75)); C_=c_[q_]; r_=rr[q_].copy(); e_=np.clip((np.abs(C_[:,1])-CH)/5,0,1); r_*=.80+.20*e_; ROLL[g]=sharp(tube(f'Задний валик {"правый" if g>0 else "левый"} TPU',C_,r_,TPU,'7 Нижние подушки',k=28,flat=1.05),.45)
for g in (1,-1):
    k=np.arange(150); t=k/149; sel=(c_[:,1]*g>74)&(c_[:,0]>372); C=c_[sel]; out=C-np.array([330,0,0]); out[:,2]=18; out/=np.linalg.norm(out,axis=1)[:,None]; C=C if abs(C[0,1])<abs(C[-1,1]) else C[::-1]; L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; O_=C-np.array([330,0,0]); O_[:,2]=14; O_-=T*(O_*T).sum(1)[:,None]; O_/=np.linalg.norm(O_,axis=1)[:,None]; U_=np.cross(T,O_); U_*=np.sign(U_[:,2])[:,None]; ny,nx=13,70; y_=np.linspace(-1,1,ny)[:,None]; x_=np.linspace(0,1,nx)[None]; a=14-6*y_+(L_[-1]-28)*x_+0*y_; ip=lambda G:np.stack([np.interp(a,L_,G[:,q_]) for q_ in range(3)],-1); f_=y_*7./26; N_=ip(O_)*np.cos(f_)[...,None]+ip(U_)*np.sin(f_)[...,None]; patch(f'красная полоса {"правая" if g>0 else "левая"}',ip(C)+N_*25,N_,skin(ROLL[g]),RED)
# ---------------------------------------------------------------- the real tree and how well it is covered
tree=[]
for n in ('105_head','107_mid','103_seat','281_inserts','592_cantle_body','594_cantle_sides','401_strip','117_points'):
    bpy.ops.wm.stl_import(filepath=f'{S}/v6/p2/{n}.stl'); o=bpy.context.object; o.data.transform(Matrix.Scale(.001,4)); o.name='Ленчик '+n; o.data.materials.clear(); o.data.materials.append(TREE); [c.objects.unlink(o) for c in list(o.users_collection)]; link(o,'9 Ленчик внутри'); tree.append(o)
def bvh(names):
    V=[];F=[]
    for n in names: me=bpy.data.objects[n].data; k=len(V); V+=[v.co.copy() for v in me.vertices]; F+=[[k+i for i in p.vertices] for p in me.polygons]
    return BVHTree.FromPolygons(V,F)
cover=bvh([o.name for c in ('1 Сиденье','2 Крылья','3 Накладка луки','7 Нижние подушки') for o in COL[c].objects if 'кант' not in o.name and 'соты' not in o.name]); tot=bad=0; where={}
for o in tree:
    vv_=o.data.vertices; step=max(1,len(vv_)//900)
    for v in (vv_[i] for i in range(0,len(vv_),step)):
        tot+=1; d=Vector((.15*(1 if v.co.x>.2 else -1),(.9 if v.co.y>0 else -.9),.55)).normalized(); ok=cover.ray_cast(v.co,d)[0] is not None and cover.ray_cast(v.co,Vector((0,0,1)))[0] is not None
        if not ok: bad+=1; where[o.name]=where.get(o.name,0)+1
print(f'#honeycomb cells {cells}; tree points hidden under the saddle {100*(1-bad/tot):.1f} % of {tot}; showing: {where}')
cb=bvh([o.name for o in COL['3 Накладка луки'].objects if 'задняя' in o.name]); dd=[]; miss=0
for o in tree:
    if 'cantle' not in o.name: continue
    for v in list(o.data.vertices)[::3]:
        if v.co.x<.36: continue
        h=cb.ray_cast(v.co,Vector((1,0,0))); b_=cb.ray_cast(v.co,Vector((-1,0,0)))
        if h[0] is not None: dd.append(h[3]*1000); ww=(dd[-1],tuple((v.co*1000).to_tuple(0)),o.name) if dd[-1]<=min(dd) else ww
        elif b_[0] is not None: miss+=1
print(f'#cantle of the tree behind the cover: {len(dd)} points, nearest {min(dd):.1f} mm, sticking out {miss}; nearest at {ww}')
allb=bvh([o.name for c in COL if c[0] in '123567' for o in COL[c].objects if o.type=='MESH']+[o.name for o in COL['4 Отражатели'].objects if 'Рамка' in o.name]); tb=bvh([o.name for o in tree])
for nm,Pw,nf in EL:
    for w_,d in (('straight ahead',(-1,0,0)),('30 deg left',(-.866,-.5,0)),('30 deg right',(-.866,.5,0)),('from the side',(0,1 if nm=='правое' else -1,0))):
        d=Vector(d); ok=[nf@np.array(d)>.1 and allb.ray_cast(Vector((p+nf*1.5)/1000),d)[0] is None for p in Pw]; print(f'#  front lamp {nm}, seen {w_}: {100*np.mean(ok):.0f} %, area factor {max(0,nf@np.array(d)):.2f}')
    me=bpy.data.objects[f'Утолщение под отражатель {nm} TPU'].data; print(f'#  swelling {nm} to the tree: {min(tb.find_nearest(v.co)[3] for v in me.vertices)*1000:.1f} mm')
pts=np.array([o.matrix_world@Vector(c) for c_n,c_ in COL.items() if c_n[0] not in '59' for o in c_.objects for c in o.bound_box]); print('#saddle size without stirrups, mm:',(np.ptp(pts,axis=0)*1000).round())
# ---------------------------------------------------------------- studio and views
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.018,.022,.028,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.
for loc,rot,size,e in (((-.9,-1.0,1.1),(.2,-.02,.0),.9,30),((.9,1.1,1.2),(.2,0,0),1.0,24),((1.3,-.7,.5),(.35,0,.05),.5,20),((.2,0,1.7),(.2,0,0),1.2,13),((-1.1,.6,.1),(.1,0,-.2),.5,10)):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=size; o=bpy.data.objects.new('Свет',l); o.location=loc; o.rotation_euler=(Vector(rot)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); link(o,'99 Свет')
sc.render.engine='BLENDER_EEVEE'; sc.view_settings.view_transform='Khronos PBR Neutral'; sc.render.resolution_x,sc.render.resolution_y=1500,1150; cd=bpy.data.cameras.new('c'); cd.lens=60; co=bpy.data.objects.new('Камера',cd); link(co,'99 Свет'); sc.camera=co; COL['9 Ленчик внутри'].hide_render=True
def shot(n,d,t,r): d=Vector(d).normalized(); co.matrix_world=Matrix.Translation(Vector(t)-d*r)@d.to_track_quat('-Z','Y').to_matrix().to_4x4(); sc.render.filepath=f'{OUT}/{n}.png'; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/saddle.blend'); print('#saved')
