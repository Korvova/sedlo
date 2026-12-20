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
TPU=mat('TPU чёрный',(.0065,.007,.008),.46,coat=.10); TP2=mat('TPU графит',(.015,.016,.018),.60); HEX=mat('TPU соты',(.011,.0115,.013),.50); DK=mat('Основа под сотами',(.004,.004,.005),.9); KNEE=mat('TPU глянец',(.010,.011,.012),.22,coat=.5); SIL=mat('PETG серебро',(.62,.63,.65),.30,me=.85); RED=mat('Отражатель красный',(.85,.004,.003),.35,em=1.1); WHT=mat('Отражатель белый',(.85,.94,1),.35,em=1.6); THR=mat('Строчка',(.11,.115,.12),.7); STL=mat('Сталь',(.55,.56,.58),.25,me=1); TREE=mat('Ленчик',(.10,.22,.42),.5)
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
grid('Сиденье, основа TPU',SEATP,TPU,'1 Сиденье',thick=5)
def on_seat(u,v,off=0.):                                      # u,v in 0..1 / -1..1 -> point on the seat, off along the normal
    a=np.clip(np.array(u)*(NU-1),0,NU-1.001); b=np.clip((np.array(v)+1)/2*(NV-1),0,NV-1.001); i=a.astype(int); j=b.astype(int); f=(a-i)[...,None]; g=(b-j)[...,None]; L=lambda G:(G[i,j]*(1-f)+G[i+1,j]*f)*(1-g)+(G[i,j+1]*(1-f)+G[i+1,j+1]*f)*g; n=L(SN); n/=np.linalg.norm(n,axis=-1)[...,None]; return L(SEATP)+n*np.array(off)[...,None] if np.ndim(off) else L(SEATP)+n*off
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
    def patch(nme,U,Vv,off,m,c,n=24): a=np.linspace(0,1,n); w=np.linspace(-1,1,5); cu_=np.interp(a,np.linspace(0,1,len(U)),U); cv=np.interp(a,np.linspace(0,1,len(Vv)),[q[0] for q in Vv]); hw=np.interp(a,np.linspace(0,1,len(Vv)),[q[1] for q in Vv])*np.sqrt(np.clip(1-(2*a-1)**8,0,1)); return grid(nme,on_seat(np.repeat(cu_[:,None],5,1),g*(cv[:,None]+hw[:,None]*w),off),m,c,thick=2*g,sub=1,flip=False)
    patch(f'Отражатель белый {nm}',[.035,.10,.175],[(.80,.010),(.843,.023),(.882,.011)],2.4,WHT,'4 Отражатели'); u_=on_seat(np.array([.085]),np.array([g*.56]),1.)[0]; n_=on_seat(np.array([.085]),np.array([g*.56]),3.)[0]-u_; bpy.ops.mesh.primitive_uv_sphere_add(radius=.0062,location=Vector(u_/1000),segments=24,ring_count=12); r=bpy.context.object; r.name=f'Кнопка {nm}'; r.scale=(1,1,.45); r.rotation_euler=Vector(n_).to_track_quat('Z','Y').to_euler(); r.data.materials.append(STL); sc.collection.objects.unlink(r); link(r,'6 Детали')
# ---------------------------------------------------------------- cantle cover: wraps the top of the seat and goes down behind the cantle
vv=np.linspace(-1,1,NV); VO=.82; a=np.linspace(.715,1,40)
def pad_v(u): A_=np.interp(u,np.linspace(0,1,NU),ca); return ab(np.array([A_]),np.array([float(lim(A_)[0])+7.]))[1][0]
inner=np.array([VO+(pad_v(u)-VO)*(lambda t:t*t*(3-2*t))(min(max((u-.715)/.17,0),1)) for u in a]); top_=np.clip((a-.955)/.03,0,1); inner=inner*(1-top_)                       # above the pad both halves meet
for g in (1,-1):
    w=np.linspace(0,1,30); U=np.repeat(a[:,None],30,1); Vv=g*(inner[:,None]*(1-w)+VO*w); grid(f'Накладка луки {"правая" if g>0 else "левая"} PETG',on_seat(U,Vv,3.4),SIL,'3 Накладка луки',thick=3.2*g)
