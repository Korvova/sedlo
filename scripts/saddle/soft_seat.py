# soft seat for the tree: rigid plate on the tree's own bolts, two sponge layers printed flat, sewn honeycomb skin, test pieces
import sys, json, numpy as np
S=sys.argv[sys.argv.index('--')+1]; src=open(S+'/scripts/saddle3.py',encoding='utf-8').read(); exec(src[:src.index("R=7.6; V=[]")])
O=OUT+'/'; STAT={}; BAD=[]
VV=[];FF=[]
for n in ('105_head','107_mid','103_seat','595_cantle_body','596_cantle_cover','594_cantle_sides'):
    bpy.ops.wm.stl_import(filepath=f'{S}/v6/r7/{n}.stl'); o=bpy.context.object; k=len(VV); VV+=[tuple(v.co) for v in o.data.vertices]; FF+=[[k+i for i in p.vertices] for p in o.data.polygons]; bpy.data.objects.remove(o)
T=BVHTree.FromPolygons(VV,FF); A0,A1=limA
def rnd(a): a=np.atleast_1d(np.array(a,float)); e=np.clip(np.minimum((a-A0)/22,(A1-a)/16),0,1); return np.sqrt(np.clip(2*e-e*e,0,1))
wid=lambda a,x=0.: np.maximum(lim(np.clip(a,A0,A1))*rnd(a),4.)+x
def frame(a,b): u,v=ab(np.ravel(a).astype(float),np.ravel(b).astype(float)+1e-6); p=on_seat(u,v,0.); n=on_seat(u,v,1.)-p; return p,n
# depth of the tree under the seat surface on a regular (a,b) table, the shallowest value nearby, smoothed
GA=np.arange(A0-16,A1+16.1,4.); GB=np.arange(-120,120.1,4.); aa,bb_=np.meshgrid(GA,GB,indexing='ij'); p,n=frame(aa,bb_); Z=np.full(aa.size,np.nan)
for i,(q,m) in enumerate(zip(p,n)):
    h=T.ray_cast(Vector(q),-Vector(m),150)
    if h[0] is not None: Z[i]=h[3]
Z=Z.reshape(aa.shape); inside_=np.abs(bb_)<=wid(GA,18)[:,None]
for _ in range(60):
    nanm=np.isnan(Z)
    if not nanm.any(): break
    Q=np.pad(Z,1,constant_values=np.nan); st=np.stack([Q[1+i:Q.shape[0]-1+i,1+j:Q.shape[1]-1+j] for i in (-1,0,1) for j in (-1,0,1)]); import warnings; warnings.simplefilter('ignore'); Z=np.where(nanm,np.nanmean(st,0),Z)
Q=np.pad(Z,1,mode='edge'); Zm=np.stack([Q[1+i:Q.shape[0]-1+i,1+j:Q.shape[1]-1+j] for i in (-1,0,1) for j in (-1,0,1)]).min(0)
for _ in range(5): Q=np.pad(Zm,1,mode='edge'); Zs=sum(Q[1+i:Q.shape[0]-1+i,1+j:Q.shape[1]-1+j] for i in (-1,0,1) for j in (-1,0,1))/9; Zm=np.minimum(Zs,Zm+.35) if _<4 else Zs
def depth(a,b):
    i=np.clip((np.asarray(a,float)-GA[0])/4,0,len(GA)-1.001); j=np.clip((np.asarray(b,float)-GB[0])/4,0,len(GB)-1.001); x=i.astype(int); y=j.astype(int); f=i-x; g=j-y; return Zm[x,y]*(1-f)*(1-g)+Zm[x+1,y]*f*(1-g)+Zm[x,y+1]*(1-f)*g+Zm[x+1,y+1]*f*g
