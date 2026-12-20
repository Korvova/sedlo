import bpy, sys
from mathutils import Vector, Matrix
A=sys.argv[sys.argv.index('--')+1:]; sc=bpy.context.scene; co=sc.camera
V=dict(nose=((.95,.22,-.20),(.02,0,.0),1.15),mine=((.60,.72,-.34),(.14,-.02,.02),1.25),close=((-.80,.52,-.26),(.42,-.085,.10),.62),sketch=((-.94,.20,-.30),(.36,0,.0),1.25),back=((-.90,.42,-.10),(.40,0,.06),.95),channel=((-.95,.06,.20),(.25,0,-.03),1.30),under=((.10,.02,1),(.20,0,0),1.45),photo=((.42,.86,-.28),(.19,0,-.13),1.55),rear=((-.72,.60,-.36),(.24,0,-.06),1.45),top=((.30,.18,-.93),(.22,0,.02),1.10),front=((.93,.30,-.20),(.15,0,-.12),1.50),side=((0,1,-.06),(.19,0,-.14),1.62))
for n in A[1:]:
    d,t,r=V[n]; d=Vector(d).normalized(); co.matrix_world=Matrix.Translation(Vector(t)-d*r)@d.to_track_quat('-Z','Y').to_matrix().to_4x4(); sc.render.filepath=f'{A[0]}/{n}.png'; bpy.ops.render.render(write_still=True)
print('#views',' '.join(A[1:]))
