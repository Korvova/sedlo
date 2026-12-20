import os,sys; sys.path.insert(0,os.environ['SDIR']+'/scripts')
from fc_bolts4 import *
def main():
    W=CW; U0,V0=PIV; P=np.array(json.load(open(S+'/contours/cantle_5C.json'))['points'])*1.05; half=[(float(np.abs(P[np.abs(P[:,1]-v)<.9,0]).max()),float(v)) for v in (40,52,66,80,94,108,120,131,140,147,152)]; arc=half+[(0,float(P[:,1].max()))]+[(-u,v) for u,v in half[::-1]]
    def inset(d):
        a=np.array(arc); t=np.gradient(a,axis=0); n=np.c_[-t[:,1],t[:,0]]/np.linalg.norm(t,axis=1)[:,None]; s=1 if (a+n)[11][1]<a[11][1] else -1; return [tuple(q) for q in a+n*d*s]
    ext=lambda e,w0,w1:(lambda f:(f.translate(V(0,0,w0)),f.extrude(V(0,0,w1-w0)))[1])(Part.Face(Part.Wire(Part.__sortEdges__(e)))); cyl=lambda u,v,r,w0,w1: Part.makeCylinder(r,w1-w0,V(u,v,w0)); box=lambda u0,u1,v0,v1,w0,w1: Part.makeBox(abs(u1-u0),v1-v0,w1-w0,V(min(u0,u1),v0,w0))
    at=lambda g,a,r=57:(g*(U0+r*math.cos(math.radians(a))),V0+r*math.sin(math.radians(a)))
    a0=arc[0]; low=[(120,56),(42.7,43.8),(42.7,36.3),(-42.7,36.3),(-42.7,43.8),(-120,56)]; out=lambda w0,w1: ext([spl(arc)]+lines([a0]+low+[(-a0[0],a0[1])]),w0,w1)
    ring=lambda g,r0,r1,w0,w1: Part.makeCylinder(r1,w1-w0,V(g*U0,V0,w0)) if r0==0 else Part.makeCylinder(r1,w1-w0,V(g*U0,V0,w0)).cut(Part.makeCylinder(r0,w1-w0+2,V(g*U0,V0,w0-1)))
    def sector(g,r0,r1,a0_,a1_,w0,w1): return ring(g,r0,r1,w0,w1).common(ext(lines([(g*U0,V0)]+[at(g,a,110) for a in np.linspace(a0_,a1_,9)]+[(g*U0,V0)]),w0-1,w1+1))
    ia=inset(2.7); rim=ext([spl(arc),spl(ia)]+lines([arc[0],ia[0]])+lines([arc[-1],ia[-1]]),0,W); full=out(1.65,5.5); keep=[sector(g,0,72.2,-2,104,1.6,5.6) for g in (1,-1)]
    ribs=[q for r in [box(x-1,x+1,37,160,1.65,5.5) for x in (24,-24,62,-62)]+[sector(g,72.2,74.2,-2,100,1.65,5.5) for g in (1,-1)] for q in r.common(full).cut(keep).Solids]
    med=box(-41.5,41.5,14.6,37.4,0,W).cut([box(u-1.6,u+1.6,21.5,33,-1,5) for u in (-18.9,-11.5,-4,4,11.5,18.9)])
    body=out(5.4,W).fuse([rim,cyl(0,84,6.5,1.65,5.5),med]+ribs).cut([cyl(0,84,2.2,-1,9)]+[cyl(*at(g,a),1.7,-1,9) for g in (1,-1) for a in (50,80)]); body=big(chk('body',body))
    ic=inset(2.95); cover=big(ext([spl(ic)]+lines([ic[0],(118.2,56.1),(42.9,44.2),(42.9,38),(-42.9,38),(-42.9,44.2),(-118.2,56.1),ic[-1]]),0,1.6).cut([cyl(0,84,2.2,-1,3),cyl(0,84,13,-1,.5)])); lat=[]
    for g in (1,-1):
        L=[(g*u,v) for u,v in ((134.4,0),(125.9,39),(119,54.9),(43.3,42.9),(43.3,14.7))]; lo=[(g*u,v) for u,v in ((43.3,14.7),(67,11.7),(101,5.4),(134.4,0))]; s=ext(lines(L)+[spl(lo)],.3,W); cells=[]; vb=lambda u: float(np.interp(u,[43,67,101,134],[14.7,11.7,5.4,0]))+3.4; vt=lambda u: float(np.interp(u,[43,120,127],[42.5,54.5,40]))-12
        for u0 in np.arange(46.5,122,7.4):
            u1=u0+5.2
            for a,b in ((max(vb(u0),vb(u1)),min(vt(u0),vt(u1))),(max(vt(u0),vt(u1))+2.6,min(vt(u0),vt(u1))+9.6)):
                if b-a>4: cells.append(box(g*u0,g*u1,a,b,-1,5.2))
        s=s.cut(cells).fuse([cyl(g*u,v,4,.3,W) for u,v in ((58.3,27.6),(90.2,28))]+[sector(g,44,70,8,97,1.8,5.2)])
        for a in (50,80):                                            # slots run the way the post travels when the side turns down
            for hw_,w0,w1 in ((1.75,1,6),(3.25,1,3.6)): s=s.cut([sector(g,57-hw_,57+hw_,a-.3,a+10.3,w0,w1),cyl(*at(g,a-.3),hw_,w0,w1),cyl(*at(g,a+10.3),hw_,w0,w1)])
        lat.append(big(chk('side',s)))
    def ghost(g):                                                       # the side a little oversize, without pockets
        e=[(g*u,v) for u,v in ((135,-.6),(126.4,39.2),(119.4,55.4),(43.05,43.3),(43.05,14.4))]; lo=[(g*u,v) for u,v in ((43.05,14.4),(67,11.4),(101,5.1),(135,-.6))]
        return [ext(lines(e)+[spl(lo)],.05,W+.1),sector(g,43.7,70.3,8,98,1.62,5.38)]
    tr=[]
    for g in (1,-1):
        for q in ghost(g):
            for th in np.arange(0,10.01,1): k_=q.copy(); k_.rotate(V(g*U0,V0,0),V(0,0,1),-g*float(th)); tr.append(k_)
    body=big(chk('clearance in the body',body.cut(tr))); cover=big(chk('clearance in the cover',cover.cut(tr)))
    print('#travel test: each side turns about its inner lower corner'); scr=[(g,cyl(*at(g,a),2.75,1.9,3.6).fuse(cyl(*at(g,a),1.45,3.6,W))) for g in (1,-1) for a in (50,80)]; worst=0
    for th in (0,2.5,5,7.5,10):
        r=[]
        for g,s in zip((1,-1),lat):
            q=s.copy(); q.rotate(V(g*U0,V0,0),V(0,0,1),-g*th); v=[q.common(body).Volume,q.common(cover).Volume,sum(q.common(k).Volume for h,k in scr if h==g)]; r.append([round(x,1) for x in v]); worst=max(worst,*v)
        print(f'#  {th:4.1f} deg: overlap mm3 with body / cover / screws: {r[0]}, other side {r[1]}')
    assert worst<3,'the mechanism jams'
    m=A.Matrix(0,s_,c_,OX-36*s_, 1,0,0,0, 0,c_,-s_,54.0-36*c_, 0,0,0,1)
    def world(s): q=s.copy(); q.transformShape(m,True); return q
    t=load('103_seat','/v6/b3_s175/'); cl=[t.translated(V(*q)) for q in ((0,0,0),(.4,0,0),(0,0,-.4))]; sides=[]
    for g,s in zip((1,-1),lat):
        q=s.copy(); q.rotate(V(g*U0,V0,0),V(0,0,1),-g*NEU); q=world(q)
        for k_ in cl: q=q.cut(k_)
        sides.append(big(q))
    done('595_cantle_body',big(drill('595_cantle_body',world(body)))); done('596_cantle_cover',world(cover)); done('594_cantle_sides',big(drill('594_cantle_sides',Part.makeCompound(sides)),2),2)
    json.dump(dict(neutral=NEU,pivot=[list(cw(g*U0,V0,0)) for g in (1,-1)],axis=[c_,0,-s_],bolts=[dict(g=b['g'],m=b['m'],l=b['l'],p=list(b['p']),n=list(b['n']),nut=b['nut'],parts=b['parts']) for b in bolts() if b['g'] in 'HIJ']),open(PD+'/cantle.json','w'))
run(main)
