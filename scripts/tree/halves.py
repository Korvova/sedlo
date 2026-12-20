# blender -b: cut a closed mesh at the symmetry plane, check that both halves are closed and add up to the whole. args: folder name
import bpy, bmesh, sys
from mathutils import Matrix
A=sys.argv[sys.argv.index('--')+1:]; bad=0; bpy.ops.wm.read_factory_settings(use_empty=True)
def st(me): b=bmesh.new(); b.from_mesh(me); b.normal_update(); v=b.calc_volume(); o=sum(not e.is_manifold for e in b.edges); b.free(); return v,o
for d,n in zip(A[::2],A[1::2]):
    bpy.ops.wm.stl_import(filepath=f'{d}/{n}.stl'); w=bpy.context.object; V,o=st(w.data); tot=0; res=[]
    for side,g in (('L',-1),('R',1)):
        for solver in ('MANIFOLD','EXACT'):
            h=w.copy(); h.data=w.data.copy(); bpy.context.scene.collection.objects.link(h); bpy.ops.mesh.primitive_cube_add(size=1,location=(200,g*(300+.04),0)); c=bpy.context.object; c.scale=(1400,600,1400); bpy.context.view_layer.update(); m=h.modifiers.new('b','BOOLEAN'); m.operation='INTERSECT'; m.solver=solver; m.object=c; e=h.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=bpy.data.meshes.new_from_object(e); bpy.data.objects.remove(c); v,op=st(me)
            if op==0 and .45<v/V<.55: break
        tot+=v; ok=op==0 and .45<v/V<.55; bad+=not ok; res.append(f'{side} {v/1000:.1f} cm3 open {op} ({solver})'); x=bpy.data.objects.new('x',me); bpy.context.scene.collection.objects.link(x); bpy.ops.object.select_all(action='DESELECT'); x.select_set(True); bpy.context.view_layer.objects.active=x; bpy.ops.wm.stl_export(filepath=f'{d}/{n}_{side}.stl',export_selected_objects=True)
    q=tot/V; bad+=abs(q-1)>.004 or o>0; print(f'#{n} in {d.split("/")[-1]}: whole {V/1000:.1f} cm3 open {o}; '+'; '.join(res)+f'; sum {q*100:.2f} %')
print('#problems',bad); sys.exit(1 if bad else 0)
