import os,sys; sys.path.insert(0,os.environ['SDIR']+'/scripts')
from fc_lib import *
def main():
    # local frame: u across, v up the cantle, w depth behind the front face; then leaned back 20.6 deg
    P=np.array(json.load(open(S+'/contours/cantle_5C.json'))['points'])*1.05; arc=[]
    for v in (40,52,66,80,94,108,120,131,140,147,152): arc.append((float(np.abs(P[np.abs(P[:,1]-v)<.9,0]).max()),float(v)))
    top=float(P[:,1].max()); arc=arc+[(0,top)]+[(-u,v) for u,v in arc[::-1]]; W=5.5; print('#arc',[(round(u,1),v) for u,v in arc[:12]])
    ext=lambda e,w0,w1:(lambda f:(f.translate(V(0,0,w0)),f.extrude(V(0,0,w1-w0)))[1])(Part.Face(Part.Wire(Part.__sortEdges__(e))))
    cyl=lambda u,v,r,w0,w1: Part.makeCylinder(r,w1-w0,V(u,v,w0)); box=lambda u0,u1,v0,v1,w0,w1: Part.makeBox(u1-u0,v1-v0,w1-w0,V(u0,v0,w0))
    a0=arc[0]; cov=[a0,(120,56),(42.7,43.8),(42.7,36.3),(-42.7,36.3),(-42.7,43.8),(-120,56),(-a0[0],a0[1])]
    body=ext([spl(arc)]+lines(cov),0,W)
    med=box(-41.5,41.5,14.6,37.5,0,W).cut(Part.makeCompound([box(u-1.6,u+1.6,21.5,33,-1,3.8) for u in (-18.9,-11.5,-4,4,11.5,18.9)]))
    main=body.fuse(med).cut(Part.makeCompound([cyl(0,84,13,-1,1.2).fuse(cyl(0,84,3.1,-1,10)).fuse(cyl(0,84,5.4,-1,3.2))]+[cyl(g*25.3,28.4,1.7,-1,7) for g in (1,-1)]))
    lat=[]
    for g in (1,-1):
        L=[(g*u,v) for u,v in ((134.4,0),(126.6,39.2),(119.6,55.2),(43.3,43),(43.3,14.7))]; low=[(g*u,v) for u,v in ((43.3,14.7),(67,11.7),(101,5.4),(134.4,0))]
        s=ext(lines(L)+[spl(low)],.3,W)
        cells=[]
        for u0 in np.arange(46.5,122,7.4):
            u1=u0+5.2; vb=lambda u: float(np.interp(u,[43,67,101,134],[14.7,11.7,5.4,0]))+3.4; vt=lambda u: float(np.interp(u,[43,120,127],[42.5,54.5,40]))-12
            for lo,hi in ((max(vb(u0),vb(u1)),min(vt(u0),vt(u1))),(max(vt(u0),vt(u1))+2.6,min(vt(u0),vt(u1))+9.6)):
                if hi-lo>4: cells.append(box(*sorted((g*u0,g*u1)),lo,hi,-1,3.8))
        bos=[cyl(g*u,v,4,.3,W) for u,v in ((58.3,27.6),(90.2,28))]
        s=s.cut(Part.makeCompound(cells)).fuse(bos).cut(Part.makeCompound([cyl(g*u,v,1.7,-1,7) for u,v in ((58.3,27.6),(90.2,28))])); lat.append(s)
    # (u,v,w) -> world: u=-Y side kept symmetric, v up/back, w backwards
    c,sn=math.cos(math.radians(20.6)),math.sin(math.radians(20.6)); ox,oz=R+.4,54.0
    m=A.Matrix(0,sn,c,ox-36*sn, 1,0,0,0, 0,c,-sn,oz-36*c, 0,0,0,1)
    f=lambda s:(s.transformGeometry(m) if False else s.transformShape(m,True) or s)
    out=[]
    for s in [main]+lat: q=s.copy(); q.transformShape(m,True); out.append(q)
    done('592_cantle_body',out[0]); done('594_cantle_sides',Part.makeCompound(out[1:]),2)
run(main)
