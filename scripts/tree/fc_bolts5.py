# One table of bolts drives both the holes and the bolt models, so they cannot drift apart.
from fc_lib3 import *
MJ=json.load(open(S+'/metal.json')); YY=np.array(MJ['Y'])
def strip_at(y): f=lambda K:V(*[float(np.interp(y,YY,np.array(MJ[K])[:,i])) for i in range(3)]); return f('C'),f('N')
SH={'M3':(1.45,1.7,2.75,1.7,3.1,2.4,3.1),'M4':(1.95,2.2,3.5,2.1,3.9,3.2,3.95),'M5':(2.45,2.7,4.5,2.6,4.9,4.0,4.5)}   # shank r, hole r, head r, head h, recess r, nut h, nut corner r
def axis(x,y): gx=(ztop(x+1,y)-ztop(x-1,y))/2; gy=(ztop(x,y+1)-ztop(x,y-1))/2; n=V(-gx,-gy,1); n.normalize(); return V(x,y,ztop(x,y)),n
G2=lambda l:[(x,g*y) for g in (1,-1) for x,y in l]
TAB=[('A','M4',10,-1.0,-5.2,G2([(M+20,53.3),(M+73.3,39)])+[(M+73.3,0)],'105_head 107_mid'),('B','M4',10,-1.4,-5.2,[(T+59.2,25.5),(T+59.2,-25.5),(T+79,0)],'107_mid 103_seat'),
 ('G','M3',10,0,-6.65,G2([(6.5,140),(37.5,140)]),'105_head 117_points')]
c_,s_=math.cos(math.radians(20.6)),math.sin(math.radians(20.6)); SHIFT=.25; CW=7.6; TB=3.4; NEU=5.0; PIV=(43.3,14.7); OX=R+.4+SHIFT
def cw(u,v,w): return V(OX+(v-36)*s_+w*c_, u, 54.0+(v-36)*c_-w*s_)
def bolts():
    L=[]
    for g,m,l,h0,nt,ps,parts in TAB:
        for x,y in ps: p,n=axis(x,y); L.append(dict(g=g,m=m,l=l,p=p+n*h0,n=n,nut=h0-nt,parts=parts.split(),rec=h0<0))
    for y,m,l,h0 in ((20.45,'M4',14,0),(50,'M4',14,0),(147,'M5',12,-1.2),(159,'M5',12,-1.2)):
        for g in (1,-1): p,n=strip_at(g*y); o=float(np.interp(g*y,YY,MJ['off'])); L.append(dict(g='C' if m=='M4' else 'D',m=m,l=l,p=p+n*(o+h0),n=n,nut=o+h0+4.08,parts=['105_head','401_strip'],rec=h0<0))
    for q,n,st,parts,gr in (([[a-2*c for a,c in zip(p,MJ['nU'])] for p in MJ['E']],MJ['nU'],MJ['stackE']-2,['402_plates','302_spacers_top','107_mid','105_head','404_backing'],'E'),(MJ['F'],MJ['nL'],MJ['stackF'],['402_plates','303_spacers_bottom','105_head','401_strip'],'F')):
        for p in q:
            for g in (1,-1): L.append(dict(g=gr,m='M4',l=25 if gr=='E' else 16,p=V(p[0],g*p[1],p[2]),n=V(n[0],g*n[1],n[2]),nut=st,parts=parts,rec=False))
    f=V(-c_,0,s_)
    for g in (1,-1):
        for u,v in ((25.3,28.4),(58.3,27.6),(90.2,28.0)):
            du,dv,ca_,sa_=u-PIV[0],v-PIV[1],math.cos(math.radians(NEU)),math.sin(math.radians(NEU)); U_,V_=(PIV[0]+du*ca_+dv*sa_,PIV[1]-du*sa_+dv*ca_) if u>42 else (u,v)
            o=cw(g*U_,V_,0); t=0
            while o.z+f.z*t < ztop(o.x+f.x*t,o.y) and t<40: t+=.05      # distance from the cantle face to the top of the seat
            L.append(dict(g='H',m='M3',l=16,p=o+f*TB,n=f,nut=TB+CW+.02,parts=['103_seat','595_cantle_body' if u<42 else '594_cantle_sides'],rec=False))
    for g in (1,-1):
        for a in (50,80): L.append(dict(g='I',m='M3',l=8,p=cw(g*(PIV[0]+57*math.cos(math.radians(a))),PIV[1]+57*math.sin(math.radians(a)),3.6),n=f,nut=4.02,parts=['594_cantle_sides','595_cantle_body'],rec=False))
    L.append(dict(g='J',m='M4',l=12,p=cw(0,84,0),n=f,nut=CW+.02,parts=['596_cantle_cover','595_cantle_body'],rec=False))
    return L
def tool(b):
    sr,hr,*_,=SH[b['m']]; rr=SH[b['m']][4]; t=Part.makeCylinder(hr,b['nut']+14,b['p']+b['n']*9,b['n']*-1)
    return t.fuse(Part.makeCylinder(rr+.15,7,b['p'],b['n'])) if b['rec'] else t