GAP,PLT,SKIN=.8,4.,2.5; soft=lambda a,b: np.maximum(depth(a,b)-GAP-PLT-SKIN,3.); firm=lambda a,b: np.minimum(8.,soft(a,b)*.45)
def solid(name,P0,P1,col,mt):                                 # closed body between two grids
    na,nb=P0.shape[:2]; k=na*nb; i=np.arange(k).reshape(na,nb); F=[]; f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); F+=f[:,::-1].tolist()+(f+k).tolist(); r=np.r_[i[0,:],i[1:,-1],i[-1,-2::-1],i[-2:0:-1,0]]
    for x,y in zip(r,np.r_[r[1:],r[:1]]): F.append([x,y,y+k,x+k])
    me=bpy.data.meshes.new(name); me.from_pydata((np.r_[P0.reshape(-1,3),P1.reshape(-1,3)]/1000).tolist(),[],F); b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); me.materials.append(mt); return link(bpy.data.objects.new(name,me),col)
def cylinder(c,d,r,h0,h1,seg=32): d=Vector(d).normalized(); bpy.ops.mesh.primitive_cylinder_add(radius=r/1000,depth=(h1-h0)/1000,vertices=seg,location=Vector(c)/1000+d*((h0+h1)/2000),rotation=d.to_track_quat('Z','Y').to_euler()); o=bpy.context.object; return o
def boo(o,tools,op):
    for t in tools:
        V0=None
        for solver in ('MANIFOLD','EXACT'):
            m=o.modifiers.new('b','BOOLEAN'); m.operation=op; m.solver=solver; m.object=t; me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.remove(m); b=bmesh.new(); b.from_mesh(me); op_=sum(not e.is_manifold for e in b.edges); b.free()
            if op_==0 and len(me.polygons)>8: break
        o.data=me; bpy.data.objects.remove(t)
    return o
def save(o,fn,bed=250.):
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-7); bmesh.ops.recalc_face_normals(b,faces=b.faces); op=sum(not e.is_manifold for e in b.edges); v=b.calc_volume()*1e6
    if v<0: bmesh.ops.reverse_faces(b,faces=b.faces); v=-v
    b.to_mesh(o.data); left=set(b.verts); n=0
    while left:
        n+=1; st=[left.pop()]
        while st:
            for e in st.pop().link_edges:
                for w in e.verts:
                    if w in left: left.remove(w); st.append(w)
    b.free(); P=np.array([v_.co for v_ in o.data.vertices])*1000; s=np.ptp(P,axis=0); ok=op==0 and max(s[:2])<=bed and n==1; STAT[fn]=dict(size=[round(float(x),1) for x in s],cm3=round(float(v),1),open=op,pieces=n)
    if not ok: BAD.append(fn)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.wm.stl_export(filepath=O+fn+'.stl',export_selected_objects=True,global_scale=1000.); print(f'#{fn:32s} {s.round(0)} mm, {v:6.1f} cm3, open {op}, pieces {n}','' if ok else ' <-- PROBLEM')
