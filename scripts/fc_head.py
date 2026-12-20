import os,sys; sys.path.insert(0,os.environ['SDIR']+'/scripts')
from fc_lib import *
def main():
    Y=np.linspace(-90,90,25); c=[(front(y),y) for y in Y]
    o=[(0,90),(0,181),(4.5,185.5),(38.5,177.5),(42.3,173),(42.3,89.9),(71.3,82.4),(74.3,79.5),(74.3,76.1),(140.4,58.3),(152.2,57.6),(155.2,53.8)]+PRONG+[(155.2,0)]
    own=prism([spl(c)]+lines(o)+lines(mir(o))); m=mid_prism(); wide=m.fuse([m.translated(V(a,b,0)) for a,b in ((-4,0),(0,4),(0,-4))])
    s=slab(0,2.5).common(own.cut(m)).fuse([slab(2.65,5.15).common(own.common(wide)),slab(1.0,5.15).common(own.common(wide).cut(m))])
    lip=prism([spl(c),spl([(front(y)+3,y) for y in Y])]+lines([c[0],(front(-90)+3,-90)])+lines([c[-1],(front(90)+3,90)]))
    sk=[(42.3,89.9),(71.3,82.4),(74.3,79.5)]; walls=[poly([(x,g*y) for x,y in sk]+[(x,g*(y-2.7)) for x,y in sk[::-1]]) for g in (1,-1)]
    rib=[band([(80,g*12),(138,g*12)],1.8) for g in (1,-1)]+[band([(80,g*28.5),(110,g*28),(138,g*22)],1.8) for g in (1,-1)]
    s=s.fuse([slab(1.0,9).common(lip)]+[slab(1.0,SK).common(w) for w in walls]+[own.cut(wide).common(slab(2.0,5.0)).common(r) for r in rib])
    s=s.cut(Part.makeCompound([slab(2.6,14).common(band([(front(y)-3,y),(front(y)+6,y)],2)) for y in (3.8,-3.8,10.9,-10.9,17.6,-17.6,24,-24)]))
    thr=[slot((a,g*y),(94.1,g*y),1.8) for g in (1,-1) for a,y in ((67.7,5.9),(66.3,16),(62.9,24.9),(57.7,32.9))]+[slot((62.4,g*49.7),(101,g*38.2),2.2) for g in (1,-1)]
    thr+=[slot((x,g*(y-h/2+1)),(x,g*(y+h/2-1)),1.9) for g in (1,-1) for x,y,h in ((45.3,81.9,8.5),(49.8,79.3,11.5),(54.2,76.5,14.9),(58.7,75.7,12.6),(63.1,75,11.9),(67.6,72.4,14.9),(71.7,70.2,14))]
    thr+=[hole(x,y,2.2) for x,y in ((95.5,53.3),(95.5,-53.3),(148.8,39),(148.8,-39),(148.8,0))]+[hole(39,g*64,2.4) for g in (1,-1)]+[hole(22,g*y,r) for g in (1,-1) for y,r in ((127,1.6),(134,1.6),(147,2.6),(159,2.6))]
    s=s.cut(Part.makeCompound(thr))
    src=open(S+'/scripts/solve.py',encoding='utf-8').read(); d={}; exec(src[src.index('dots=['):src.index('dA=[')],d)
    s=s.cut(on(-1.5,1.3,[hole(60,0,1.1)]+[hole(x,y,1.1) for x,y in both(d['dots'])]))
    s=s.cut(on(-1.5,1.2,[slot((33,g*68),(45,g*60),10) for g in (1,-1)]+[hole(22,g*y,5.2) for g in (1,-1) for y in (147,159)]))
    s=s.cut(on(-1.5,.6,[band([(9,g*y),(35,g*(y-1.5))],1) for g in (1,-1) for y in (168,170.7,173.4,176.1,178.8)])); done('105_head',s)
run(main)
