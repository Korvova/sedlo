# two bolts end in a rib: find where, check that every nut can be put on from below, cut small notches where it cannot
import os,sys; sys.path.insert(0,os.environ['SDIR']+'/scripts')
from fc_bolts4 import *
def main():
    D=S+'/v6/b3_head/'; h=Part.Shape(); h.read(D+'105_head.brep'); v0=h.Volume; T=[]
    for b in bolts():
        if '105_head' not in b['parts']: continue
        p,n=b['p'],b['n']; nr=SH[b['m']][6]; s,nut=model(b); a=s.common(h); q=p-n*(b['nut']+.02); acc=Part.makeCylinder(nr+.5,14,q,n*-1); c=acc.common(h); t=f"{b['g']} {b['m']} ({p.x:.0f},{p.y:.0f},{p.z:.0f})"
        if a.Volume>1.5: print(f'#  {t}: screw in the head {a.Volume:.1f} mm3, from {min((q-x.Point)*n for x in a.Vertexes):.1f} to {max((q-x.Point)*n for x in a.Vertexes):.1f} mm below the nut face')
        if c.Volume>1.5: print(f'#  {t}: {c.Volume:.0f} mm3 in the way of the nut, from {min((q-x.Point)*n for x in c.Vertexes):.1f} mm below the nut face'); T.append((t,acc,c.Volume))
    for t,acc,v in T:
        if v>400: print(f'#  {t}: left alone, too much material'); continue
        k=h.cut(acc); assert k.isValid() and len(k.Solids)==1,t; h=k; print(f'#  {t}: notch cut')
    print(f'#head {v0/1000:.2f} -> {h.Volume/1000:.2f} cm3, valid={h.isValid()} solids={len(h.Solids)}'); O=S+'/v6/b3_head2/'; h.exportBrep(O+'105_head.brep')
    for ld,ad in ((.2,.25),(.15,.3),(.12,.2),(.1,.35),(.08,.25),(.3,.2)):
        m=MeshPart.meshFromShape(Shape=h,LinearDeflection=ld,AngularDeflection=ad); m.removeDuplicatedPoints(); m.removeDuplicatedFacets(); m.harmonizeNormals()
        if m.isSolid() and not m.hasNonManifolds() and m.countComponents()==1: m.write(O+'105_head.stl'); print(f'#mesh closed at {ld}/{ad}, {m.CountFacets} triangles'); return
    raise AssertionError('no closed mesh')
run(main)
