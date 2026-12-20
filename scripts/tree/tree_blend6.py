# the finished tree for looking at: named parts, colours as in the film, other seat sizes hidden
import bpy, sys, math
from mathutils import Matrix, Vector
S,OUT=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; COL={}
def col(n):
    if n not in COL: COL[n]=bpy.data.collections.new(n); sc.collection.children.link(COL[n])
    return COL[n]
def mat(n,c,me=0,r=.5):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=me; b.inputs['Roughness'].default_value=r; m.diffuse_color=(*c,1); return m
PE=mat('PETG',(.085,.135,.22)); P2=mat('PETG светлее',(.22,.29,.38)); ME=mat('Покупной металл',(.80,.26,.03),.6,.4); BO=mat('Винты и гайки',(.45,.46,.48),.9,.35); HI=mat('Сменное сиденье PETG',(.05,.27,.22))
L=[('105_head','105 Головка',PE),('107_mid','107 Переходник',P2),('103_seat','103 Сиденье 17.5',PE),('301_seat_splice','301 Стыковая планка',P2),('281_inserts','281 Вставки под сиденье',P2),('595_cantle_body','595 Корпус задней луки',PE),('596_cantle_cover','596 Крышка луки',P2),('594_cantle_sides','594 Боковины луки',P2),('117_points','117 Накладки крыльев',P2),('302_spacers_top','302 Прокладки верхние',P2),('303_spacers_bottom','303 Прокладки нижние',P2),('401_strip','401 Полоса 20x4',ME),('402_plates','402 Пластины 180x40x2',ME),('403_angles','403 Уголки KUR 50x50x50x2',ME),('404_backing','404 Ответные пластины',ME),('119_fixings','119 Винты и гайки',BO)]
def add(p,n,m,c):
    bpy.ops.wm.stl_import(filepath=p); o=bpy.context.object; o.data.transform(Matrix.Scale(.001,4)); o.name=n; o.data.name=n; o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(32)); [k.objects.unlink(o) for k in list(o.users_collection)]; col(c).objects.link(o); return o
for f,n,m in L: add(f'{S}/v6/r6/{f}.stl',n,m,'1 Печать PETG' if m in (PE,P2) else '2 Покупной металл' if m is ME else '3 Крепёж')
for z in ('170','180','185'):
    for f,n in (('103_seat','103 Сиденье'),('301_seat_splice','301 Планка'),('281_inserts','281 Вставки')): add(f'{S}/v6/b3_s{z}/{f}.stl',f'{n} {z[:2]}.{z[2]}',HI,f'4 Сиденье {z[:2]}.{z[2]} вместо 17.5')
sc.render.engine='BLENDER_EEVEE'; bpy.ops.object.select_all(action='DESELECT')
for c in ('1 Печать PETG','2 Покупной металл','3 Крепёж'):
    for o in COL[c].objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT+'/Dressage-V6.1.glb',export_format='GLB',use_selection=True,export_apply=True); bpy.ops.object.select_all(action='DESELECT')
for n,c in COL.items(): c.hide_render=n[0]=='4'; bpy.context.view_layer.layer_collection.children[n].hide_viewport=n[0]=='4'
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/tree.blend'); print('#parts',len(bpy.data.objects))
