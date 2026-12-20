import os,sys; sys.path.insert(0,os.environ['SDIR']+'/scripts')
from fc_lib import *
def hexa(x,y,r): return poly([(x+r*math.cos(math.radians(60*i)),y+r*math.sin(math.radians(60*i))) for i in range(6)])
def heads(ps,r,t0,t1,h,deep,below=False):
    a=slab(t0,t1).common(Part.makeCompound([hole(x,y,r) for x,y in ps])); c=slab(t1-deep,t1+1) if below else slab(t0-1,t0+deep); return a.cut(c.common(Part.makeCompound([hexa(x,y,h) for x,y in ps]))).Solids
def main():
    o=heads([(T+59.2,25.5),(T+59.2,-25.5),(T+79,0)],3.9,-.1,1.35,1.9,.8)+heads([(M+20,53.3),(M+20,-53.3),(M+73.3,39),(M+73.3,-39),(M+73.3,0)],3.35,-.4,.95,1.6,.8)
    o+=heads([(T+222.5,g*y) for g in (1,-1) for y in (90.9,58.3,25.3)],3.3,.1,1.35,1.6,.8)+heads([(22,g*y) for g in (1,-1) for y in (147,159)],4.7,-.2,1.15,2.1,.8)
    o+=heads([(x,g*y) for g in (1,-1) for x,y in ((87.8,68.5),(115.1,60.1),(22,113),(22,120.5))],3.2,-5.2,-4.02,1.5,.7)
    o+=heads([(T+x,g*y) for g in (1,-1) for x,y in ((97,82.7),(147.3,101.3),(197.5,100.2))],3.2,4.75,5.9,1.5,.7,True)+heads([(front(y)+13.8,g*y) for g in (1,-1) for y in (62,122,141,153)],3.4,7.0,8.2,1.6,.7,True)
    c,sn=math.cos(math.radians(20.6)),math.sin(math.radians(20.6)); m=A.Matrix(0,sn,c,R+.4-36*sn, 1,0,0,0, 0,c,-sn,54.0-36*c, 0,0,0,1)
    p=Part.makeCylinder(5,2,V(0,84,1.1)).cut(Part.makeCylinder(2,2,V(0,84,0))); p.transformShape(m,True); o.append(p); print('#screw heads:',len(o)); done('119_fixings',Part.makeCompound(o),3+5+6+4+8+6+8+1)
run(main)
