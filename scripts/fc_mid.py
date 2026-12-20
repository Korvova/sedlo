import os,sys; sys.path.insert(0,os.environ['SDIR']+'/scripts')
from fc_lib import *
def main():
    own,o=mid_prism(),seat_prism(); wide=o.fuse([o.translated(V(a,b,0)) for a,b in ((-4,0),(0,4),(0,-4))])
    s=slab(0,2.5).common(own.cut(o)).fuse([slab(2.65,5.15).common(own.common(wide)),slab(1.0,5.15).common(own.common(wide).cut(o))])
    e=[(M,79.7),(M+70.4,61.6),(M+80.2,60.8)]; sk=[poly([(x,g*y) for x,y in e]+[(x,g*(y-2.7)) for x,y in e[::-1]]) for g in (1,-1)]
    rib=[band([(M+82,y),(M+126,y)],2) for y in (0,14,-14)]+[band([(M+x,-26),(M+x,26)],2) for x in (82,98,114)]
    s=s.fuse([slab(1.0,SK).common(p.cut(o)) for p in sk]+[own.cut(wide).common(slab(2.0,5.0)).common(r) for r in rib])
    s=s.cut(on(2.4,6,[poly([(x-(0 if x<160 else -.4),g*(y+(.4 if y>41 else -.4 if y<35 else 0))) for x,y in PRONG]) for g in (1,-1)]))
    h=[(20,53.3),(20,-53.3),(73.3,39),(73.3,-39),(73.3,0)]
    s=s.cut(Part.makeCompound([hole(M+x,y,2.2) for x,y in h+[(140,24.2),(140,-24.2),(158.9,0)]]+[hole(M+x,g*y,2.0) for g in (1,-1) for x,y in ((12.3,68.5),(39.6,60.1))]))
    s=s.cut(on(-1.5,1.0,[hole(M+x,y,3.6) for x,y in h])); done('107_mid',s)
run(main)
