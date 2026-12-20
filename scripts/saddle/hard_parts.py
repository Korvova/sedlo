# hard PETG parts that hold the saddle on the tree, soft TPU blocks shaped to the tree, straps printed on edge as a snake
import sys, json, numpy as np
S=sys.argv[sys.argv.index('--')+1]; src=open(S+'/scripts/saddle18.py',encoding='utf-8').read(); exec(src[:src.index("# ---------------------------------------------------------------- the real tree and how well")])
sf=open(S+'/scripts/soft4.py',encoding='utf-8').read(); exec(sf[sf.index("def cylinder("):sf.index("MP=mat(")]); exec(sf[sf.index("def flat2d("):sf.index("JK=A0")])
fl=open(S+'/scripts/flat1.py',encoding='utf-8').read(); exec(fl[fl.index("def box(Q)"):fl.index("def skirt_grid(")])
O=OUT+'/'; STAT={}; BAD=[]; PE=mat('PETG серый',(.35,.36,.38),.4); SO=mat('TPU мягкий блок',(.05,.055,.062),.6); dg=lambda:bpy.context.evaluated_depsgraph_get()
def real(o):                                                 # the part with its thickness, as a plain mesh
    m=bpy.data.meshes.new_from_object(o.evaluated_get(dg())); n=bpy.data.objects.new(o.name+' ',m); sc.collection.objects.link(n); return n
def flatsave(o,fn,turn=True):                                # keep the place in the saddle, export a copy standing on the bed
    c=o.copy(); c.data=o.data.copy(); sc.collection.objects.link(c); V=np.array([v.co for v in c.data.vertices])*1000
    if turn: t=np.radians(box(V[:,:2])[2]); a,b=np.cos(t),np.sin(t); V[:,:2]=V[:,:2]@np.array([[a,-b],[b,a]])
    V[:,:2]-=(V[:,:2].min(0)+V[:,:2].max(0))/2; V[:,2]-=V[:,2].min()
    for v,p in zip(c.data.vertices,V): v.co=p/1000
    c.data.update(); save(c,fn); bpy.data.objects.remove(c)
TR={}; TV=[]; TF=[]
for n in ('105_head','107_mid','103_seat','281_inserts','595_cantle_body','596_cantle_cover','594_cantle_sides','401_strip','402_plates','404_backing','302_spacers_top','303_spacers_bottom','119_fixings','117_points'):
    bpy.ops.wm.stl_import(filepath=f'{S}/v6/r7/{n}.stl'); o=bpy.context.object; k=len(TV); TV+=[Vector(v.co)/1000 for v in o.data.vertices]; TF+=[[k+i for i in p.vertices] for p in o.data.polygons]; bpy.data.objects.remove(o)
TB_=BVHTree.FromPolygons(TV,TF)
def closed2(nm,P0,P1,m,col):
    a,b=P0.shape[:2]; k=a*b; i=np.arange(k).reshape(a,b); f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); F=f[:,::-1].tolist()+(f+k).tolist(); r=np.r_[i[0,:],i[1:,-1],i[-1,-2::-1],i[-2:0:-1,0]]
    for x,y in zip(r,np.r_[r[1:],r[:1]]): F.append([int(x),int(y),int(y+k),int(x+k)])
    me=bpy.data.meshes.new(nm); me.from_pydata((np.r_[P0.reshape(-1,3),P1.reshape(-1,3)]/1000).tolist(),[],F); b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); me.materials.append(m); return link(bpy.data.objects.new(nm,me),col)
