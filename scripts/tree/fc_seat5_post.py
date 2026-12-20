import os,sys; sys.path.insert(0,os.environ['SDIR']+'/scripts')
from fc_bolts4 import *
def drill1(name,s):                                        # one hole at a time, each result checked, the tool nudged if the kernel slips
    n=0
    for b in bolts():
        if name not in b['parts']: continue
        ok=False
        for ang,d in ((0,0),(37,0),(90,0),(11,.02),(143,.03),(200,-.02)):
            # B holes already exist as vertical ones of the same size: a nearly coincident cylinder breaks the kernel, so the tool is a little wider
            t=Part.makeCylinder(2.5,b['nut']+14,b['p']+b['n']*9,b['n']*-1) if b['g']=='B' else tool(b); t.rotate(b['p'],b['n'],ang); t.translate(V(d,d*.7,0))
            try: q=s.cut(t)
            except Exception: continue
            if q.isValid() and len(q.Solids)==1 and s.Volume-600<q.Volume<s.Volume+60: s=q; ok=True; n+=1; break
        assert ok,'hole %s at X %.0f Y %.0f could not be drilled'%(b['g'],b['p'].x,b['p'].y)
    print(f'#  {name}: {n} holes drilled one by one'); return s
VAR=os.environ['VARIANT']; SKD={'A':SK,'B':(lambda x:SK(x)+.45),'C':SK}[VAR]; RB={'A':5.2,'B':5.2,'C':4.6}[VAR]; S0={'A':1.0,'B':1.0,'C':.6}[VAR]
def main():
    t=lambda p:[(mp(T+x),y) for x,y in p]; own=seat_prism(); base=slab(0,2.5).common(own)
    X=np.linspace(T,R,22); sk=[prism([spl([(x,g*hw(x)) for x in X]),spl([(x,g*ins(x,2.6)) for x in X])]+lines([(T,g*hw(T)),(T,g*ins(T,2.6))])+lines([(R,g*hw(R)),(R,g*ins(R,2.6))])) for g in (1,-1)]
    skirt=[slab(S0,SKD).common(p) for p in sk]
    inner=[(47,64.2),(80,64.2),(102,64.6),(126.7,77.7),(150,82.6),(169.5,83.8),(195.8,81.9),(215,76.5),(232,69.8)]
    long1=[(90,17),(130,21.8),(169.5,25.3),(200,26.6),(228,27)]; diag=[(90.3,44.6),(120,57),(150,69.3),(186,81)]
    rib=[]
    for g in (1,-1):
        h=lambda p:t([(x,g*y) for x,y in p]); rib+=[band(h(p),2) for p in (inner,long1,diag)]
        rib+=[slot(*h(p),w) for p,w in (([(169.5,15),(169.5,39.6)],2),([(169.5,45),(169.5,83)],2),([(163.3,26.2),(163.3,39.6)],1.7),([(163.3,45),(163.3,57)],1.7),([(163.3,57),(169.5,57)],1.7),([(203.2,15),(203.2,38.8)],2),([(203.2,45.9),(203.2,80)],2),([(203.2,38.6),(226.7,38.6)],1.6),([(203.2,46),(226.7,46)],1.6),([(226.7,0),(226.7,38.6)],2),([(226.7,46),(226.7,71)],2),([(169.5,15),(175,8.6)],2),([(203.2,15),(198,8.6)],2),([(175,8.6),(198,8.6)],2),([(179,15.4),(193,15.4)],1.6),([(169.5,15.4),(173,15.4)],1.6),([(199.5,15.4),(203.2,15.4)],1.6),([(176,19),(176,26)],1.6),([(196.8,19),(196.8,26)],1.6),([(176,8.6),(176,12)],1.6),([(196.8,8.6),(196.8,12)],1.6))]
    rib+=[slot(*t(p),w) for p,w in (([(90,-64.2),(90,64.2)],2),([(176,-8.6),(176,8.6)],1.8),([(186.5,-25.5),(186.5,25.5)],1.8),([(196.8,-8.6),(196.8,8.6)],1.8))]
    body=own.common(slab(2.0,RB)); ribs=[q for r in rib for q in body.common(r).Solids]
    s=chk('skirt',base.fuse(skirt)); s=chk('ribs',s.fuse(ribs))
    thru=[slot(*t([(199,g*42.3),(245,g*42.3)]),2.9) for g in (1,-1)]+[hole(mp(T+199),g*42.3,3.2) for g in (1,-1)]
    thru=[thru[0].fuse(thru[2]),thru[1].fuse(thru[3])]+[hole(mp(T+x),y,2.2) for x,y in ((59.2,25.5),(59.2,-25.5),(79,0))]
    s=chk('through holes',s.cut(Part.makeCompound(thru)))
    cb=[hole(mp(T+x),y,4.2) for x,y in ((59.2,25.5),(59.2,-25.5),(79,0))]
    s=chk('screw pockets',s.cut(on(-1.5,1.4,cb)))
    dots=[((px-909)*.4402,(522.5-py)*.4402) for px,py in ((964,380),(975,379),(986,376),(997,373),(1007,370),(1018,366),(1028,361),(1038,356),(1047,349))]
    sm=[hole(mp(T+x),y,1.25) for x,y in both(dots)]+[hole(mp(T+232),y,1.3) for y in (13.6,-13.6,37,-37,47.6,-47.6,74.8,-74.8,103.4,-103.4,121,-121)]
    s=chk('small holes',s.cut(on(-1.5,1.2,sm)))
    e=[]
    for g in (1,-1):
        e+=[band([(T+x+DS,g*(ty(x,y)-l)),(T+x+DS,g*(ty(x,y)+l))],.8) for x,y,l in ((76.6,77.3,5.1),(102.1,95.1,5.3),(127.3,108.8,5.3),(152.7,126.4,5.2),(178.4,127.8,5.2),(89.4,88,3.1),(114.9,105.6,3.1),(140,122.6,3.3),(165.5,130.5,3.1))]
        e.append(band(t([(x,g*y) for x,y in ((90.2,45.8),(119,59.6),(146,72.4),(172,79.5),(191.9,82.3))]),1))
        for c,x,y in (('6',76.6,67.6),('5',102.3,85.5),('4',127.2,99.6),('3',152.9,116.2),('2',178,118.6)): e+=text(c,T+x+DS,g*ty(x,y),4.2)
    e+=[band(t([(98.6,0),(177.9,0)]),1)]+text(SIZE,T+69,0,4.6)
    s=chk('engraving',s.cut(on(-1.5,.5,e))); done('103_seat',s)
    I=[]; Xi=np.linspace(50,229,18); fi=cubic(*zip(*inner))
    for g in (1,-1):
        a=[(mp(T+x),g*(ins(mp(T+x),3.1))) for x in Xi]; b=[(mp(T+x),g*(fi(x)+1.4)) for x in Xi]; p=prism([spl(a),spl(b)]+lines([a[0],b[0]])+lines([a[-1],b[-1]])); q=slab(2.7,4.7).common(p)
        I.append(q.cut(Part.makeCompound([hole(mp(T+x),g*y,1.8) for x,y in ((97,82.7),(147.3,101.3),(197.5,100.2))])))
    done('281_inserts',Part.makeCompound(I),2)