def hexp(r,h,p,n):
    q=A.Rotation(V(0,0,1),n); w=Part.makePolygon([p+q.multVec(V(r*math.cos(math.radians(60*i)),r*math.sin(math.radians(60*i)),0)) for i in range(7)]); return Part.Face(w).extrude(n*h)
def model(b):
    sr,hr,he,hh,_,nh,nr=SH[b['m']]; p,n=b['p'],b['n']; s=Part.makeCylinder(he,hh,p,n).fuse(Part.makeCylinder(sr,b['l'],p,n*-1)).cut(hexp(sr*.75,hh*.7+1,p+n*(hh*.3),n)).removeSplitter()
    q=p-n*(b['nut']+nh); return s,hexp(nr,nh,q,n).cut(Part.makeCylinder(sr+.05,nh+2,q-n,n))
def sheet(C,N,W,hw,t0,t1):
    C,N,W=map(np.array,(C,N,W)); n=len(C); t0,t1=[np.broadcast_to(np.array(t,float),(n,)) for t in (t0,t1)]
    def sf(t): q=Part.BSplineSurface(); q.interpolate([[V(*(C[i]-N[i]*t[i]+W[i]*w)) for w in np.linspace(-hw,hw,5)] for i in range(n)]); return q
    a,b=sf(t0),sf(t1); u0,u1,v0,v1=a.bounds(); p0,p1,q0,q1=b.bounds(); F=[a.toShape(),b.toShape()]
    for c,d in ((a.uIso(u0),b.uIso(p0)),(a.uIso(u1),b.uIso(p1)),(a.vIso(v0),b.vIso(q0)),(a.vIso(v1),b.vIso(q1))): F.append(Part.makeRuledSurface(c.toShape(),d.toShape()))
    sh=Part.makeShell(F); sh.sewShape(); so=Part.makeSolid(sh)
    if so.Volume<0: so.reverse()
    assert so.isValid(),'sheet'; return so
def strip(hw,t0,t1,step=3): i=sorted(set(range(0,len(YY),step))|{len(YY)-1}); g=lambda K:np.array(MJ[K])[i]; return sheet(g('C'),g('N'),g('W'),hw,t0,t1)
def load(n,d='/v6/parts/'): s=Part.Shape(); s.read(S+d+n+'.brep'); return s
def drill(name,s):
    ts=[tool(b) for b in bolts() if name in b['parts']]
    for t in ts: s=s.cut(t)
    print(f'#  {name}: {len(ts)} holes drilled'); return s
def gap(s,path,inside):
    c=.25; sl=[slot(p,q,2*c) for p,q in zip(path,path[1:])]; s=s.cut([slab(-1.5,2.66).common(q) for q in sl]); return s.cut(slab(2.5,2.78).common(inside))
def big(s,n=1): q=sorted(s.Solids,key=lambda a:-a.Volume); lost=sum(a.Volume for a in q[n:]); assert lost<60,f'lost {lost:.0f} mm3'; return q[0] if n==1 else Part.makeCompound(q[:n])
def halves(name,s):
    # several ways to cut; a half counts only if it is valid, in one piece and the two add up to the whole part
    out={}
    for side,y0,g in (('L',-400.04,-1),('R',.04,1)):
        for way in ('common','cut','shifted','mirror'):
            try:
                if way=='mirror':
                    if 'L' not in out or name!='105_head': continue
                    h=out['L'].mirror(V(0,0,0),V(0,1,0))
                elif way=='cut': h=s.cut(Part.makeBox(900,400.04,900,V(-200,-400 if g>0 else -.04,-400)))
                else: d=0 if way=='common' else .03*g; h=s.common(Part.makeBox(900,400,900,V(-200,y0+d,-400)))
                h=big(h)
                if not h.isValid(): f=h.copy(); f.fix(1e-4,1e-4,1e-3); h=f
                r=h.removeSplitter(); h=r if r.isValid() and len(r.Solids)==1 else h
                assert h.isValid() and len(h.Solids)==1 and abs(h.Volume*2/s.Volume-1)<.02, f'{h.Volume*2/s.Volume:.3f} of the part'
                out[side]=h; print(f'#  {name} {side}: cut by "{way}"'); break
            except Exception as e: print(f'#  {name} {side}: "{way}" rejected, {type(e).__name__} {e}')
        assert side in out, name+' '+side+' could not be cut'
    t=sum(h.Volume for h in out.values())/s.Volume; print(f'#  {name}: halves add up to {t*100:.2f} % of the whole'); assert abs(t-1)<.01
    for side,h in out.items():
        b=h.optimalBoundingBox(False); print(f'#{name}_{side}: valid={h.isValid()} vol={h.Volume/1000:.1f} cm3 Y[{b.YMin:.1f},{b.YMax:.1f}]'); h.exportBrep(f'{PD}/{name}_{side}.brep'); MeshPart.meshFromShape(Shape=h,LinearDeflection=.2,AngularDeflection=.3).write(f'{PD}/{name}_{side}.stl')