def block_(x,y,z,c): bpy.ops.mesh.primitive_cube_add(size=1,location=Vector(c)/1000); o=bpy.context.object; o.scale=(x/1000,y/1000,z/1000); bpy.ops.object.transform_apply(location=True,rotation=False,scale=True); return o
# ------------------------------------------------ 601 cantle cover in two halves
B=[b for b in json.load(open(S+'/v6/r7/bolts.json')) if b['g']=='I' and abs(b['p'][1])<60]; POST=36.; outer=skin(bo); BS=[]; CS=[]
for b in B:
    p=np.array(b['p']); n=np.array(b['n']); q=p-n*b['nut']; h=outer.ray_cast(Vector(q/1000),Vector(-n)); d_in=h[3]*1000; h2=outer.ray_cast(Vector((q-n*(d_in+1.))/1000),Vector(-n)); d_out=d_in+1.+h2[3]*1000; ax=-n; dn_=np.array([0,0,-1.]); dn_=dn_-ax*(dn_@ax); dn_/=np.linalg.norm(dn_); c7=q+ax*(POST-7.); BS.append((q,ax,9.5,POST-14,d_in+3.,48)); CS.append([(q,ax,6.7,POST-30,POST+.4),(c7,dn_,1.75,0,14),(c7,dn_,3.5,8.7,16)]); low_z=(q+ax*POST)[2]-9.5; print(f'#post at y {p[1]:.0f}: cover wall {d_in:.1f}..{d_out:.1f} mm behind the cantle, socket bottom at z {low_z:.1f}, lower edge of the cover there at z {np.interp(abs(p[1]),np.abs(BK[-1][NV//2:,1]),BK[-1][NV//2:,2]):.1f}')
def state(me):                                              # open edges after welding, volume in cm3
    b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-7); n=sum(not e.is_manifold for e in b.edges); v=abs(b.calc_volume())*1e6; b.free(); return n,v
def prepare(o): b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.triangulate(b,faces=b.faces); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free(); return o
def step(o,t,op):                                            # tries again with a shift of a few microns until the result is sound
    n0,v0=state(o.data); nt,vt=state(t.data); best=None; nm=t.name; L0=t.location.copy()
    for k,(dx,dy,dz) in enumerate(((0,0,0),(7,-5,6),(-11,8,-9),(17,13,-15),(-23,-19,21),(31,-27,29))):
        t.location=L0+Vector((dx,dy,dz))*1e-6; bpy.context.view_layer.update()
        for solver in ('MANIFOLD','EXACT'):
            m=o.modifiers.new('b','BOOLEAN'); m.operation=op; m.solver=solver; m.object=t; me=bpy.data.meshes.new_from_object(o.evaluated_get(dg())); o.modifiers.remove(m); n,v=state(me); fine=v>v0*.999 if op=='UNION' else v<v0*1.001 and v>v0*.3
            if fine and (best is None or n<best[0]): best=(n,v,me,k,solver)
            if best and best[0]==0: break
        if best and best[0]==0: break
    assert best,f'{nm}: no usable result'; o.data=best[2]; bpy.data.objects.remove(t); print(f'#     {op[:5]} {nm[:26]:26} tool open {nt}; open {best[0]}, {v0:.1f} -> {best[1]:.1f} cm3, try {best[3]+1} {best[4]}'); return o
LINES={}
for nm in ('правый','левый'):
    o=bpy.data.objects['Ткань: красная угловая '+nm]; V=np.array([v.co for v in o.data.vertices])*1000; m_=(50+90)*2-4; L=V[-m_:]; L=np.r_[L,L[:1]]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]; cnt=(90,49,89,48); st_=np.r_[0,np.cumsum(cnt)]; LINES[nm]=[(lambda q:(lambda e:np.stack([np.interp(np.linspace(0,e[-1],max(8,int(e[-1]/3))),e,q[:,i]) for i in range(3)],1))(np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]))(L[x:y+1]) for x,y in zip(st_,st_[1:])]
