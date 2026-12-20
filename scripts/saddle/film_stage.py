# the whole saddle from its printable parts on the tree: panels bent back to shape, crossings measured, pictures
import sys, json, glob, os, numpy as np
A_=sys.argv[sys.argv.index('--')+1:]; S,PAN,HARD,OUT2=A_; sys.argv=['x','--',S,OUT2]; src=open(S+'/scripts/saddle18.py',encoding='utf-8').read(); exec(src[:src.index("# ---------------------------------------------------------------- the real tree and how well")])
for c in ('1 Сиденье','2 Крылья','3 Накладка луки','7 Нижние подушки'):
    for o in list(COL[c].objects):
        if 'соты' in o.name or 'кант' in o.name or 'Упор под колено' in o.name: continue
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
PN={}; MF=mat('Губка плотная',(.10,.32,.16),.8); MS=mat('Губка мягкая',(.42,.72,.18),.8)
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
    return R,FF,str(z['title']),V*np.array([-1 if bool(z['mirror']) else 1,1,1]),-1 if bool(z['mirror']) else 1
for f in sorted(glob.glob(PAN+'/5*.npz')):
    R,F,t,VF,g=bend(f); n=os.path.basename(f)[:-4]; o=mesh(n[:3]+' '+t,R,F,TPU if n[:2]=='51' else TP2,'C Панели TPU',smooth=True); o.data.set_sharp_from_angle(angle=.9); PN[n]=o; o['panel']=n; o['side']=g
    tgt=np.c_[R[:,0],g*(np.abs(R[:,1])+np.maximum(0,60-R[:,2])*.9)]; a=VF[:,:2]-VF[:,:2].mean(0); b=tgt-tgt.mean(0); U_,_,Vt=np.linalg.svd(a.T@b); d_=np.sign(np.linalg.det(U_@Vt)); M2=U_@np.diag([1,d_])@Vt; c=tgt.mean(0); c=c+np.array([(c[0]-200)*.22,g*(34 if n[:2]=='51' else 105)]); L2=np.c_[a@M2+c,VF[:,2]]      # laid out on the table the way it will be sewn, with gaps
    o.shape_key_add(name='Basis'); k=o.shape_key_add(name='flat'); k.data.foreach_set('co',(L2/1000).ravel()); k.value=0.; print(f'#   {n}: layout fit {np.sqrt(((a@M2-b)**2).sum(1).mean()):.0f} mm, turned over {d_<0}')
for f,t in (('501_plastina_pered','501 Пластина сиденья передняя PETG'),('501_plastina_zad','501 Пластина сиденья задняя PETG')): bpy.ops.wm.stl_import(filepath=f'{S}/fut/soft5/{f}.stl'); o=bpy.context.object; o.data.transform(Matrix.Scale(.001,4)); o.name=t; o.data.materials.clear(); o.data.materials.append(TP2); [c.objects.unlink(o) for c in list(o.users_collection)]; link(o,'A Твёрдые PETG'); H.append(o)
with bpy.data.libraries.load(S+'/fut/soft5/soft.blend') as (a,b): b.objects=[n for n in a.objects if n[:3]=='502']
for o in b.objects:
    link(o,'D Губка TPU'); lift=.095 if 'плотная' in o.name else .170
    for v in o.data.vertices: v.co.z-=lift
    o.data.materials.clear(); o.data.materials.append(MF if 'плотная' in o.name else MS)
bpy.context.view_layer.update(); print('#objects', {c.name:len(c.objects) for c in bpy.data.collections}); pw=[o for o in bpy.data.objects if o.get('panel')]; print('#panels with a flat shape',len(pw)); lo=np.min([np.min([list(k.co) for k in o.data.shape_keys.key_blocks['flat'].data],0) for o in pw],0); hi=np.max([np.max([list(k.co) for k in o.data.shape_keys.key_blocks['flat'].data],0) for o in pw],0); print('#table layout, m',lo.round(2),hi.round(2)); bpy.ops.wm.save_as_mainfile(filepath=f'{OUT2}/stage.blend'); print('#saved')
