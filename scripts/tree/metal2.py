# shop metal fitted to the model: flat strip 20x4 under the arch, plate 40x2 + angle 50x50x50x2 on each side
import sys, json, numpy as np
S=sys.argv[1]; src=open(S+'/scripts/geod.py',encoding='utf-8').read(); exec(src[src.index('import sys'):src.index("FX=[")])
def N(x,y): q=d(x,y); n=np.array([-q[0],-q[1],1.]); return n/np.linalg.norm(n)
FX=[53.1,51.2,44.2,28.6,12.6,3,0,0]; front=lambda y: float(np.interp(y,[0,15,30,45,60,75,90,400],FX))
def inside(x,y):                                                    # plan area covered by head or mid part
    y=abs(y); return x>front(y) and ((x<=42.3 and y<185) or (42.3<x<=75.5 and y<89.9-(x-42.3)*.33) or (75.5<x<160 and y<79.7-(x-75.5)*.257))
X0=64.5; s=np.array([X0,0.,0.,1/np.sqrt(1+d(X0,0)[1]**2)]); G=[s[:2].copy()]
while s[1]<169: k1=f(s); k2=f(s+.5*k1); k3=f(s+.5*k2); k4=f(s+k3); s=s+(k1+2*k2+2*k3+k4)/6; G.append(s[:2].copy())
G=np.array(G); gx=lambda y: float(np.interp(abs(y),G[:,1],G[:,0])+10*(abs(y)/160)**2)
Y=np.linspace(-167,167,168); C=np.array([[gx(y),y,z(gx(y),y)] for y in Y]); Nn=np.array([N(gx(y),y) for y in Y]); Tt=np.gradient(C,axis=0); Tt/=np.linalg.norm(Tt,axis=1)[:,None]; W=np.cross(Nn,Tt); W/=np.linalg.norm(W,axis=1)[:,None]
need=[]
for c,n,w in zip(C,Nn,W):
    hs=[(z(*(c+w*q)[:2])-(c+w*q)[2])*n[2] for q in np.arange(-10,10.1,2) if inside(*(c+w*q)[:2])]; need.append(2.85-min(hs+[0]))