HALVES=[]
for g,nm,w in ((1,'правый','правая'),):
    k=np.where(vv*g>-.06)[0]; bk=BK[:,k]; a_=grid('back',bk,SIL,'tmp',thick=-3,sub=0); c1=prepare(real(a_)); bpy.data.objects.remove(a_); c1.name='601 '+w; q=rim[k]+(BK[1][k]-rim[k])*.15; bd=tube('bead',q,2.3,SIL,'tmp',k=10); ua=np.linspace(.715,1,64); iv=np.array([VO+(pad_v(u)-VO)*(lambda t:t*t*(3-2*t))(min(max((u-.715)/.17,0),1)) for u in ua])*(1-np.clip((ua-.955)/.03,0,1)); iv=np.minimum(iv,VO-.012); wq=np.linspace(0,1,44); Uq=np.repeat(ua[:,None],44,1); Vq=g*(iv[:,None]*(1-wq)+VO*wq); sd_=closed2('side',on_seat(Uq,Vq,3.4),on_seat(Uq,Vq,.25),SIL,'tmp'); prepare(sd_)
    c1=step(c1,bd,'UNION'); c1=step(c1,sd_,'UNION')
    for b,z in zip(B,BS):
        if b['p'][1]*g>0:                                     # the socket is trimmed flush with the outer face before it is joined
            kk=np.where((vv*g>.02)&(vv*g<.72))[0]; O0=BK[16:,kk]+BN[16:,kk]*2.6; O0=np.concatenate([O0,O0[-1:]+(O0[-1:]-O0[-2:-1])*7]); O1=O0+np.concatenate([BN[16:,kk],BN[-1:,kk]])*34; x=step(cylinder(*z),prepare(closed2('outside',O0,O1,SIL,'tmp')),'DIFFERENCE'); x.name='socket'; c1=step(c1,x,'UNION')
    c1=step(c1,block_(400,400,600,(300,-g*(200-.1),100)),'DIFFERENCE')
    for b,z in zip(B,CS):
        if b['p'][1]*g>0:
            for y in z: c1=step(c1,cylinder(*y),'DIFFERENCE')
    
    for q in LINES[nm]: c1=step(c1,tube('line',q,.8,RED,'tmp',k=8),'DIFFERENCE')
    c1.name=f'601 Накладка луки {w} PETG'; c1.data.materials.clear(); c1.data.materials.append(SIL); [u.objects.unlink(c1) for u in list(c1.users_collection)]; link(c1,'H Накладка и крепёж PETG'); flatsave(c1,'601_nakladka_'+('R' if g>0 else 'L')); HALVES.append(c1)
    c2_=c1.copy(); c2_.data=c1.data.copy(); [setattr(v,'co',(v.co.x,-v.co.y,v.co.z)) for v in c2_.data.vertices]; c2_.data.flip_normals(); c2_.name='601 Накладка луки левая PETG'; link(c2_,'H Накладка и крепёж PETG'); flatsave(c2_,'601_nakladka_L')
