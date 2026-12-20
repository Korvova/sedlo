import sys, json, struct, numpy as np
S,v=sys.argv[1],int(sys.argv[2]); J=json.load(open(S+'/surface.json')); c=np.array(J['cam'][v]['c']); R0=np.array(J['cam'][v]['R0']); D0=J['D0']
src=open(S+'/scripts/solve.py',encoding='utf-8').read(); exec(src[src.index('def rot('):src.index('def look(')]); out=[]
for k,n in enumerate(['105_head','107_mid','103_seat','592_cantle_body','594_cantle_sides','111_gullet_bar','117_points','115_stirrup_bars','281_inserts','119_fixings']):
    b=open(f'{S}/v6/parts/{n}.stl','rb').read(); m=struct.unpack('<I',b[80:84])[0]; t=np.frombuffer(b,np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]),m,84)['v'].reshape(-1,3).astype(float)
    Q=(t+[0,0,D0]-[200,0,0])@(rot(c[:3])@R0).T; s=np.exp(c[3])/(1+c[6]*1e-3*Q[:,2]); uv=np.c_[s*Q[:,0]+c[4]*100,s*Q[:,1]+c[5]*100].reshape(-1,3,2); d=Q[:,2].reshape(-1,3).mean(1)
    p=t.reshape(-1,3,3); nn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12; sh=np.abs(nn@((rot(c[:3])@R0)[2]))
    out+= [[float(d[i]),k,float(sh[i])]+uv[i].round(1).ravel().tolist() for i in range(len(d))]
out.sort(key=lambda r:-r[0]); json.dump(out,open(f'{S}/v6/proj{v}.json','w')); print('view','6A 1A'.split()[v],len(out),'triangles')
