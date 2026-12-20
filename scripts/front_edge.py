import sys, json, numpy as np
S=sys.argv[1]; src=open(S+'/scripts/pairs.py',encoding='utf-8').read(); exec(src[:src.index('pairs=[')])
s2=open(S+'/scripts/solve.py',encoding='utf-8').read(); a=s2.index('dots=['); exec(s2[a:s2.index('for i,((x,y),p)')])
far={0:[(612,543),(490,618),(400,655),(365,700),(335,770),(314,800)],1:[(622,552),(520,598),(466,624),(457,665),(440,700)]}
def pd(p,L):
    L=np.array(L,float); a,b=L[:-1],L[1:]; t=np.clip(((p-a)*(b-a)).sum(1)/((b-a)**2).sum(1),0,1); q=a+(b-a)*t[:,None]; d=p-q; i=np.linalg.norm(d,axis=1).argmin(); n=(b-a)[i]; n=np.array([-n[1],n[0]])/np.linalg.norm(n); return float(d[i]@n),float(np.linalg.norm(d[i]))
print('dot: plan X |Y| | miss of mirrored dot from the far arm line, px (6A,1A) | freed X |Y| Z | near miss 6A,1A | far miss 6A,1A'); out=[]
for j,(x,y) in enumerate(dots):
    n6=np.array(dA[j],float); n1=np.array(dB[j],float) if 5<=j<=13 else None
    def F(q,w=.35):
        r=[proj(0,[q[0],-q[1],q[2]])-n6]; 
        if n1 is not None: r.append(proj(1,[q[0],-q[1],q[2]])-n1)
        if j>=4: r.append([w*pd(proj(v,[q[0],q[1],q[2]]),far[v])[0] for v in (0,1)])
        r.append([(q[0]-x)*.6,(q[1]-y)*.6]); return np.concatenate([np.ravel(t) for t in r])
    z0,_=lsq(lambda q:np.r_[proj(0,[x,-y,q[0]])-n6]+0 if n1 is None else np.r_[proj(0,[x,-y,q[0]])-n6,proj(1,[x,-y,q[0]])-n1],(70,))
    m0=[pd(proj(v,[x,y,z0[0]]),far[v])[0] for v in (0,1)]; q,_=lsq(F,(x,y,z0[0]))
    ne=[np.linalg.norm(proj(0,[q[0],-q[1],q[2]])-n6),np.linalg.norm(proj(1,[q[0],-q[1],q[2]])-n1) if n1 is not None else np.nan]; fa=[pd(proj(v,[q[0],q[1],q[2]]),far[v])[0] for v in (0,1)]
    out.append(q.tolist()); print(f'{j+1:2d}: {x:5.1f} {y:5.1f} | {m0[0]:6.1f} {m0[1]:6.1f} | {q[0]:5.1f} {q[1]:6.1f} {q[2]:6.1f} | {ne[0]:4.1f} {ne[1]:4.1f} | {fa[0]:5.1f} {fa[1]:5.1f}')
json.dump(out,open(S+'/front_edge.json','w'))
