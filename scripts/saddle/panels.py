# flat TPU panels of the saddle: lap seams with a step, stitch grooves, match notches; the front swelling is printed in one piece with the skirt
import sys, json, numpy as np
S=sys.argv[sys.argv.index('--')+1]; src=open(S+'/scripts/flat1.py',encoding='utf-8').read(); exec(src[src.index("src=open("):src.index("print('#seat length")])
sf=open(S+'/scripts/soft4.py',encoding='utf-8').read(); exec(sf[sf.index("def cylinder("):sf.index("MP=mat(")]); exec(sf[sf.index("def flat2d("):sf.index("JK=A0")])
O=OUT+'/'; STAT={}; BAD=[]; LEN={}; TT,HALF,LAP=2.4,1.2,5.; MT=mat('TPU панель',(.05,.055,.062),.55); PL={}
res=lambda E,h=2.:(lambda d:np.stack([np.interp(np.linspace(0,d[-1],max(3,int(d[-1]/h)+1)),d,E[:,i]) for i in (0,1)],1))(np.r_[0,np.cumsum(np.linalg.norm(np.diff(E,axis=0),axis=1))])
length=lambda E:float(np.linalg.norm(np.diff(E,axis=0),axis=1).sum())
def nrm(E): t=np.gradient(E,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-12; return np.c_[t[:,1],-t[:,0]]
def prism(nm,pts,z0,z1): return flat2d(nm,[tuple(p) for p in pts],[],z0,z1,'tmp',MT)
def strip(E,out,d0,d1,z0,z1,ext=0.):                          # band along an edge, d counted outwards
    E=res(E); N=nrm(E)*out
    if ext: t0=(E[0]-E[1])/np.linalg.norm(E[0]-E[1]); t1=(E[-1]-E[-2])/np.linalg.norm(E[-1]-E[-2]); E=np.r_[[E[0]+t0*ext],E,[E[-1]+t1*ext]]; N=np.r_[N[:1],N,N[-1:]]
    return prism('s',np.r_[E+N*d0,(E+N*d1)[::-1]],z0,z1)
def tidy(o):                                                  # drop crumbs left by the cuts, close pinholes; says what it did
    b=bmesh.new(); b.from_mesh(o.data); left=set(b.verts); G=[]
    while left:
        st=[left.pop()]; g=set(st)
        while st:
            for e in st.pop().link_edges:
                for w in e.verts:
                    if w in left: left.remove(w); g.add(w); st.append(w)
        G.append(g)
    G.sort(key=len,reverse=True); sz=lambda g:np.ptp(np.array([v.co for v in g]),axis=0).max()*1000; small=[g for g in G[1:] if sz(g)<14]; note=f'{len(small)} crumbs up to {max(map(sz,small)):.1f} mm removed' if small else ''
    for g in small: bmesh.ops.delete(b,geom=list(g),context='VERTS')
    b.to_mesh(o.data); b.free(); print('#     '+note) if note else None
def panel(name,P,laps,marks=(),swell=None,mirror=False,title='',holes=()):
    """P: 3D grid; laps: list of (which edge, i0, i1, kind) with kind under / over / ring; marks: 2D index lines for grooves"""
    Q,r,w=unfold(P); di,dj=np.gradient(P,axis=0),np.gradient(P,axis=1); so=np.sign((np.cross(di,dj)*np.stack([0*P[...,0],P[...,1],np.full(P.shape[:2],60.)],-1)).sum(2).mean()); a,b=np.gradient(Q,axis=0),np.gradient(Q,axis=1); sq=np.sign((a[...,0]*b[...,1]-a[...,1]*b[...,0]).mean())
    if so!=sq: Q=Q*np.array([-1,1])
    n,m=Q.shape[:2]; edges=dict(top=Q[:,0],rear=Q[-1,:],low=Q[::-1,-1],front=Q[::-1,:][::1][-1][::-1]); edges['front']=Q[0,::-1]; loop=np.r_[Q[:,0],Q[-1,1:],Q[-2::-1,-1],Q[0,-2:0:-1]]; ar=np.sum(loop[:,0]*np.roll(loop[:,1],-1)-np.roll(loop[:,0],-1)*loop[:,1]); out=1. if ar>0 else -1.
    keep=[loop[0]]
    for p in loop[1:]:
        if np.linalg.norm(p-keep[-1])>.4: keep.append(p)
    global LAP
    for eps in (0.,.013,-.017,.029,-.031,.047):
        LAP=5.+eps
        o=prism(name,keep,0.,TT); add=[]; cut=[]
        for e,i0,i1,kind,key in laps:
            E=edges[e][i0:i1]; LEN.setdefault(key,[]).append((name,length(E))) if eps==0 else None; Z=(0.,HALF) if kind=='under' else (HALF,TT); Y=(HALF,TT+12) if kind=='under' else (-1.,HALF)
            if kind=='ring': cut.append(strip(E,out,-10.,8.,-1.,HALF,ext=4.)); cut.append(strip(E,out,-5.5,-4.5,TT-.4,TT+9)); continue
            add.append(strip(E,out,-LAP-1,LAP,*Z)); cut.append(strip(E,out,-LAP,LAP+6,*Y,ext=9.))
            if kind=='over': cut.append(strip(E,out,-.5,.5,TT-.4,TT+9))
            R=res(E); N=nrm(R)*out; T_=np.gradient(R,axis=0); T_/=np.linalg.norm(T_,axis=1)[:,None]
            for q in ((.25,.5,.75) if length(E)>70 else (.5,)): k=int(q*(len(R)-1)); c=R[k]+N[k]*(LAP+.6); cut.append(prism('n',[c-T_[k]*2.4,c+T_[k]*2.4,R[k]+N[k]*(LAP-2.8)],-1.,TT+2))
        if swell is not None:                                     # the thickened front edge with the slanted face for the white fabric
            E=Q[0,:]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(E,axis=0),axis=1))]; L=d[-1]; q=np.linspace(.12,.985,150); C=np.stack([np.interp(q*L,d,E[:,i]) for i in (0,1)],1); g=np.gradient(C,axis=0); g/=np.linalg.norm(g,axis=1)[:,None]; nn=np.c_[g[:,1],-g[:,0]]; nn*=np.sign((nn*(Q[0,m//2]-Q[min(6,n-1),m//2])).sum(1).mean()); k=np.clip(np.minimum((q-.12)/.27,(1.-q)/.18),0,1); k=k*k*(3-2*k); x=np.linspace(0,1,14); H=9.5
            sec=[(-40+38*t,lambda k,t=t:TT-.25+(H*t*t*(3-2*t)+.25)*k) for t in x]; R=[C+nn*f+0 for f,_ in sec]; Zs=[h(k) for _,h in sec]; fe=-1+8*k; R+=[C+nn*fe[:,None]]*2; Zs+=[1.2+.2*k,0*k]; R+=[C-nn*40]; Zs+=[0*k]; V=np.stack([np.c_[r_,z_] for r_,z_ in zip(R,Zs)],1); a_,b_=V.shape[:2]; idx=np.arange(a_*b_).reshape(a_,b_); F=[[idx[i,j],idx[i,(j+1)%b_],idx[i+1,(j+1)%b_],idx[i+1,j]] for i in range(a_-1) for j in range(b_)]+[list(idx[0,::-1]),list(idx[-1])]
            me=bpy.data.meshes.new('sw'); me.from_pydata((V.reshape(-1,3)/1000).tolist(),[],[[int(y) for y in f] for f in F]); bb=bmesh.new(); bb.from_mesh(me); bmesh.ops.recalc_face_normals(bb,faces=bb.faces); bmesh.ops.triangulate(bb,faces=bb.faces); bb.to_mesh(me); bb.free(); add.append(link(bpy.data.objects.new('sw',me),'tmp'))
            fold=min(((R[j+1]-R[j])*nn).sum(1).min() for j in range(12)); print(f'#   swelling: {L:.0f} mm edge, inner side folds: {"no" if fold>0 else "YES"}')
        for nm_,I in marks: cut.append(strip(np.array([gridpt(Q,i,j) for i,j in I]),1.,-.5,.5,TT-.4,TT+14))
        for i,j in holes: c=gridpt(Q,i,j); cut.append(cylinder((c[0],c[1],0),(0,0,1),2.25,-2,8))
        o=boo(boo(o,add,'UNION'),cut,'DIFFERENCE'); tidy(o); b_=bmesh.new(); b_.from_mesh(o.data); bmesh.ops.remove_doubles(b_,verts=b_.verts,dist=1e-7); op_=sum(not e.is_manifold for e in b_.edges); b_.free()
        if op_==0: break
        print(f'#     {op_} open edges at shift {eps}, again'); bpy.data.objects.remove(o) if eps!=.047 else None
    mv=np.array([v.co for v in o.data.vertices])*1000
    flat0=mv.copy()
    if mirror: mv[:,0]*=-1; o.data.flip_normals()
    t=np.radians(box(mv[:,:2])[2]); c,s_=np.cos(t),np.sin(t); mv[:,:2]=mv[:,:2]@np.array([[c,-s_],[s_,c]]); np.savez(O+name+'.npz',P=P,Q=Q,flat=flat0,faces=np.array([list(f.vertices)+[-1]*(0) for f in o.data.polygons],dtype=object),mirror=mirror,title=title,out=so); mv[:,:2]-=(mv[:,:2].min(0)+mv[:,:2].max(0))/2
    for v,p in zip(o.data.vertices,mv): v.co=p/1000
    [k.objects.unlink(o) for k in list(o.users_collection)]; link(o,'S Панели TPU'); o.name=name+' '+title; pc=np.percentile(r,[2,98]); print(f'#   {name}: stretch {100*(pc[0]-1):+.1f}..{100*(pc[1]-1):+.1f} %'); save(o,name); PL[name]=title; return Q
def gridpt(Q,i,j): i=min(max(i,0),Q.shape[0]-1.001); j=min(max(j,0),Q.shape[1]-1.001); a,b=int(i),int(j); f,g=i-a,j-b; return (Q[a,b]*(1-f)+Q[a+1,b]*f)*(1-g)+(Q[a,b+1]*(1-f)+Q[a+1,b+1]*f)*g
# ------------------------------------------------ skirts, three panels a side
CUTS=(0.,.295,.62,1.); NB=44
for k,(x,y) in enumerate(zip(CUTS,CUTS[1:])):
    av=np.unique(np.r_[np.linspace(x*LA+.01,y*LA-.01,int((y-x)*LA/4)+1),[A0+1.,A0+2.,A0+4.,A0+7.] if k==0 else [],[A1-1.,A1-2.,A1-4.,A1-7.] if k==2 else []]); G=[]; v9=[]
    for a in av: u=float(np.interp(a,ca,np.linspace(0,1,NU))); w0=float(wid(a)[0]) if A0<a<A1 else 0.; v0=float(ab(np.array([a]),np.array([w0+1e-6]))[1][0]); G.append(on_seat(np.full(NB,u),np.linspace(v0,1,NB),0.)); v9.append((.962-v0)/(1-v0)*(NB-1))
    P=np.array(G); n=len(av); ic=int((av<=A0).sum()) if k==0 else 0; ie=int((av<A1).sum()) if k==2 else n
    for g,s in ((1,'R'),(-1,'L')):
        laps=[('top',ic,ie,'ring','ring'+str(k)+s)]
        if k==0: laps+=[('top',0,ic+1,'over' if g>0 else 'under','centre front')]
        if k==2 and n-ie>2: laps+=[('top',ie-1,n,'over' if g>0 else 'under','centre rear')]
        if k<2: laps.append(('rear',0,NB,'over','skirt seam %d'%k+s))
        if k>0: laps.append(('front',0,NB,'under','skirt seam %d'%(k-1)+s))
        marks=[('flap',[(i,v9[i]) for i in range(5 if k==0 else 0,n if k<2 else int(n*.35),2)])]
        panel(f'51{k+1}_yubka_{s}',P,laps,marks,swell=1 if k==0 else None,mirror=g<0,title=('Юбка передняя','Юбка средняя','Юбка задняя')[k]+(' правая' if g>0 else ' левая'))
# ------------------------------------------------ flaps, four panels a side
LF,SS=430.,240.; ex=lambda fr,s: spl(*zip(*fr),np.clip(s,0,430))[:,0]
def ends(s): a,b=ex(FR,s),ex(RE,s); k=np.sqrt(np.clip((LF-s)/60,0,1)*(2-np.clip((LF-s)/60,0,1))); m=(a+b)/2; return m+(a-m)*k,m+(b-m)*k
WV=.60; MM=40
kb=[]                                                         # outline of the knee block on the flap, (x,s)
for t in np.linspace(0,2*np.pi,90): a=50*np.cos(t)*(1+.10*np.sin(t)); b=112*np.sin(t); kb.append((34+a*math.cos(.30)+b*math.sin(.30)*.35,212+b))
def flapline(): 
    R=[]
    for u in np.linspace(.03,.66,60): p=on_seat(np.array([u]),np.array([.962]),-1.)[0]; s=np.linspace(0,160,161); q=side(np.full(161,p[0]),s,10.); R.append((p[0],s[np.linalg.norm(q-p,axis=1).argmin()]))
    return R
FLN=flapline(); fx,fs=np.array(sorted(FLN)).T; top_s=lambda x:(lambda k,t:10.*(1-k)+t*k)(np.clip((x-58)/55,0,1),np.clip(np.interp(x,fx,fs)-18,10,95)); print('#stitching line s at x 20/60/120/200/250:',np.interp([20,60,120,200,250],fx,fs).round().tolist(),'flap top there',top_s(np.array([20.,60,120,200,250])).round().tolist()); MJ=json.load(open(S+'/metal.json')); FH=[]
for p in MJ['F']:
    p=np.array(p); d=np.array(MJ['nL']); gx,gs=np.meshgrid(np.linspace(0,70,71),np.linspace(5,80,151),indexing='ij'); q=side(gx,gs,9.*np.ones_like(gx)); w=q-p; e=np.linalg.norm(w-(w@d)[...,None]*d,axis=-1); i=np.unravel_index(e.argmin(),e.shape); FH.append((gx[i],gs[i],float(w[i]@d))); print('#flap screw at x,s',gx[i].round(1),gs[i].round(1),'flap middle',round(FH[-1][2],1),'mm above the plate')
for r_,(s0,s1) in enumerate(((10.,SS),(SS,LF-.6))):
    sv=s0+(s1-s0)*(np.linspace(0,1,50) if r_==0 else 1-(1-np.linspace(0,1,60))**1.7); a,b=ends(sv); v=a+WV*(b-a)
    for c_,(xa,xb) in enumerate(((a,v),(v,b))):
        w=np.linspace(0,1,MM)[None]; X=xa[:,None]*(1-w)+xb[:,None]*w; SG=np.repeat(sv[:,None],MM,1)
        if r_==0:
            tp=top_s(X[0]); SG=tp[None]+(SS-tp[None])*((sv-s0)/(SS-s0))[:,None]
            for q in range(MM): e0,e1=ends(SG[:,q]); m_=e0+WV*(e1-e0); l_,h_=(e0,m_) if c_==0 else (m_,e1); X[:,q]=l_*(1-w[0,q])+h_*w[0,q]
        P=side(X,SG,10.+0*SG)
        def idx(x,s,X=X,SG=SG):
            i,j=np.unravel_index(((X-x)**2+(SG-s)**2).argmin(),X.shape); a,b=min(max(i,1),X.shape[0]-2),min(max(j,1),X.shape[1]-2); J=np.array([[(X[a+1,b]-X[a-1,b])/2,(X[a,b+1]-X[a,b-1])/2],[(SG[a+1,b]-SG[a-1,b])/2,(SG[a,b+1]-SG[a,b-1])/2]]); d=np.linalg.solve(J,np.array([x-X[i,j],s-SG[i,j]])); return float(i+d[0]),float(j+d[1])
        nm=f'52{1+r_+2*c_}_krylo'
        def seg(L): 
            R=[];B=[]
            for x,s in L:
                i,j=idx(x,s)
                if .4<i<len(sv)-1.4 and .6<j<MM-1.6: B.append((i,j))
                elif B: R.append(B); B=[]
            return [z for z in R+[B] if len(z)>3]
        marks=[('skirt',z) for z in seg(FLN)]+[('knee',z) for z in seg(kb)]
        for g,s in ((1,'R'),(-1,'L')):
            laps=[('rear' if r_==0 else 'front',0,MM,'over' if r_==0 else 'under','flap level '+('front ' if c_==0 else 'rear ')+s),('low' if c_==0 else 'top',0,len(sv),'over' if c_==0 else 'under',f'flap upright {"top" if r_==0 else "bottom"} '+s)]
            panel(f'{nm}_{s}',P,laps,marks,mirror=g<0,holes=[idx(x,q) for x,q,_ in FH] if nm[:3]=='521' else (),title=f'Крыло {"переднее" if c_==0 else "заднее"} {"верх" if r_==0 else "низ"} '+('правое' if g>0 else 'левое'))
print('#seams, both sides in mm:'); 
for k_,v_ in LEN.items(): print('#  ',k_,[round(x,1) for _,x in v_])
print('#stitching line on the flap runs at s',round(min(s for _,s in FLN)),'..',round(max(s for _,s in FLN)),'x',round(min(x for x,_ in FLN)),'..',round(max(x for x,_ in FLN))); print('#problems',BAD); json.dump(dict(stat=STAT,title=PL,len=LEN),open(O+'sew.json','w'),ensure_ascii=False,indent=1)
bpy.ops.wm.save_as_mainfile(filepath=O+'sew.blend')
