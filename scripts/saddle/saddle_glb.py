# the saddle without lights and camera as GLB, thickness and smoothing applied
import bpy, sys
out=sys.argv[sys.argv.index('--')+1]; bpy.ops.object.select_all(action='DESELECT'); n=0
for c in bpy.data.collections:
    if c.name[:2]=='99' or c.name[0]=='9': continue
    for o in c.objects:
        if o.type=='MESH': o.hide_set(False); o.select_set(True); n+=1
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',use_selection=True,export_apply=True,export_yup=True); print('#exported',n,'parts')
