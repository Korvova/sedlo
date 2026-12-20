# the shallow recess round the cover screw goes: full 1.6 mm of plastic there and the screw head sits on it
import os,sys; sys.path.insert(0,os.environ['SDIR']+'/scripts')
from fc_bolts4 import *
def main():
    c=Part.Shape(); c.read(S+'/v6/b3_cantle/596_cantle_cover.brep'); m=A.Matrix(0,s_,c_,OX-36*s_, 1,0,0,0, 0,c_,-s_,54.0-36*c_, 0,0,0,1)
    d=Part.makeCylinder(13.2,.5,V(0,84,0)).cut(Part.makeCylinder(2.2,3,V(0,84,-1))); d.transformShape(m,True); k=c.fuse(d); r=k.removeSplitter(); k=r if r.isValid() and len(r.Solids)==1 else k
    assert k.isValid() and len(k.Solids)==1; print(f'#cover {c.Volume:.0f} -> {k.Volume:.0f} mm3, expected +{math.pi*(13**2-2.2**2)*.5:.0f}'); done('596_cantle_cover',k)
run(main)