rim=on_seat(np.full(NV,1.),vv*VO,3.4); low=np.stack([451-26*np.abs(vv)**2.6,rim[:,1]*.955,44-4*np.abs(vv)**2],1); w=np.linspace(0,1,40)[:,None,None]; e_=1-(1-w)**2.2; BK=rim[None]*(1-w)+low[None]*w; BK[...,0]+=(17*np.sin(np.pi*w[...,0]**.55)*(1-.35*np.abs(vv)[None]**3)); BK[...,2]+=2.5*np.sin(np.pi*np.clip(w[...,0]/.16,0,1)); grid('Накладка луки, задняя часть PETG',BK,SIL,'3 Накладка луки',thick=-3)
BN=normals(BK,np.stack([np.full((40,NV),80.),BK[...,1]*.5,np.full((40,NV),10.)],-1))
def on_back(p,v,off): i=np.clip(p*39,0,38.99); j=np.clip((v+1)/2*(NV-1),0,NV-1.01); i0=i.astype(int); j0=j.astype(int); f=(i-i0)[...,None]; h=(j-j0)[...,None]; L=lambda G:(G[i0,j0]*(1-f)+G[i0+1,j0]*f)*(1-h)+(G[i0,j0+1]*(1-f)+G[i0+1,j0+1]*f)*h; return L(BK)+L(BN)*off
for g in (1,-1):
    n=26; a_=np.linspace(0,1,n)[:,None]; w=np.linspace(-1,1,5)[None]; env=np.sqrt(np.clip(1-(2*a_-1)**8,0,1)); grid(f'Отражатель красный верхний {"правый" if g>0 else "левый"}',on_back(.10+.74*a_+0*w,g*(.80+.06*a_+w*(.05+.035*a_)*env),4.4),RED,'4 Отражатели',thick=-2*g)
# ---------------------------------------------------------------- panels under the tree
for g,nm in ((1,'правая'),(-1,'левая')):
    M=(lambda P:P) if g>0 else mir; c_=spl(np.linspace(0,1,7),[(6,150,-62),(50,112,-28),(120,92,-36),(210,98,-40),(300,122,-36),(365,112,-20),(402,78,-2)],np.linspace(0,1,70)); tube(f'Подушка нижняя {nm} TPU',M(c_),np.interp(np.linspace(0,1,70),[0,.1,.35,.7,.9,1],[16,25,31,36,31,18]),TP2,'7 Нижние подушки',k=28,flat=.62)
c_=spl(np.linspace(0,1,11),[(262,158,-34),(312,172,-28),(362,168,-12),(403,142,8),(428,84,24),(435,0,30),(428,-84,24),(403,-142,8),(362,-168,-12),(312,-172,-28),(262,-158,-34)],np.linspace(0,1,150)); rr=np.interp(np.linspace(0,1,150),[0,.12,.3,.5,.7,.88,1],[8,19,25,25,25,19,8]); tube('Задний валик TPU',c_,rr,TPU,'7 Нижние подушки',k=28,flat=1.05)
for g in (1,-1):
    k=np.arange(150); t=k/149; sel=(t>.655)&(t<.845) if g<0 else (t>.155)&(t<.345); C=c_[sel]; out=C-np.array([330,0,0]); out[:,2]=18; out/=np.linalg.norm(out,axis=1)[:,None]; tube(f'Отражатель красный нижний {"правый" if g>0 else "левый"}',C+out*(rr[sel]-1.2)[:,None],np.interp(np.linspace(0,1,sel.sum()),[0,.15,.85,1],[1.5,5,5,1.5]),RED,'4 Отражатели',k=10)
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
pts=np.array([o.matrix_world@Vector(c) for c_n,c_ in COL.items() if c_n[0] not in '59' for o in c_.objects for c in o.bound_box]); print('#saddle size without stirrups, mm:',(np.ptp(pts,axis=0)*1000).round())
# ---------------------------------------------------------------- studio and views
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.018,.022,.028,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.
for loc,rot,size,e in (((-.9,-1.0,1.1),(.2,-.02,.0),.9,30),((.9,1.1,1.2),(.2,0,0),1.0,24),((1.3,-.7,.5),(.35,0,.05),.5,20),((.2,0,1.7),(.2,0,0),1.2,13),((-1.1,.6,.1),(.1,0,-.2),.5,10)):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=size; o=bpy.data.objects.new('Свет',l); o.location=loc; o.rotation_euler=(Vector(rot)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); link(o,'99 Свет')
sc.render.engine='BLENDER_EEVEE'; sc.view_settings.view_transform='Khronos PBR Neutral'; sc.render.resolution_x,sc.render.resolution_y=1500,1150; cd=bpy.data.cameras.new('c'); cd.lens=60; co=bpy.data.objects.new('Камера',cd); link(co,'99 Свет'); sc.camera=co; COL['9 Ленчик внутри'].hide_render=True
def shot(n,d,t,r): d=Vector(d).normalized(); co.matrix_world=Matrix.Translation(Vector(t)-d*r)@d.to_track_quat('-Z','Y').to_matrix().to_4x4(); sc.render.filepath=f'{OUT}/{n}.png'; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/saddle.blend'); print('#saved')
