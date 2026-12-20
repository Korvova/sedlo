import bpy, sys
from mathutils import Vector
out=sys.argv[sys.argv.index('--')+1]; sc=bpy.context.scene; sc.unit_settings.length_unit='MILLIMETERS'
for lc in bpy.context.view_layer.layer_collection.children:
    if lc.name.startswith(('9 Ленчик','99 Свет')): lc.hide_viewport=True
for o in sc.objects: o.select_set(False)
n=0
for scr in bpy.data.screens:
    for a in scr.areas:
        if a.type!='VIEW_3D': continue
        s=a.spaces.active; s.clip_start=.001; s.clip_end=100; s.shading.type='MATERIAL'; s.shading.use_scene_lights=False; s.shading.use_scene_world=False; s.overlay.show_floor=False; s.overlay.show_axis_x=s.overlay.show_axis_y=False
        r=s.region_3d; r.view_perspective='PERSP'; r.view_rotation=Vector((.42,.86,-.28)).normalized().to_track_quat('-Z','Y'); r.view_location=Vector((.19,0,-.13)); r.view_distance=1.45; n+=1
sc.render.filepath='//render'; bpy.ops.wm.save_as_mainfile(filepath=out); print('#views',n,'collections',[c.name for c in sc.collection.children])
