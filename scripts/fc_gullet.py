import os,sys; sys.path.insert(0,os.environ['SDIR']+'/scripts')
from fc_lib import *
def main():
    Y=np.linspace(-150,150,41); a=[(front(y)+3.6,y) for y in Y]; b=[(front(y)+24,y) for y in Y]
    end=lambda g:[Part.Arc(V(a[-1 if g>0 else 0][0],g*150,0),V(13.8,g*160,0),V(b[-1 if g>0 else 0][0],g*150,0)).toShape()]
    bar=slab(2.95,6.95).common(prism([spl(a),spl(b)]+end(1)+end(-1))); bar=bar.cut(Part.makeCompound([hole(front(y)+13.8,g*y,2.4) for g in (1,-1) for y in (62,122,141,153)])); done('111_gullet_bar',bar)
    A2=[(front(y)+3.1,y) for y in np.linspace(100,150,8)]; pts=[]
    for g in (1,-1):
        reg=poly([(1,g*108),(1,g*180),(5,g*184),(38,g*176),(41,g*172),(41,g*108)]); ch=poly([(3.1,g*100),(24.5,g*100),(24.5,g*161.5),(3.1,g*161.5)]); pts.append(slab(2.95,6.6).common(reg.cut(ch)))
    done('117_points',Part.makeCompound(pts),2)
run(main)
