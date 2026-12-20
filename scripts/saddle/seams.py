# stitching lines of the assembled cover in saddle space
import sys, json, numpy as np
S=sys.argv[sys.argv.index('--')+1]; src=open(S+'/scripts/flat1.py',encoding='utf-8').read(); exec(src[src.index("src=open("):src.index("def unfold(P)")])
L={}; n=70; CUTS=(0.,.295,.62,1.); ex=lambda fr,s: spl(*zip(*fr),np.clip(s,0,430))[:,0]
def ends(s): a,b=ex(FR,s),ex(RE,s); k=np.sqrt(np.clip((430-s)/60,0,1)*(2-np.clip((430-s)/60,0,1))); m=(a+b)/2; return m+(a-m)*k,m+(b-m)*k
def seat(a,v,off=1.): return on_seat(np.interp(a,ca,np.linspace(0,1,NU)),v,off)
for g,s in ((1,'R'),(-1,'L')):
    for k in (1,2): a=CUTS[k]*LA; v0=float(ab(np.array([a]),np.array([float(wid(a)[0])]))[1][0]); L[f'skirt{k}{s}']=seat(np.full(n,a),g*np.linspace(v0,1,n))
    a=np.linspace(A0+1,A1-1,n*2); v=np.array([float(ab(np.array([x]),np.array([float(wid(x)[0])]))[1][0]) for x in a]); L['ring'+s]=seat(a,g*v,2.); u=np.linspace(.03,.64,n); L['hem'+s]=on_seat(u,np.full(n,g*.962),1.)
    e=np.linspace(0,1,n); a_,b_=ends(np.full(n,240.)); P=side(a_+(b_-a_)*e,np.full(n,240.),11.); q=np.linspace(95,425,n); a_,b_=ends(q); Q=side(a_+.6*(b_-a_),q,11.); m=np.array([1,g,1]); L['level'+s]=P*m; L['upright'+s]=Q*m
json.dump({k:np.round(v,2).tolist() for k,v in L.items()},open(S+'/film/seams.json','w')); print('#seams',{k:round(float(np.linalg.norm(np.diff(v,axis=0),axis=1).sum())) for k,v in L.items()})
