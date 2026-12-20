import os,sys; sys.path.insert(0,os.environ['SDIR']+'/scripts')
from fc_bolts5 import *
def main():
    B=bolts(); q=[]; meta=[]; N=sorted({n for b in B for n in b['parts']}|{'281_inserts'}); Z={n:load(n,'/v6/r7/') for n in N}; bad=0
    for i,b in enumerate(B):
        s,nut=model(b); q+=[s,nut]; hit=[]; sh=Part.makeCylinder(SH[b['m']][1]+1.2,b['nut'],b['p'],b['n']*-1)
        for n,z in Z.items():
            if not z.BoundBox.intersect(s.fuse(nut).BoundBox): v,w=0,0
            else: v=s.common(z).Volume+nut.common(z).Volume; w=sh.common(z).Volume
            if v>1.5: hit.append(f'{n} {v:.1f} mm3')
        left=b['l']-b['nut']-SH[b['m']][5]
        if left<-1.0: hit.append(f'too short by {-left:.1f} mm')
        bad+=bool(hit); p=b['p']; meta.append(dict(g=b['g'],m=b['m'],l=b['l'],p=list(p),n=list(b['n']),nut=b['nut'],parts=b['parts']))
        if hit or i%3==0: print(f"#  {b['g']} {b['m']}x{b['l']} at ({p.x:.0f},{p.y:.0f},{p.z:.0f}) stack {b['nut']:.1f} mm, thread past nut {left:.1f} mm:",'; '.join(hit) or 'clear')
    print(f'#{len(B)} bolts checked, {bad} with problems'); json.dump(meta,open(S+'/v6/r7/bolts_fc.json','w')); done('119_fixings',Part.makeCompound(q),2*len(B)); assert bad==0,'bolts do not fit'
run(main)
