# free channel over the horse's spine in the saddle concept: lowest parts near the middle, station by station along the back
import bpy, numpy as np
BAD=[]
C={c.name:c for c in bpy.data.collections}; dg=bpy.context.evaluated_depsgraph_get()
def pts(names):
    P=[]
    for n in names:
        for o in C[n].objects:
            if o.type!='MESH': continue
            m=o.evaluated_get(dg).to_mesh(); a=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',a); a=a.reshape(-1,3); M=np.array(o.matrix_world); P.append((a@M[:3,:3].T+M[:3,3])*1000)
    return np.concatenate(P)
pads=pts(['7 Нижние подушки']); tree=pts(['9 Ленчик внутри']); allp=np.r_[pads,tree,pts(['3 Накладка луки','4 Отражатели'])]
print('#  X mm | gap between the pads, mm | pad underside Z | lowest thing over the spine (|Y|<35) Z | headroom, mm')
for x in list(range(40,401,40))+[410,420,430,440,450]:
    s=pads[np.abs(pads[:,0]-x)<6]; m=allp[(np.abs(allp[:,0]-x)<6)&(np.abs(allp[:,1])<35)]; side=s[np.abs(s[:,1])>36]
    if not len(side): continue
    gap=2*np.abs(side[:,1]).min(); lo=side[:,2].min(); mid=m[:,2].min() if len(m) else np.nan; BAD+=[x] if gap<90 or mid-lo<40 else []; print(f'#  {x:4d} | {gap:5.0f} | {lo:6.0f} | {mid:6.0f} | {mid-lo:5.0f}')

print('#stations where the spine is not clear:',BAD or 'none'); import sys; sys.exit(1 if BAD else 0)