# 604 splice plate glued inside across the middle line
z=np.linspace(0,1,24); P0=[]
for t in z: i=8+t*26; P0.append([BK[int(i),NV//2+int(x)]+np.array([-.15,0,0]) for x in np.linspace(-9,9,13)])
P0=np.array(P0); sp=grid('604 Планка накладки PETG',P0,PE,'H Накладка и крепёж PETG',thick=0,sub=0); P1=P0-np.array([3.,0,0]); bpy.data.objects.remove(sp); sp=closed2('604 Планка накладки PETG',P0,P1,PE,'H Накладка и крепёж PETG'); flatsave(sp,'604_planka')
# ------------------------------------------------ 603 posts, 602 blocks under the flap
def post(): o=cylinder((0,0,0),(0,0,1),6.5,0,POST,48); T=[cylinder((0,0,0),(0,0,1),1.75,-1,20),block_(5.8,14,2.7,(0,4.1,4.35)),cylinder((0,0,POST-7),(0,-1,0),1.75,-1,9),block_(5.8,2.7,11.,(0,-3.4,POST-4.5))]; return boo(o,T,'DIFFERENCE')
ps=post(); ps.data.transform(ps.matrix_basis); ps.matrix_basis=Matrix.Identity(4); ps.name='603 Стойка PETG'; ps.data.materials.append(PE); flatsave(ps,'603_stoyka',turn=False)
for b in B:
    q=Vector(b['p'])/1000-Vector(b['n'])*(b['nut']/1000); c=ps.copy(); Zv=-Vector(b['n']); Yv=Vector((0,0,1))-Zv*Zv.z; Yv.normalize(); Xv=Yv.cross(Zv); c.matrix_world=Matrix.Translation(q)@Matrix((Xv,Yv,Zv)).transposed().to_4x4(); link(c,'H Накладка и крепёж PETG')
bpy.data.objects.remove(ps); MJ=json.load(open(S+'/metal.json')); F1,F2=np.array(MJ['F'][0]),np.array(MJ['F'][1]); nL=np.array(MJ['nL']); dF=F2-F1; LF2=np.linalg.norm(dF); HB=10.
bl=boo(block_(LF2+24,24,HB,(0,0,HB/2)),[cylinder((x,0,0),(0,0,1),2.25,-1,HB+1) for x in (-LF2/2,LF2/2)],'DIFFERENCE'); bl.data.materials.append(PE); flatsave(bl,'602_podkladka')
for g in (1,-1):
    m=np.array([1,g,1]); X=Vector(dF*m/LF2); Z=Vector(nL*m); Y=Z.cross(X); R=Matrix((X,Y,Z)).transposed().to_4x4(); c=bl.copy(); c.name=f'602 Подкладка {"правая" if g>0 else "левая"} PETG'; c.matrix_world=Matrix.Translation(Vector((F1+F2)/2*m)/1000)@R; link(c,'H Накладка и крепёж PETG')
bpy.data.objects.remove(bl)
# ------------------------------------------------ 531 knee block, flat back with a sewing flange
sg=np.linspace(60,360,301); pp=side(np.full(301,34.),sg,10.*np.ones(301)); cs=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pp,axis=0),axis=1))]; flat_s=lambda s:np.interp(s,sg,cs)-np.interp(212,sg,cs)
def knee(ext,n=96): q=np.linspace(0,2*np.pi,n,endpoint=False); a=50*np.cos(q)*(1+.10*np.sin(q)); b=112*np.sin(q); X=34+a*math.cos(.30)+b*math.sin(.30)*.35; P=np.c_[X-34,-flat_s(212+b)]; t=np.roll(P,-1,0)-np.roll(P,1,0); t/=np.linalg.norm(t,axis=1)[:,None]; N=np.c_[t[:,1],-t[:,0]]; N*=np.sign((N*P).sum(1).mean()); return P+N*ext
Pk=knee(0.); T=np.linspace(0,1,22)[1:]; zt=lambda t:1.2+26*(1-t**2.6)**.75; nk=len(Pk); V=[[0,0,zt(0.)]]; 
for t in T: V+=np.c_[Pk*t,np.full(nk,zt(t))].tolist()
V+=np.c_[Pk,np.zeros(nk)].tolist(); F=[[0,1+i,1+(i+1)%nk] for i in range(nk)]; R_=len(T)+1
for r_ in range(R_-1): F+=[[1+r_*nk+i,1+(r_+1)*nk+i,1+(r_+1)*nk+(i+1)%nk,1+r_*nk+(i+1)%nk] for i in range(nk)]
F.append([1+(R_-1)*nk+i for i in range(nk)]); me=bpy.data.meshes.new('k'); me.from_pydata((np.array(V)/1000).tolist(),[],F); b_=bmesh.new(); b_.from_mesh(me); bmesh.ops.recalc_face_normals(b_,faces=b_.faces); b_.to_mesh(me); b_.free(); kn=link(bpy.data.objects.new('531',me),'tmp'); kn.data.materials.append(KNEE)
g_=knee(4.5); g2=knee(5.5); ring_=flat2d('r',[tuple(p) for p in g2],[[tuple(p) for p in g_]],.8,3.,'tmp',KNEE); kn=boo(boo(kn,[flat2d('f',[tuple(p) for p in knee(10.)],[],0.,1.2,'tmp',KNEE)],'UNION'),[ring_],'DIFFERENCE'); flatsave(kn,'531_upor_R'); km=kn.copy(); km.data=kn.data.copy(); [setattr(v,'co',(-v.co.x,v.co.y,v.co.z)) for v in km.data.vertices]; km.data.flip_normals(); flatsave(km,'531_upor_L'); bpy.data.objects.remove(km)
# ------------------------------------------------ soft blocks: every ring is pulled in where the tree, the skirts, the flaps or the cover are in the way
OB=[]; SV=[]; SF=[]
for n in ['Сиденье, основа TPU','Крыло правое TPU','Крыло левое TPU','Накладка луки, задняя часть PETG','Накладка луки правая PETG','Накладка луки левая PETG','Арка под накладкой TPU']:
    e=bpy.data.objects[n].evaluated_get(dg()); m=e.to_mesh(); k=len(SV); SV+=[v.co.copy() for v in m.vertices]; SF+=[[k+i for i in p.vertices] for p in m.polygons]; e.to_mesh_clear()