MP=mat('PETG пластина',(.75,.28,.06),.5); MF=mat('Губка плотная 20%',(.10,.32,.16),.8); MS=mat('Губка мягкая 10%',(.42,.72,.18),.8); MK=mat('Кожа сотовая TPU',(.03,.032,.036),.5)
# ---------- 501 plate, joint away from the sponge joint
BT=[b for b in json.load(open(S+'/v6/r7/bolts.json')) if b['g'] in 'ABJ' and not (b['g']=='A' and b['p'][0]<120)]; BT.sort(key=lambda b:b['g']); hole=[((b['p'][0],b['p'][1]),None) for b in BT if b['g']!='J']; JP=A0+128
def ab_of(x,y):                                               # (a,b) whose normal hits the tree above the given plan point
    a=np.repeat(np.arange(A0-8,A1+8,3.),61); b=np.tile(np.linspace(-60,60,61),len(a)//61); p,n=frame(a,b); q=p-n*depth(a,b)[:,None]; i=((q[:,0]-x)**2+(q[:,1]-y)**2).argmin(); return a[i],b[i]
bolts_=[ab_of(*h[0]) for h in hole]; CT=np.array([b['p'] for b in BT if b['g']=='J'][0]); a=np.arange(A0+250,A1+8,1.); p,n=frame(a,a*0); q=p-n*depth(a,a*0)[:,None]; bolts_.append((a[np.linalg.norm(q-CT,axis=1).argmin()],0.)); BN=[b['g'] for b in BT]; assert BN==['A','A','A','B','B','B','J']; SIDE_A=max(range(3),key=lambda k:abs(bolts_[k][1]))
def pw(a):                                                    # plate half width, with ears for the side bolts
    a=np.atleast_1d(np.array(a,float)); w=wid(a,7.); k=np.clip(1-np.abs(a-bolts_[SIDE_A][0])/30,0,1); k=k*k*(3-2*k); k=np.clip(k*1.6,0,1); return w+np.maximum(abs(bolts_[SIDE_A][1])+9-w,0)*k
def plate(a0,a1,nm):
    av=np.linspace(a0,a1,int((a1-a0)/3)+1); w=np.linspace(-1,1,61); a=np.repeat(av[:,None],61,1); b=pw(av)[:,None]*w; p,n=frame(a,b); d=depth(a.ravel(),b.ravel())[:,None]; P0=(p-n*(d-GAP)).reshape(*a.shape,3); P1=(p-n*(d-GAP-PLT)).reshape(*a.shape,3); o=solid(nm,P0,P1,'A Пластина PETG',MP); add=[]; cut=[]
    for (x,y) in PEG:
        if a0+8<x<a1-8: p_,n_=frame(x,y); c=p_[0]-n_[0]*(depth(x,y)-GAP-PLT); add.append(cylinder(c,n_[0],4.,-1.5,min(7.,float(firm(x,y))-.5)))
    for (x,y),bt in zip(bolts_,BT):
        if a0+4<x<a1-4: p_,n_=frame(x,y); c=p_[0]-n_[0]*(depth(x,y)-GAP-PLT); q=np.array(bt['p']); m=np.array(bt['n']); t0=float((c-q)@m); cut+=[cylinder(q,m,2.4,t0-12,t0+9),cylinder(q,m,4.6,t0-2.6,t0+9)]; print(f"#   screw {bt['g']}: plate floor {t0-2.6:.1f} mm above the old head seat, needs {t0-2.6+bt['nut']+(3.2):.1f} mm of screw")
    return boo(boo(o,add,'UNION'),cut,'DIFFERENCE')
JS=A0+(A1-A0)*.5; PEG=[(x,y*s) for x,y in ((A0+42,16),(A0+150,34),(A0+176,40),(A0+232,50),(A0+300,72),(A0+345,62)) for s in (1,-1)]
p1=plate(A0-9,JP-.15,'501 Пластина передняя'); p2=plate(JP+.15,A1+6,'501 Пластина задняя')
# ---------- 502 sponge, flat bottom, the top carries the shape
def slab(a0,a1,nm,lo,hi,m,col):
    av=np.linspace(a0,a1,int((a1-a0)/2)+1); w=np.linspace(-1,1,81); a=np.repeat(av[:,None],81,1); b=wid(av,0.)[:,None]*w; H=(soft(a.ravel(),b.ravel())-firm(a.ravel(),b.ravel()) if hi=='soft' else firm(a.ravel(),b.ravel())).reshape(a.shape); P0=np.stack([a-a0,b,0*a],-1); P1=np.stack([a-a0,b,np.maximum(H,1.5)],-1); o=solid(nm,P0,P1,col,m)
    if hi=='firm': o=boo(o,[cylinder((x-a0,y,0),(0,0,1),4.6,-2,30) for x,y in PEG if a0+6<x<a1-6],'DIFFERENCE')
    return o,H
PARTS=[]
for k,(a0,a1,t) in enumerate(((A0,JS,'передняя'),(JS,A1,'задняя'))):
    for kind,m,c,nm in (('firm',MF,'B Губка плотная TPU 20%','плотная'),('soft',MS,'C Губка мягкая TPU 10%','мягкая')): o,H=slab(a0,a1,f'502 Губка {nm} {t}',0,kind,m,c); PARTS.append((o,a0,kind,f'502_{"plotnaya" if kind=="firm" else "myagkaya"}_{"pered" if k==0 else "zad"}',H))
# ---------- 503 skin: flat honeycomb panels with thin seam allowances and match marks
def flat2d(nm,outer,holes,z0,z1,col,m):
    cu=bpy.data.curves.new(nm,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=(z1-z0)/2000
    for L in [outer]+holes:
        s=cu.splines.new('POLY'); s.points.add(len(L)-1); [setattr(q,'co',(x/1000,y/1000,0,1)) for q,(x,y) in zip(s.points,L)]; s.use_cyclic_u=True
    t=bpy.data.objects.new(nm,cu); sc.collection.objects.link(t); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-6); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); me.transform(Matrix.Translation((0,0,(z0+z1)/2000))); me.materials.clear(); me.materials.append(m); return link(bpy.data.objects.new(nm,me),col)
