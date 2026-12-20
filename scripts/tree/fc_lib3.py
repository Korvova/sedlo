import os, sys, json, math, numpy as np, FreeCAD as A, Part, MeshPart
V=A.Vector; S=os.environ['SDIR']; J=json.load(open(S+'/'+os.environ.get('SURF','surface2.json'))); xs,ys,zz,nf=J['xs'],J['ys'],J['z'],J['nf']; T,M=155.8,75.5
PD=os.environ.get('PDIR',S+'/v6/parts')
k=lambda v:(lambda x:v)
def table(X,Y): return lambda x: float(np.interp(x,X,Y))
def ztop(x,y):
    i=min(max(int((x-xs[0])//6),0),len(xs)-2); j=min(max(int((y-ys[0])//6),0),len(ys)-2); a=(x-xs[i])/6; b=(y-ys[j])/6
    return (1-a)*(1-b)*zz[i][j]+a*(1-b)*zz[i+1][j]+(1-a)*b*zz[i][j+1]+a*b*zz[i+1][j+1]
def surf(t):
    s=Part.BSplineSurface(); s.interpolate([[V(x,y,zz[i][j]-t(x)*nf[i][j]) for j,y in enumerate(ys)] for i,x in enumerate(xs)]); return s
_c={}
def slab(t0,t1):
    f=lambda t: k(t) if not callable(t) else t
    key=(t0,t1) if not callable(t0) and not callable(t1) else None
    if key in _c and key: return _c[key]
    a,b=surf(f(t0)),surf(f(t1)); u0,u1,v0,v1=a.bounds(); p0,p1,q0,q1=b.bounds(); F=[a.toShape(),b.toShape()]
    for c,d in ((a.uIso(u0),b.uIso(p0)),(a.uIso(u1),b.uIso(p1)),(a.vIso(v0),b.vIso(q0)),(a.vIso(v1),b.vIso(q1))): F.append(Part.makeRuledSurface(c.toShape(),d.toShape()))
    sh=Part.makeShell(F); sh.sewShape(); so=Part.makeSolid(sh)
    if so.Volume<0: so.reverse()
    assert so.isValid(); 
    if key: _c[key]=so
    return so
def up(face): f=face.copy(); f.translate(V(0,0,-260)); return f.extrude(V(0,0,520))
def prism(e): w=Part.Wire(Part.__sortEdges__(e)); assert w.isClosed(),'open outline'; f=Part.Face(w); assert f.isValid(); return up(f)
def lines(p): return [Part.makeLine(V(a[0],a[1],0),V(b[0],b[1],0)) for a,b in zip(p,p[1:])]
def poly(p): return prism(lines(list(p)+[p[0]]))
def spl(p): c=Part.BSplineCurve(); c.interpolate([V(q[0],q[1],0) for q in p]); return c.toShape()
mir=lambda p:[(x,-y) for x,y in p]
def slot(p,q,w):
    a,b=V(*p,0),V(*q,0); d=(b-a); d.normalize(); n=V(-d.y,d.x,0)*(w/2); e=d*(w/2)
    return prism([Part.makeLine(a+n,b+n),Part.Arc(b+n,b+e,b-n).toShape(),Part.makeLine(b-n,a-n),Part.Arc(a-n,a-e,a+n).toShape()])
def band(p,w):
    p=np.array(p,float); d=np.gradient(p,axis=0); n=np.c_[-d[:,1],d[:,0]]/np.linalg.norm(d,axis=1)[:,None]*w/2; a,b=p+n,p-n
    return prism([spl(a),spl(b)]+lines([a[0],b[0]])+lines([a[-1],b[-1]])) if len(p)>2 else prism(lines([a[0],a[1],b[1],b[0],a[0]]))
def hole(x,y,r): return Part.makeCylinder(r,520,V(x,y,-260))
def both(p): return p+mir(p)
def text(s,x,y,h):
    o=[]; cur=0
    for ch in Part.makeWireString(s,'C:/Windows/Fonts/arial.ttf',h,0):
        if ch: o.append(Part.makeFace(ch,'Part::FaceMakerBullseye'))
    c=Part.makeCompound(o); b=c.BoundBox; c.translate(V(-(b.XMin+b.XMax)/2,-(b.YMin+b.YMax)/2,0)); c.rotate(V(0,0,0),V(0,0,1),90); c.translate(V(x,y,0)); return [up(f) for f in c.Faces]
def on(t0,t1,ps): return slab(t0,t1).common(Part.makeCompound(ps))
def cubic(X,Y):
    X=np.array(X,float); Y=np.array(Y,float); n=len(X); h=np.diff(X); Am=np.eye(n); r=np.zeros(n)
    for i in range(1,n-1): Am[i,i-1:i+2]=h[i-1],2*(h[i-1]+h[i]),h[i]; r[i]=6*((Y[i+1]-Y[i])/h[i]-(Y[i]-Y[i-1])/h[i-1])
    m=np.linalg.solve(Am,r)
    def f(x):
        i=int(np.clip(np.searchsorted(X,x)-1,0,n-2)); a=X[i+1]-x; b=x-X[i]; H=h[i]; return float((m[i]*a**3+m[i+1]*b**3)/(6*H)+(Y[i]/H-m[i]*H/6)*a+(Y[i+1]/H-m[i+1]*H/6)*b)
    return f
R=T+235.1
PRONG=[(155.2,49.4),(201.2,43.1),(205,39.7),(205,33.4),(155.2,29.3)]
FR=cubic([0,15,30,45,60,75,90,104],[53.1,51.2,44.2,28.6,12.6,3,0,0]); front=lambda y: FR(min(abs(y),90.)) if abs(y)<90 else 0.
HW=[(T,62.7),(R-218,65.4),(R-200,70.2),(R-182,77.3),(R-164,86.9),(R-146,98.8),(R-128,112),(R-110,124.8),(R-92,134.9),(R-74,140.2),(R-56,141.5),(R-38,140.2),(R-20,135.4),(R,126.2)]
hw0=cubic(*zip(*HW)); R0=R; DS=float(os.environ.get('DSEAT','0')); SIZE=os.environ.get('SIZE','17.5')
def mp(x): s=min(max((x-T-92)/100,0),1); return x+DS*s*s*(3-2*s)
R=mp(R); HW=[(mp(x),h) for x,h in HW]; ty=lambda x,y: hw(T+x+DS)-(hw0(T+x)-y)
hw=cubic(*zip(*HW)); ins=lambda x,w: hw(x)-w*math.sqrt(1+((hw(x+.5)-hw(x-.5)))**2)
SK=table([mp(q) for q in (0,75,110,156,180,210,245,290,318,337,359,373,392)],[5,5,5,5.5,5.5,5.5,6,6.5,7.5,9.5,15,20,24])
def seat_prism():
    s=[(x,hw(x)) for x in np.linspace(T,R,22)]; i=[(T,62.7),(T,57),(T+5.7,53.3),(T+44.5,47),(T+50.2,39.6),(T+50.2,-39.6),(T+44.5,-47),(T+5.7,-53.3),(T,-57),(T,-62.7)]
    return prism([spl(s),spl(mir(s)),Part.makeLine(V(R,hw(R),0),V(R,-hw(R),0))]+lines(i))
def mid_prism():
    o=[(M+x,y) for x,y in ((66.9,0),(66.9,29),(61.6,35.2),(6.2,48.9),(0,57.7),(0,79.7),(70.4,61.6),(82.3,60.7),(82.3,56.3),(168.2,56.3),(168.2,0))]; return prism(lines(o)+lines(mir(o)))
def done(name,res,solids=1):
    m_=res.removeSplitter() if solids==1 else res                # merging faces is cosmetic: keep it only if the part stays sound
    if solids==1 and not (m_.isValid() and len(m_.Solids)==len(res.Solids)): print(f'#  {name}: faces left unmerged, merging spoils the part')
    else: res=m_
    b=res.optimalBoundingBox(False)
    print(f'#{name}: valid={res.isValid()} solids={len(res.Solids)} faces={len(res.Faces)} vol={res.Volume/1000:.1f} cm3 X[{b.XMin:.1f},{b.XMax:.1f}] Y[{b.YMin:.1f},{b.YMax:.1f}] Z[{b.ZMin:.1f},{b.ZMax:.1f}]')
    assert res.isValid() and len(res.Solids)==solids and res.Volume>0, name+' failed its check'
    res.exportBrep(f'{PD}/{name}.brep'); MeshPart.meshFromShape(Shape=res,LinearDeflection=.2,AngularDeflection=.3).write(f'{PD}/{name}.stl')
def chk(label,q):
    ok=q.isValid(); print(f'#  after {label}: valid={ok} solids={len(q.Solids)} vol={q.Volume/1000:.2f}',flush=True)
    if ok: return q
    f=q.copy(); f.fix(1e-4,1e-4,1e-3); good=f.isValid() and len(f.Solids)==len(q.Solids) and abs(f.Volume-q.Volume)<1e-3*abs(q.Volume); print(f'#  repair after {label}: {"ok" if good else "did not help"}',flush=True); assert good,'geometry broke at: '+label
    return f
def run(fn):
    import traceback; code=1
    try: fn(); code=0; print('#OK')
    except Exception: traceback.print_exc()
    sys.stdout.flush(); sys.stderr.flush(); os._exit(code)