SB=BVHTree.FromPolygons(SV,SF)
def soft(nm,C,r,flat,g,k=60,more=()):
    C=np.array(C,float)*np.array([1,g,1]); t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; a=np.cross(t,(0,0,1)); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(a,t); q=np.linspace(0,2*np.pi,k,endpoint=False); D_=np.cos(q)[None,:,None]*a[:,None]+np.sin(q)[None,:,None]*b[:,None]*flat; R=np.linalg.norm(D_,axis=2)*np.broadcast_to(r,(len(C),))[:,None]; D_/=np.linalg.norm(D_,axis=2)[...,None]; cutn=0; inside=0; R0=R.copy(); HIT=np.full(R.shape,1e9)
    for i in range(len(C)):
        for j in range(k):
            for tr,cl in ((TB_,1.6),(SB,.6))+tuple((m_,1.) for m_ in more):
                h=tr.ray_cast(Vector(C[i]/1000),Vector(D_[i,j]),(R0[i,j]+9.)/1000)
                if h[0] is not None: HIT[i,j]=min(HIT[i,j],max(h[3]*1000-cl,2.5))
    def low(H): H=np.minimum(H,np.minimum(np.roll(H,1,1),np.roll(H,-1,1))); return np.minimum(H,np.minimum(np.r_[H[:1],H[:-1]],np.r_[H[1:],H[-1:]]))
    LIM=low(HIT); R=np.minimum(R0,LIM); W=(LIM<R0-.2).astype(float)
    for _ in range(9): W=np.maximum(W,np.maximum(np.roll(W,1,1),np.roll(W,-1,1))*.9); W=np.maximum(W,np.maximum(np.r_[W[:1],W[:-1]],np.r_[W[1:],W[-1:]])*.9)
    for _ in range(45): A1=(R*2+np.roll(R,1,1)+np.roll(R,-1,1)+np.r_[R[:1],R[:-1]]+np.r_[R[1:],R[-1:]])/6; R=np.minimum(np.minimum(R+(A1-R)*W,LIM),R0)
    V=(C[:,None]+D_*R[...,None]); print(f'#   {nm}: pulled in at {100*(R<R0-.3).mean():.0f} % of the surface, up to {(R0-R).max():.0f} mm, thinnest radius {R[4:-4].min():.0f} mm'); return V
def closed(nm,V,col):
    n,k=V.shape[:2]; F=[[i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j] for i in range(n-1) for j in range(k)]+[list(range(k))[::-1],[(n-1)*k+j for j in range(k)]]; me=bpy.data.meshes.new(nm); me.from_pydata((V.reshape(-1,3)/1000).tolist(),[],F); b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); me.materials.append(SO); return link(bpy.data.objects.new(nm,me),col)