JK=A0+(A1-A0)*.43; SA=10.
def skin(a0,a1,front,nm):
    def out(x,lo,hi,marks):
        av=np.linspace(lo,hi,120); up=[(a,float(wid(a,x)[0])) for a in av]
        if marks:                                             # small notches every 50 mm, counted from the panel joint
            for s in range(1,6):
                c=JK+(-s if front else s)*50
                if lo+8<c<hi-8: w=float(wid(c,x)[0]); up=[q for q in up if abs(q[0]-c)>2.6]+[(c-2.5,w),(c,w-4),(c+2.5,w)]
            up.sort()
        return [(a-a0,b) for a,b in up]+[(a-a0,-b) for a,b in up[::-1]]
    H=[]; r=7.6
    for ia in range(int(LA/(r*1.5))+2):
        for ib in range(-16,17):
            a=ia*r*1.5; b=(ib+.5*(ia%2))*r*math.sqrt(3)
            if a0+r+3<a<a1-r-3 and abs(b)+r<float(wid(a,0.)[0])-1.5 and abs(b)+r*.5<min(float(wid(a-r,0.)[0]),float(wid(a+r,0.)[0]))-1.5: H.append([(a-a0+r*.68*math.cos(t),b+r*.68*math.sin(t)) for t in np.radians(np.arange(0,360,60))])
    lo=a0-(SA if not front else SA*.0); hi=a1+(SA if front else 0); thin=flat2d('t',out(SA,max(lo,A0-SA) if not front else A0-SA,min(hi,A1+SA) if front else A1+SA,True),H,0,1.2,'D Кожа сотовая TPU',MK); thick=flat2d(nm,out(0.,max(a0,A0),min(a1,A1),False),H,.4,2.5,'D Кожа сотовая TPU',MK); o=boo(thick,[thin],'UNION'); return o,len(H)
