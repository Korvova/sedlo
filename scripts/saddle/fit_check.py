# the whole saddle from its printable parts on the tree: panels bent back to shape, crossings measured, pictures
import sys, json, glob, os, numpy as np
A_=sys.argv[sys.argv.index('--')+1:]; S,PAN,HARD,OUT2=A_; sys.argv=['x','--',S,OUT2]; src=open(S+'/scripts/saddle18.py',encoding='utf-8').read(); exec(src[:src.index("# ---------------------------------------------------------------- the real tree and how well")])
for c in ('1 Сиденье','2 Крылья','3 Накладка луки','7 Нижние подушки'):
    for o in list(COL[c].objects):
        if 'соты' in o.name or 'кант' in o.name: continue
        bpy.data.objects.remove(o)
for o in list(COL['4 Отражатели'].objects)+list(COL['6 Детали'].objects): 
    if 'Строчка юбки' in o.name: bpy.data.objects.remove(o)
def tree_of(objs):
    V=[];F=[]
    for o in objs: k=len(V); M_=o.matrix_world; V+=[M_@v.co for v in o.data.vertices]; F+=[[k+i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V,F),V,F
T={}
for n in ('105_head','107_mid','103_seat','281_inserts','595_cantle_body','596_cantle_cover','594_cantle_sides','401_strip','402_plates','404_backing','302_spacers_top','303_spacers_bottom','117_points','119_fixings'):
    bpy.ops.wm.stl_import(filepath=f'{S}/v6/r7/{n}.stl'); o=bpy.context.object; o.data.transform(Matrix.Scale(.001,4)); o.name='Ленчик '+n; o.data.materials.clear(); o.data.materials.append(STL if n[0]=='4' or n[:3]=='119' else TREE); [c.objects.unlink(o) for c in list(o.users_collection)]; link(o,'9 Ленчик внутри'); T[n]=o
with bpy.data.libraries.load(HARD+'/hard.blend') as (a,b): b.objects=[n for n in a.objects if n[:3] in ('601','602','603','604','551','561','562')]
H=[o for o in b.objects if o]; [link(o,'A Твёрдые PETG' if o.name[:2]=='60' else 'B Мягкие блоки TPU') for o in H]
MATS={'601':SIL,'602':TP2,'603':TP2,'604':TP2}
for o in H: o.data.materials.clear(); o.data.materials.append(MATS.get(o.name[:3],TPU))
PN={}
for o in H: o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.set_sharp_from_angle(angle=.55)
def bend(f):
    z=np.load(f,allow_pickle=True); P,Q,V=z['P'],z['Q'],z['flat'].astype(float); so=float(z['out']); di,dj=np.gradient(P,axis=0),np.gradient(P,axis=1); qi,qj=np.gradient(Q,axis=0),np.gradient(Q,axis=1); N=np.cross(di,dj)*so; N/=np.linalg.norm(N,axis=2)[...,None]+1e-12; m=Q.shape[1]; QQ=Q.reshape(-1,2)
    b=bmesh.new(); vs_=[b.verts.new(p) for p in V]; [b.faces.new([vs_[int(i)] for i in f_]) for f_ in z['faces']]; bmesh.ops.triangulate(b,faces=b.faces)
    for _ in range(9):                                        # a sheet bends everywhere, so no edge may stay longer than 6 mm
        long=[e for e in b.edges if e.calc_length()>6.]
        if not long: break
        bmesh.ops.subdivide_edges(b,edges=long,cuts=1); bmesh.ops.triangulate(b,faces=b.faces)
    b.verts.index_update(); V=np.array([v.co[:] for v in b.verts]); FF=[[v.index for v in f_.verts] for f_ in b.faces]; b.free(); R=np.zeros_like(V)
    for k in range(0,len(V),300):
        v=V[k:k+300]; i=((QQ[None]-v[:,None,:2])**2).sum(-1).argmin(1); a,b=i//m,i%m; d=v[:,:2]-Q[a,b]; A1,A2=qi[a,b],qj[a,b]; dt=A1[:,0]*A2[:,1]-A1[:,1]*A2[:,0]; dt=np.where(np.abs(dt)<1e-9,1e-9,dt); s=(d[:,0]*A2[:,1]-d[:,1]*A2[:,0])/dt; t=(A1[:,0]*d[:,1]-A1[:,1]*d[:,0])/dt; far=np.abs(s)+np.abs(t)>14; s[far]=0; t[far]=0; R[k:k+300]=P[a,b]+di[a,b]*s[:,None]+dj[a,b]*t[:,None]+N[a,b]*(v[:,2:]-2.4)
    if bool(z['mirror']): R[:,1]*=-1
    return R,FF,str(z['title'])
for f in sorted(glob.glob(PAN+'/5*.npz')): R,F,t=bend(f); n=os.path.basename(f)[:-4]; o=mesh(n[:3]+' '+t,R,F,TPU if n[:2]=='51' else TP2,'C Панели TPU',smooth=True); o.data.set_sharp_from_angle(angle=.9); PN[n]=o
for f,t in (('501_plastina_pered','501 Пластина сиденья передняя PETG'),('501_plastina_zad','501 Пластина сиденья задняя PETG')): bpy.ops.wm.stl_import(filepath=f'{S}/fut/soft5/{f}.stl'); o=bpy.context.object; o.data.transform(Matrix.Scale(.001,4)); o.name=t; o.data.materials.clear(); o.data.materials.append(TP2); [c.objects.unlink(o) for c in list(o.users_collection)]; link(o,'A Твёрдые PETG'); H.append(o)
bpy.context.view_layer.update(); tri=lambda a,b:len(a.overlap(b))
def report(nm,o,names,skip=()):
    B,V,_=tree_of([o]); r=[]
    for n in names:
        TT_=tree_of([T[n]])[0]; c=tri(B,TT_); d=min(TT_.find_nearest(v)[3] for v in V[::max(1,len(V)//4000)])*1000
        if c or d<3: r.append(f"{n} {'CROSS '+str(c) if c else 'gap'} {d:.1f}")
    print(f'# {nm}: '+('; '.join(r) if r else 'clear, more than 3 mm everywhere'))
ALL=list(T); print('#== against the tree, mm')
for o in H: report(o.name,o,[n for n in ALL if not (o.name[:3] in ('602','603','501') and n=='119_fixings')])
for n,o in PN.items():
    if n.endswith('_R'): report(o.name,o,ALL)
print('#== parts against each other'); G=[o for o in H if 'лев' not in o.name]+[o for n,o in PN.items() if n.endswith('_R')]; BV={o.name:tree_of([o]) for o in G}; K=list(BV)
for i,a in enumerate(K):
    for b in K[i+1:]:
        if a[:2]=='51' and b[:2]=='51' or a[:2]=='52' and b[:2]=='52': continue
        c=tri(BV[a][0],BV[b][0])
        if c:
            deep=0.
            def ins(v,d):
                k=0; p=v.copy(); h=BV[b][0].ray_cast(p,d)
                while h[0] is not None and k<60: k+=1; p=h[0]+d*1e-6; h=BV[b][0].ray_cast(p,d)
                return k%2==1
            for v in BV[a][1][::max(1,len(BV[a][1])//3000)]:
                if all(ins(v,Vector(d).normalized()) for d in ((.31,.52,.79),(-.63,.21,.40),(.12,-.83,.33))): deep=max(deep,BV[b][0].find_nearest(v)[3]*1000)
            print(f'#  {a} x {b}: {c} faces cross, {deep:.1f} mm deep')
# knee block, soft seat parts: pictures only
st=src[src.index("# ---------------------------------------------------------------- studio and views"):src.index("bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/saddle.blend')")]; exec(st); bpy.ops.wm.save_as_mainfile(filepath=f'{OUT2}/fit.blend'); print('#saved')
