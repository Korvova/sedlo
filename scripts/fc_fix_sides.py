import os,sys; sys.path.insert(0,os.environ['SDIR']+'/scripts')
from fc_lib import *
def main():
    d=S+'/v6/parts/'; a=Part.Shape(); a.read(d+'594_cantle_sides.brep'); t=Part.Shape(); t.read(d+'103_seat.brep'); out=[]
    cl=[t.translated(V(*q)) for q in ((0,0,0),(.4,0,0),(0,0,-.4))]
    for q in a.Solids:
        r=q
        for c in cl: r=r.cut(c)
        so=sorted(r.Solids,key=lambda s:-s.Volume); print('#pieces after trimming, cm3:',[round(s.Volume/1000,2) for s in so][:6]); out.append(so[0].removeSplitter())
    c=Part.makeCompound(out); assert all(s.isValid() for s in out); print(f'#overlap with the seat now: {c.common(t).Volume:.2f} mm3, gap {c.distToShape(t)[0]:.2f} mm'); done('594_cantle_sides',c,2)
run(main)