need=np.array(need); m=np.array([need[max(0,i-6):i+7].max() for i in range(len(need))]); k=np.hanning(13); off=np.convolve(np.pad(m,6,'edge'),k/k.sum(),'valid'); off=np.maximum(off,need)
def sm(A,w=41): k=np.hanning(w); k/=k.sum(); p=w//2; B=np.concatenate([2*A[0]-A[p:0:-1],A,2*A[-1]-A[-2:-p-2:-1]]); return np.stack([np.convolve(B[:,i],k,'valid') for i in range(A.shape[1])],1)
top=sm(C-Nn*off[:,None],21); Nn=sm(Nn,21); Tt=np.gradient(top,axis=0); Tt/=np.linalg.norm(Tt,axis=1)[:,None]; Nn-=(Nn*Tt).sum(1)[:,None]*Tt; Nn/=np.linalg.norm(Nn,axis=1)[:,None]; W=np.cross(Nn,Tt)
low=np.array([min([(2.5-0)+0*q+((z(*(c+w*q)[:2])-(c+w*q)[2])*n[2]-2.5) for q in np.arange(-10,10.1,2) if inside(*(c+w*q)[:2])]+[99])-2.5 for c,n,w in zip(top,Nn,W)]); add=max(0,.3-low.min()); top=top-Nn*add; print(f'  smallest gap to the head underside after smoothing {low.min()+add:.2f} mm (moved down {add:.2f})')
off=np.array([(np.array([x,y,z(x,y)])-np.array([x,y,h_]))@n for (x,y,h_),n in zip(top,Nn)]); M_=top-Nn*2; ds=np.linalg.norm(np.diff(M_,axis=0),axis=1); L=np.r_[0,np.cumsum(ds)]; L-=L[-1]/2; t=np.gradient(M_,axis=0)/np.gradient(L)[:,None]; dt=np.gradient(t,axis=0)/np.gradient(L)[:,None]; fl=(dt*Nn).sum(1); ed=(dt*W).sum(1); dl=np.gradient(L); hf=Y>0
print(f'STRIP 20x4: cut length {L[-1]-L[0]:.0f} mm, gap under the head {off.min()-2.5:.1f}..{off.max()-2.5:.1f} mm; X of centre line at |y| 0/50/100/147/159/167:',[round(gx(y),1) for y in (0,50,100,147,159,167)])
print(f'  per half: flat bending {np.degrees(np.abs(fl*dl)[hf].sum()):.0f} deg, smallest flat radius {1/np.abs(fl[4:-4]).max():.0f} mm; edgewise {np.degrees(np.abs(ed*dl)[hf].sum()):.0f} deg, smallest edgewise radius {1/np.abs(ed[4:-4]).max():.0f} mm (strain {10*np.abs(ed[4:-4]).max()*100:.2f} %)')
hol={y:float(np.interp(y,Y,L)) for y in (20.45,50,108,122,147,159)}; print('  holes from the middle of the strip, mm:',{k:round(v,1) for k,v in hol.items()})
# side plate
P=lambda x,y: np.array([x,y,z(x,y)]); up=[P(87.8,68.5),P(115.1,60.1)]; lo=[P(gx(q),q) for q in (108,122)]; U=np.mean(up,0); D=np.mean(lo,0); nU,nL=N(*U[:2]),N(*D[:2]); proj=lambda v,n:(v-(v@n)*n)/np.linalg.norm(v-(v@n)*n)
aU,aL=proj(D-U,nU),proj(D-U,nL); bx=proj(np.array([1.,0,0]),nU); uy=np.cross(nU,bx); uy*=np.sign(uy[2])
def lift(c,a,b,n,A,B): return max([((z(*(c+a*p+b*q)[:2])-(c+a*p+b*q)[2])*n[2]) for p in A for q in B if inside(*(c+a*p+b*q)[:2])]+[0])+.5
wU,wL=np.cross(nU,aU),np.cross(nL,aL); hU=lift(U,aU,wU,nU,np.arange(-21,37,3),np.arange(-20,21,2)); hL=lift(D,aL,wL,nL,np.arange(-21,22,3),np.arange(-20,21,2)); print(f'PLATE 40x2: hole groups {np.linalg.norm(U-D):.0f} mm apart, stands off {hU:.1f} mm at the top pad, {hL:.1f} mm at the bottom pad')
p0,p1=U+nU*hU,D+nL*hL; best=None; AX=3.; hB=(p0+nU*2)-uy*21+bx*AX
for flat,bulge in [(q,r) for q in range(20,37,2) for r in np.arange(0,14,.5)]:
    a,b=p0+aU*flat,p1-aL*20; l=np.linalg.norm(b-a); q=np.linspace(0,1,25); H=np.outer(2*q**3-3*q**2+1,a)+np.outer(q**3-2*q**2+q,aU*l)+np.outer(-2*q**3+3*q**2,b)+np.outer(q**3-q**2,aL*l); n_=(1-q)[:,None]*nU+q[:,None]*nL; H+=n_*(bulge*16*q**2*(1-q)**2)[:,None]
    c=np.r_[[p0-aU*18+aU*(18+flat)*i/12 for i in range(12)],H,[p1-aL*20+aL*38*i/12 for i in range(1,13)]]; tt=np.gradient(c,axis=0); tt/=np.linalg.norm(tt,axis=1)[:,None]; f2=np.clip((np.arange(len(c))-12)/24,0,1)[:,None]; nn=(1-f2)*nU+f2*nL; nn-=(nn*tt).sum(1)[:,None]*tt; nn/=np.linalg.norm(nn,axis=1)[:,None]; ww=np.cross(nn,tt)
    cl=min([((r+w*q)[2]-z(*(r+w*q)[:2]))*n[2] for r,w,n in zip(c,ww,nn) for q in np.arange(-20,21,4) if inside(*(r+w*q)[:2])])
    Q=np.array([r+n*2+w*q for r,w,n in zip(c,ww,nn) for q in np.arange(-20,21,2)])-hB; fp=(np.abs(Q@bx)<=25.5)&(Q@uy>=-.5)&(Q@uy<=50.5); up_=float((Q@nU)[fp].max())
    if cl>.25 and up_<.05: best=(bulge,cl,flat,up_); break
assert best,'plate touches the part'; lc=np.linalg.norm(np.diff(c,axis=0),axis=1).sum(); bend=np.degrees(np.abs(np.gradient(np.unwrap(np.arctan2((tt*nU).sum(1),(tt*aU).sum(1))))).sum()); print(f'  cut length {lc:.0f} mm, clearance {best[1]:.2f} mm (bulge {best[0]}, flat top pad {best[2]} mm, highest point under the angle {best[3]:.2f} mm), total bending {bend:.0f} deg')
pl=lambda q,c0,n: q+n*((c0-q)@n/(n@n)); E=[(pl(q,p0+nU*4.15,nU)).tolist() for q in up]; F=[(pl(q,p1+nL*2,nL)).tolist() for q in lo]
print(f'ANGLE 50x50x50x2: fold line runs along the horse {21} mm below the bolts, shelf points outwards {np.degrees(np.arcsin(nU[2])):.0f} deg above the horizon; bolts {np.linalg.norm(up[0]-up[1]):.1f} mm apart')
ofs=lambda y: float(np.interp(y,Y,off)); json.dump(dict(Y=Y.tolist(),C=top.tolist(),N=Nn.tolist(),W=W.tolist(),off=off.tolist(),L=L.tolist(),holes=hol,gx={str(y):gx(y) for y in (20.45,50,108,122,140,147,159)},offy={str(y):ofs(y) for y in (20.45,50,108,122,147,159)},plate=dict(c=c.tolist(),n=nn.tolist(),w=ww.tolist(),len=float(lc)),E=E,nU=nU.tolist(),F=F,nL=nL.tolist(),backE=float(hU+4+.15+5.9),stackE=float(hU+4+.15+5.9+2.05),stackF=float(hL+2+ofs(115)+4.2),pads=[dict(o=p0.tolist(),a=aU.tolist(),n=nU.tolist()),dict(o=p1.tolist(),a=aL.tolist(),n=nL.tolist())],bx=bx.tolist(),uy=uy.tolist(),hB=hB.tolist()),open(S+'/metal.json','w'))
