import os,sys; sys.path.insert(0,os.environ['SDIR']+'/scripts')
from fc_lib import *
def main():
    B=json.load(open(S+'/stirrup.json')); out=[]
    def seg(p,q,t,h,o=2.5):
        p,q=V(*p),V(*q); d=q-p; L=d.Length; d.normalize(); up_=V(0,0,1) if abs(d.z)<.8 else V(1,0,0); n=d.cross(up_); n.normalize(); u=n.cross(d); r=[p-d*o+n*(i*t/2)+u*(j*h/2) for i,j in ((1,1),(-1,1),(-1,-1),(1,-1),(1,1))]; return Part.Face(Part.makePolygon(r)).extrude(d*(L+2*o))
    for g in (1,-1):
        P={n:(x,g*y,z) for n,(x,y,z) in B.items()}
        upl=slab(-4,-.05).common(poly([(80,g*63),(80,g*74),(92,g*74),(122,g*65),(122,g*55),(110,g*55)])); lpl=slab(-4,-.05).common(poly([(16,g*107),(16,g*126),(34,g*126),(41.5,g*121),(41.5,g*107)]))
        zu=ztop(101,64)+3; zl=ztop(36,115)+4
        n0=(38,g*117,zl+2); n1=(50,g*121,-4); h1=(56,g*122,-7); h2=(71,g*122,-4); h3=(74,g*122,6); r1=(100,g*68,zu+1); r2=(80,g*94,24); r3=(56,g*121,-3)
        s=upl.fuse([lpl,seg(n0,n1,5,13),seg(n1,h1,5,13),seg(h1,h2,5,11),seg(h2,h3,5,9),seg(r1,r2,11,5),seg(r2,r3,11,5)])
        hd=Part.Shape(); hd.read(S+'/v6/parts/105_head.brep'); md=Part.Shape(); md.read(S+'/v6/parts/107_mid.brep'); s=s.cut(hd).cut(md); so=sorted(s.Solids,key=lambda q:-q.Volume); print('#bar pieces, cm3:',[round(q.Volume/1000,2) for q in so][:5]); s=so[0]
        s=s.cut(Part.makeCompound([hole(x,g*y,2.1) for x,y in ((87.8,68.5),(115.1,60.1),(22,113),(22,120.5))])); out.append(s)
    done('115_stirrup_bars',Part.makeCompound(out),2)
run(main)
