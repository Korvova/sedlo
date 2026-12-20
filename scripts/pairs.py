import sys, json, numpy as np
S=sys.argv[1]; J=json.load(open(S+'/surface.json')); D0=J['D0']; src=open(S+'/scripts/solve.py',encoding='utf-8').read(); exec(src[src.index('def rot('):src.index('def look(')])
cam=[(np.array(c['c']),np.array(c['R0'])) for c in J['cam']]
def proj(v,P):
    c,R0=cam[v]; Q=(np.atleast_2d(P)+[0,0,D0]-[200,0,0])@(rot(c[:3])@R0).T; s=np.exp(c[3])/(1+c[6]*1e-3*Q[:,2]); return np.c_[s*Q[:,0]+c[4]*100,s*Q[:,1]+c[5]*100][0]
def lsq(f,q):
    q=np.array(q,float)
    for _ in range(60):
        a=f(q); Jc=np.stack([(f(q+d)-a)/.01 for d in np.eye(len(q))*.01],1); q=q-np.linalg.lstsq(Jc,a,rcond=None)[0]
    return q,np.abs(f(q)).max()
pairs=[('6A arm/flank joint',0,(858,877),(312,798),2,97),('1A arm/flank joint',1,(758,856),(437,702),2,97),('6A flank tip front',0,(1072,1221),(110,1090),0,143),('6A flank tip rear',0,(1167,1202),(247,1090),42.7,133),
 ('1A flank tip front',1,(901,1105),(324,838),0,143),('1A flank tip rear',1,(967,1074),(412,828),42.7,133),('6A side slot 1 upper end',0,(915,722),(400,645),45.3,77.6),('6A side slot 7 upper end',0,(944,709),(505,590),71.7,61.7)]
print('near+far pairs. plan (X,|Y|) -> X,|Y|,Z solved from both sides, miss px | X kept at plan: |Y|,Z, miss px')
for n,v,a,b,X,Y in pairs:
    a,b=np.array(a,float),np.array(b,float)
    q,e=lsq(lambda q:np.r_[proj(v,[q[0],-q[1],q[2]])-a,proj(v,[q[0],q[1],q[2]])-b],(X,Y,0)); r,g=lsq(lambda q:np.r_[proj(v,[X,-q[0],q[1]])-a,proj(v,[X,q[0],q[1]])-b],(Y,0))
    print(f'  {n:26s} ({X:5.1f},{Y:5.1f}) -> {q[0]:6.1f} {q[1]:6.1f} {q[2]:6.1f}  {e:5.1f} | {r[0]:6.1f} {r[1]:6.1f}  {g:5.1f}')
print('side slots near side, plan Y: Z (miss px) in 6A and 1A')
def z1(v,X,Y,p): return lsq(lambda q:proj(v,[X,Y,q[0]])-np.array(p,float),(30,))
for n,X,Y,p6,p1 in (('slot1 up',45.3,-77.6,(915,722),(814,713)),('slot1 low',45.3,-86.1,(933,838),(827,789)),('slot7 up',71.7,-61.7,(944,709),(837,697)),('slot7 low',71.7,-78.7,(994,822),(869,776))):
    r=[z1(0,X,Y,p6),z1(1,X,Y,p1)]; print(f'  {n:10s}',' / '.join(f'{q[0]:.1f} ({e:.1f})' for q,e in r))
print('camera check on seat corners, far and near, 1A:',[np.round(proj(1,[389.8,y,54])-np.array(p),1).tolist() for y,p in ((-127,(1589.7,500)),(127,(1196.7,315)))])
