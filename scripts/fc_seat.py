import os,sys; sys.path.insert(0,os.environ['SDIR']+'/scripts')
from fc_lib import *
VAR=os.environ['VARIANT']; SKD={'A':SK,'B':(lambda x:SK(x)+.45),'C':SK}[VAR]; RB={'A':5.2,'B':5.2,'C':4.6}[VAR]; S0={'A':1.0,'B':1.0,'C':.6}[VAR]
def main():
    t=lambda p:[(T+x,y) for x,y in p]; own=seat_prism(); base=slab(0,2.5).common(own)
    X=np.linspace(T,R,22); sk=[prism([spl([(x,g*hw(x)) for x in X]),spl([(x,g*ins(x,2.6)) for x in X])]+lines([(T,g*hw(T)),(T,g*ins(T,2.6))])+lines([(R,g*hw(R)),(R,g*ins(R,2.6))])) for g in (1,-1)]
    skirt=[slab(S0,SKD).common(p) for p in sk]
    inner=[(47,64.2),(80,64.2),(102,64.6),(126.7,77.7),(150,82.6),(169.5,83.8),(195.8,81.9),(215,76.5),(232,69.8)]
    long1=[(90,17),(130,21.8),(169.5,25.3),(200,26.6),(228,27)]; diag=[(90.3,44.6),(120,57),(150,69.3),(186,81)]
    rib=[]
    for g in (1,-1):
        h=lambda p:t([(x,g*y) for x,y in p]); rib+=[band(h(p),2) for p in (inner,long1,diag)]
        rib+=[band(h(p),2) for p in ([(169.5,25),(169.5,83.8)],[(203.2,26),(203.2,81)],[(226.7,26),(226.7,72)],[(175,8.6),(198,8.6)],[(175,8.6),(169.5,25)],[(198,8.6),(203.2,26)])]
    rib+=[band(t(p),2) for p in ([(90,-64.2),(90,64.2)],[(175,-8.6),(175,8.6)],[(186.5,-26),(186.5,26)],[(198,-8.6),(198,8.6)])]
    body=own.common(slab(2.0,RB)); ribs=[body.common(r) for r in rib]
    s=chk('skirt',base.fuse(skirt)); s=chk('ribs',s.fuse(ribs))
    thru=[slot(*t([(199,g*42.3),(245,g*42.3)]),2.9) for g in (1,-1)]+[hole(T+199,g*42.3,3.2) for g in (1,-1)]
    thru=[thru[0].fuse(thru[2]),thru[1].fuse(thru[3])]+[hole(T+x,y,2.2) for x,y in ((59.2,25.5),(59.2,-25.5),(79,0))]+[hole(T+222.5,g*y,2.1) for g in (1,-1) for y in (90.9,58.3,25.3)]
    s=chk('through holes',s.cut(Part.makeCompound(thru)))
    cb=[hole(T+x,y,4.2) for x,y in ((59.2,25.5),(59.2,-25.5),(79,0))]+[poly(t([(217,g*(y-6.8)),(230,g*(y-6.8)),(230,g*(y+6.8)),(217,g*(y+6.8))])).fuse(hole(T+217,g*y,6.8)) for g in (1,-1) for y in (90.9,58.3,25.3)]
    s=chk('screw pockets',s.cut(on(-1.5,1.4,cb)))
    dots=[((px-909)*.4402,(522.5-py)*.4402) for px,py in ((964,380),(975,379),(986,376),(997,373),(1007,370),(1018,366),(1028,361),(1038,356),(1047,349))]
    sm=[hole(T+x,y,1.25) for x,y in both(dots)]+[hole(T+232,y,1.3) for y in (13.6,-13.6,37,-37,47.6,-47.6,74.8,-74.8,103.4,-103.4,121,-121)]
    s=chk('small holes',s.cut(on(-1.5,1.2,sm)))
    e=[]
    for g in (1,-1):
        e+=[band(t([(x,g*(y-l)),(x,g*(y+l))]),.8) for x,y,l in ((76.6,77.3,5.1),(102.1,95.1,5.3),(127.3,108.8,5.3),(152.7,126.4,5.2),(178.4,127.8,5.2),(89.4,88,3.1),(114.9,105.6,3.1),(140,122.6,3.3),(165.5,130.5,3.1))]
        e.append(band(t([(x,g*y) for x,y in ((90.2,45.8),(119,59.6),(146,72.4),(172,79.5),(191.9,82.3))]),1))
        for c,x,y in (('6',76.6,67.6),('5',102.3,85.5),('4',127.2,99.6),('3',152.9,116.2),('2',178,118.6)): e+=text(c,T+x,g*y,4.2)
    e+=[band(t([(98.6,0),(177.9,0)]),1)]+text('17.5',T+69,0,4.6)
    s=chk('engraving',s.cut(on(-1.5,.5,e))); done('103_seat',s)
    I=[]; Xi=np.linspace(50,229,18); fi=cubic(*zip(*inner))
    for g in (1,-1):
        a=[(T+x,g*(ins(T+x,3.1))) for x in Xi]; b=[(T+x,g*(fi(x)+1.4)) for x in Xi]; p=prism([spl(a),spl(b)]+lines([a[0],b[0]])+lines([a[-1],b[-1]])); q=slab(2.7,4.7).common(p)
        I.append(q.cut(Part.makeCompound([hole(T+x,g*y,1.8) for x,y in ((97,82.7),(147.3,101.3),(197.5,100.2))])))
    done('281_inserts',Part.makeCompound(I),2)
run(main)
