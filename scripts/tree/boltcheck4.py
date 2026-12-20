# bolts against the meshes, no CAD kernel: is there material around the hole, do shank, head and nut stay clear
import sys, json, struct, os, numpy as np
S=sys.argv[1]; SZ=sys.argv[2] if len(sys.argv)>2 else ''; DX={'':0,'170':-12.7,'180':12.7,'185':25.4}[SZ]; D=S+'/v6/r6/'; B=json.load(open((f'{S}/v6/b3_s{SZ}/' if SZ else D)+'bolts.json')); SH={'M3':(1.45,1.7,2.75,1.7,3.1,2.4),'M4':(1.95,2.2,3.5,2.1,3.95,3.2),'M5':(2.45,2.7,4.5,2.6,4.5,4.0)}; T={}
for n in ('105_head','107_mid','103_seat','281_inserts','595_cantle_body','596_cantle_cover','594_cantle_sides','401_strip','117_points','402_plates','403_angles','302_spacers_top','303_spacers_bottom','404_backing'):
    if SZ and n not in ('107_mid','103_seat','281_inserts','595_cantle_body','594_cantle_sides','596_cantle_cover'): continue
    b=open((f'{S}/v6/b3_s{SZ}/' if SZ and n[:3] in ('103','281') else D)+n+'.stl','rb').read(); m=struct.unpack('<I',b[80:84])[0]; T[n]=np.frombuffer(b,np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]),m,84)['v'].reshape(-1,3,3).astype(float)+([DX,0,0] if n[:2]=='59' else [0,0,0])
ray=np.array([.3127,.5231,.7929]); ray/=np.linalg.norm(ray)
def inside(t,P):
    e1,e2=t[:,1]-t[:,0],t[:,2]-t[:,0]; h=np.cross(ray,e2); a=(e1*h).sum(1); ok=np.abs(a)>1e-12; t0,e1,e2,h,a=t[ok][:,0],e1[ok],e2[ok],h[ok],a[ok]; c=np.zeros(len(P),int)
    for i in range(0,len(P),48):
        s=P[i:i+48,None]-t0[None]; u=(s*h).sum(2)/a; q=np.cross(s,e1[None]); v=(q@ray)/a; w=(q*e2).sum(2)/a; c[i:i+48]=((u>=0)&(v>=0)&(u+v<=1)&(w>1e-9)).sum(1)
    return c%2==1
bad=0
for b in B:
    p,n=np.array(b['p']),np.array(b['n']); x=np.cross(n,[.3,.9,.1]); x/=np.linalg.norm(x); y=np.cross(n,x); sr,hr,he,hh,nr,nh=SH[b['m']]; A=np.arange(12)*np.pi/6
    R=lambda r,H:np.array([p+n*h+(x*np.cos(a)+y*np.sin(a))*r for h in H for a in A]); Hs=-np.arange(.05,b['nut'],.1); ring=R(hr+.5,Hs); sk=R(sr*.97,-np.arange(.2,b['l'],.5)); hd=np.r_[R(he*.96,(.2,hh)),R(he*.6,(.2,hh))]; nt=np.r_[R(nr*.93,(-b['nut']-.2,-b['nut']-nh)),R(nr*.7,(-b['nut']-.2,-b['nut']-nh))]; msg=[]; thick={}
    box=np.r_[ring,sk,hd,nt]; lo,hi=box.min(0),box.max(0)
    for k,t in T.items():
        tl,th=t.reshape(-1,3).min(0),t.reshape(-1,3).max(0)
        if (tl>hi).any() or (th<lo).any():
            if k in b['parts']: msg.append(k+' not reached')
            continue
        if k in b['parts']:
            f=inside(t,ring).reshape(len(Hs),12).mean(1); thick[k]=round(float(f.sum()*.1),1)
            lim={'A':.9,'B':.9,'D':.9,'I':.7}.get(b['g'],1.2)           # A, B, D heads sit in recesses, the floor there is thin by design
            if thick[k]<(.4 if k[:2]=='30' else lim): msg.append(f'{k}: only {thick[k]} mm of material round the hole')
        for w,Q in (('shank',sk),('head',hd),('nut',nt)):
            c=inside(t,Q).sum()
            if c: msg.append(f'{w} is inside {k} at {c} of {len(Q)} points')
    bad+=bool(msg)
    if msg or b['p'][1]>0: print(f"{b['g']} {b['m']}x{b['l']} ({p[0]:.0f},{p[1]:.0f},{p[2]:.0f}) material mm {thick}",'  <-- '+'; '.join(msg) if msg else 'ok')
print('bolts',len(B),'with problems',bad); sys.exit(1 if bad else 0)
