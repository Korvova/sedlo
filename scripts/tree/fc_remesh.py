# the solid is sound, its mesh was not closed: try finer settings and keep the first mesh that is a closed solid with the right volume
import os, sys, traceback
code=1
try:
    import Part, MeshPart, Mesh; D=os.environ['SDIR']+'/v6/b3_head/'; s=Part.Shape(); s.read(D+'105_head.brep'); print(f'#head: valid={s.isValid()} solids={len(s.Solids)}')
    best=None
    for ld,ad in ((.2,.25),(.15,.3),(.12,.2),(.1,.35),(.08,.25),(.3,.2),(.05,.3)):
        m=MeshPart.meshFromShape(Shape=s,LinearDeflection=ld,AngularDeflection=ad); m.removeDuplicatedPoints(); m.removeDuplicatedFacets(); m.harmonizeNormals(); ok=m.isSolid() and not m.hasNonManifolds() and m.countComponents()==1; print(f'#  deflection {ld} / {ad}: {m.CountFacets} triangles, closed={m.isSolid()}, non-manifold={m.hasNonManifolds()}, pieces={m.countComponents()}, {abs(m.Volume)/1000:.2f} cm3')
        if ok: best=m; break
    assert best is not None,'no closed mesh found'
    ref=abs(MeshPart.meshFromShape(Shape=s,LinearDeflection=.05,AngularDeflection=.2).Volume); assert abs(abs(best.Volume)/ref-1)<.005,'volume is off'
    best.write(D+'105_head.stl'); code=0; print('#OK closed mesh saved')
except Exception: traceback.print_exc()
sys.stdout.flush(); sys.stderr.flush(); os._exit(code)
