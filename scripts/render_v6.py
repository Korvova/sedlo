# blender --background: STL parts -> .blend, .glb and still views. Model is in metres here.
import bpy, sys, json, math, os
from mathutils import Matrix, Vector
S=sys.argv[sys.argv.index('--')+1]; O=S+'/v6/out/'; os.makedirs(O+'views',exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
COL={'105_head':(.16,.19,.24),'107_mid':(.30,.36,.44),'103_seat':(.17,.20,.25),'281_inserts':(.42,.46,.52),'592_cantle_body':(.22,.26,.32),'594_cantle_sides':(.40,.45,.52),'111_gullet_bar':(.55,.56,.58),'117_points':(.36,.40,.46),'115_stirrup_bars':(.62,.60,.55),'119_fixings':(.70,.70,.72)}
MET={'111_gullet_bar','115_stirrup_bars','119_fixings'}; obs={}
for n,c in COL.items():
    bpy.ops.wm.stl_import(filepath=f'{S}/v6/parts/{n}.stl'); o=bpy.context.object; o.name=n; o.data.transform(Matrix.Scale(.001,4)); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32))
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=1. if n in MET else 0.; b.inputs['Roughness'].default_value=.32 if n in MET else .5; o.data.materials.clear(); o.data.materials.append(m); obs[n]=o
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=O+'Dressage-V6.glb',export_format='GLB',use_selection=True)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.86,.88,.90,1); w.node_tree.nodes['Background'].inputs[1].default_value=.38
for r,e in (((55,0,-50),3.0),((62,0,140),1.0),((140,0,35),1.6)): l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=.06; q=bpy.data.objects.new('s',l); q.rotation_euler=[math.radians(a) for a in r]; sc.collection.objects.link(q)
sc.render.engine='BLENDER_EEVEE'; sc.view_settings.view_transform='Standard'; sc.render.resolution_x,sc.render.resolution_y=1500,1050; cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co
C=Vector((.215,0,.045))
def shot(name,d,scale=.5,up=(0,0,1),c=C):
    d=Vector(d).normalized(); x=d.cross(Vector(up)).normalized(); y=x.cross(d); co.matrix_world=Matrix((( x.x,y.x,-d.x,0),(x.y,y.y,-d.y,0),(x.z,y.z,-d.z,0),(0,0,0,1))); co.location=c-d*1.5; cd.ortho_scale=scale; sc.render.filepath=f'{O}views/{name}.png'; bpy.ops.render.render(write_still=True); assert os.path.getsize(sc.render.filepath)>5000
cam=json.load(open(S+'/surface2.json'))['cam'][0]; import numpy as np
w_=np.array(cam['c'][:3]); t=np.linalg.norm(w_)+1e-12; k=w_/t; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); Rm=(np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K)@np.array(cam['R0'])
shot('Fig6A-view',Rm[2].tolist(),.56,(-Rm[1]).tolist()); shot('Top',(0,0,-1),.55,(0,1,0)); shot('Bottom',(0,0,1),.55,(0,1,0)); shot('Left',(0,1,0),.55); shot('Front',(1,0,-.12),.48); shot('Rear',(-1,0,-.2),.48); shot('Rear34',(-.8,.75,-.5),.56); shot('Under34',(.35,.55,.85),.56); shot('HeadClose',(.75,.55,-.6),.30,c=Vector((.07,-.02,.03)))
for o,v in (('105_head',(-.13,0,.01)),('111_gullet_bar',(-.2,0,-.10)),('117_points',(-.17,0,-.14)),('115_stirrup_bars',(-.05,0,.10)),('592_cantle_body',(.12,0,.05)),('594_cantle_sides',(.07,0,.0)),('281_inserts',(.03,0,-.10)),('107_mid',(-.04,0,.06)),('119_fixings',(0,0,.17))): obs[o].location=v
shot('Exploded',Rm[2].tolist(),.98,(-Rm[1]).tolist(),c=Vector((.19,0,.0)))
for o in obs.values(): o.location=(0,0,0)
sc.render.filepath='//views/'; bpy.ops.wm.save_as_mainfile(filepath=O+'Dressage-V6.blend'); print('#RENDER OK',len(os.listdir(O+'views')),'views')