def post():
    L=lambda n: load(n,PD.replace(S,'')+'/'); s=L('103_seat'); I=L('281_inserts'); H=[b for b in bolts() if b['g']=='H']; face=[b['p']-b['n']*TB for b in H]
    # screw seats: a boss under the seat, a trough along the screw and a bearing wall square to it
    boss=[sorted(Part.makeCylinder(8.5,15.4,o+b['n']*.6,b['n']).common(slab(.2,18)).Solids,key=lambda q:-q.Volume)[0] for o,b in zip(face,H)]
    s=chk('screw bosses',big(s.fuse(boss))); s=chk('screw troughs',big(s.cut([Part.makeCylinder(6.5,40,b['p'],b['n']) for b in H])))
    ax=[tool(b) for b in H]+[Part.makeCylinder(8.9,24,o+b['n']*.2,b['n']) for o,b in zip(face,H)]
    done('281_inserts',Part.makeCompound([big(q.cut(ax)) for q in I.Solids]),2); s=big(drill1('103_seat',s)); done('103_seat',s)
    done('301_seat_splice',slab(2.75,5.2).common(poly([(mp(T+93),-14),(mp(T+160),-14),(mp(T+160),14),(mp(T+93),14)])))
    json.dump([dict(g=b['g'],m=b['m'],l=b['l'],p=list(b['p']),n=list(b['n']),nut=b['nut'],parts=b['parts']) for b in bolts() if b['g'] in 'BH'],open(PD+'/bolts.json','w'))
run(post)