s1,h1=skin(A0,JK,True,'503 Кожа сотовая передняя'); s2,h2=skin(JK,A1,False,'503 Кожа сотовая задняя')
save(p1,'501_plastina_pered'); save(p2,'501_plastina_zad')
for o,a0,kind,fn,H in PARTS: save(o,fn)
save(s1,'503_kozha_soty_pered'); save(s2,'503_kozha_soty_zad')
# ---------- test pieces
def block(nm,x,y,z,m): bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,z/2000)); o=bpy.context.object; o.scale=(x/1000,y/1000,z/1000); bpy.ops.object.transform_apply(location=True,rotation=False,scale=True); o.name=nm; o.data.materials.append(m); [c.objects.unlink(o) for c in list(o.users_collection)]; return link(o,'P Пробы')
save(block('Проба губка',60,60,25,MS),'proba_gubka_60x60x25'); r=7.6; H=[[(ia*r*1.5+r*.68*math.cos(t),(ib+.5*(ia%2))*r*math.sqrt(3)+r*.68*math.sin(t)) for t in np.radians(np.arange(0,360,60))] for ia in range(-3,4) for ib in range(-3,4) if abs((ib+.5*(ia%2))*r*math.sqrt(3))<36]
sq=lambda a,b:[(-a,-b),(a,-b),(a,b),(-a,b)]; t_=flat2d('t',sq(52,52),H,0,1.2,'P Пробы',MK); k_=flat2d('Проба кожа',sq(42,42),H,.4,2.5,'P Пробы',MK); save(boo(k_,[t_],'UNION'),'proba_kozha_soty'); save(flat2d('Проба шва',sq(60,15),[],0,1.2,'P Пробы',MK),'proba_shva_1.2mm')
COL['P Пробы'].hide_viewport=COL['P Пробы'].hide_render=True
json.dump(dict(parts=STAT,bolts=[[n_,round(float(a-A0),1),round(float(b),1)] for n_,(a,b) in zip(BN,bolts_)],hexes=[h1,h2],soft=[round(float(H_.min()),1) for *_,H_ in PARTS]+[round(float(H_.max()),1) for *_,H_ in PARTS]),open(O+'soft.json','w'),indent=1)
# ---------- how it sits: the same layers bent back onto the seat, spread upwards for the picture
def bent(o,a0,base,lift):
    P=np.array([v.co for v in o.data.vertices])*1000; a=P[:,0]+a0; b=P[:,1]; p,n=frame(a,b); L=base(a,b)+P[:,2]; q=p+n*(L-depth(a,b))[:,None]; q[:,2]+=lift
    for v,c in zip(o.data.vertices,q): v.co=c/1000
for o,a0,kind,fn,H in PARTS: bent(o,a0,(lambda a,b:GAP+PLT+0*a) if kind=='firm' else (lambda a,b:GAP+PLT+firm(a,b)),95 if kind=='firm' else 170)
for o,a0 in ((s1,A0),(s2,JK)): bent(o,a0,lambda a,b:GAP+PLT+soft(a,b),255)
for o in (p1,p2): o.location.z=.045
for n in ('105_head','107_mid','103_seat','595_cantle_body','596_cantle_cover','594_cantle_sides'): bpy.ops.wm.stl_import(filepath=f'{S}/v6/r7/{n}.stl'); o=bpy.context.object; o.data.transform(Matrix.Scale(.001,4)); o.data.materials.clear(); o.data.materials.append(TREE); [c.objects.unlink(o) for c in list(o.users_collection)]; link(o,'0 Ленчик')
for o in list(COL['1 Сиденье'].objects): bpy.data.objects.remove(o)
for o in sc.objects:
    if o.type=='MESH': o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(35))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.80,.83,.86,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
for loc,e in (((-.8,-.9,1.3),16),((.9,1.0,1.1),11)): l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=.9; o=bpy.data.objects.new('Свет',l); o.location=loc; o.rotation_euler=(Vector((.2,0,.1))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); link(o,'99 Свет')
sc.render.engine='BLENDER_EEVEE'; sc.view_settings.view_transform='Khronos PBR Neutral'; sc.render.resolution_x,sc.render.resolution_y=1300,1400; cd=bpy.data.cameras.new('c'); cd.lens=60; co=bpy.data.objects.new('Камера',cd); link(co,'99 Свет'); sc.camera=co; d=Vector((.45,.80,-.40)).normalized(); co.matrix_world=Matrix.Translation(Vector((.235,0,.185))-d*1.42)@d.to_track_quat('-Z','Y').to_matrix().to_4x4(); sc.render.filepath=O+'exploded.png'; bpy.ops.render.render(write_still=True); bpy.ops.wm.save_as_mainfile(filepath=O+'soft.blend'); edge=[round(min(float(pw(a)[0]-abs(b)),abs(a-JP)),1) for a,b in bolts_]; BAD+=[f'bolt {i} too close to the edge' for i,e in enumerate(edge) if e<6]; print('#distance from each bolt to the plate edge, mm:',edge); print('#bolts on the plate (from its front edge, sideways):',[(n_,round(float(a-A0)),round(float(b))) for n_,(a,b) in zip(BN,bolts_)]); print('#problem parts:',BAD or 'none'); sys.exit(1 if BAD else 0)