def pockets(o):
    t=BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons]); n=0
    for b in json.load(open(S+'/v6/r7/bolts.json')):
        q=np.array(b['p'])-np.array(b['n'])*b['nut']; c=cylinder(q,-np.array(b['n']),6.6,-1.,b['l']-b['nut']+3.5,24); M_=c.matrix_world.copy(); bpy.context.view_layer.update(); M_=c.matrix_world; tt=BVHTree.FromPolygons([M_@v.co for v in c.data.vertices],[list(p.vertices) for p in c.data.polygons])
        if t.overlap(tt): o=step(o,c,'DIFFERENCE'); n+=1
        else: bpy.data.objects.remove(c)
    print(f'#   {o.name}: {n} pockets for screw ends'); return o
for g,s,w in ((1,'R','правый'),(-1,'L','левый')):
    q_=(c_[:,1]*g>CH)&((np.arange(150)<75) if g>0 else (np.arange(150)>=75)); C_=c_[q_]*np.array([1,g,1]); r_=rr[q_]*(.80+.20*np.clip((np.abs(c_[q_][:,1])-CH)/5,0,1)); o=closed(f'551 Валик задний {w} TPU',soft(f'551 {w}',C_,r_,1.05,g),'W Мягкие блоки TPU'); flatsave(o,'551_valik_'+s); RB=BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons])
    cp=spl(np.linspace(0,1,7),[(6,150,-62),(50,112,-28),(120,92,-36),(210,98,-40),(300,122,-36),(365,112,-20),(402,78,-2)],np.linspace(0,1,150)); rp=np.interp(np.linspace(0,1,150),[0,.1,.35,.7,.9,1],[16,25,31,36,31,18]); V=soft(f'561 {w}',cp,rp,.62,g,more=(RB,))
    for nm,fn,v in ((f'561 Подушка передняя {w[:-2]}ая TPU','561_podushka_pered_',V[:76]),(f'562 Подушка задняя {w[:-2]}ая TPU','562_podushka_zad_',V[75:])): o=pockets(closed(nm,v,'W Мягкие блоки TPU')); flatsave(o,fn+s)
# ------------------------------------------------ straps on edge: the snake unrolls straight
def snake(L,run,th,h,fn,gap=9.):
    R=(gap+th)/2; pts=[]; left=L; y=0.; d=1; x=0.
    while left>1e-6:
        a=min(left,run); m=max(2,int(a/2)); pts+=[(x+d*a*i/m,y) for i in range(m+1)]; x+=d*a; left-=a
        if left<=1e-6: break
        q=np.linspace(-np.pi/2,np.pi/2,17)[1:-1]; a=min(left,np.pi*R); pts+=[(x+d*R*np.cos(t),y+R+R*np.sin(t)) for t in q]; y+=2*R; left-=a; d=-d
    P=np.array(pts); keep=[0]+[i for i in range(1,len(P)) if np.linalg.norm(P[i]-P[i-1])>.2]; P=P[keep]; t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; N=np.c_[t[:,1],-t[:,0]]; o=flat2d(fn,[tuple(p) for p in P+N*th/2]+[tuple(p) for p in (P-N*th/2)[::-1]],[],0.,h,'R Ремни TPU',SO); flatsave(o,fn); o.location=(0,0,-1)
snake(440,200,4.,27.,'541_putlische'); snake(440,200,4.,25.,'542_pristruga'); snake(1000,215,4.,25.,'545_remen_1m'); snake(170,200,3.5,21.,'543_remeshok')
print('#problems',BAD); json.dump(STAT,open(O+'hard.json','w'),indent=1); bpy.ops.wm.save_as_mainfile(filepath=O+'hard.blend')
