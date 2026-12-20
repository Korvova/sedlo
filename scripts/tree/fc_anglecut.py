# the free leg of both brackets is sawn down to 12 mm, the bolted leg stays as bought
import os,sys; sys.path.insert(0,os.environ['SDIR']+'/scripts')
from fc_bolts4 import *
def main():
    a=load('403_angles','/v6/r5/'); v0=a.Volume; b0=a.BoundBox
    for g in (1,-1): n=V(MJ['nU'][0],g*MJ['nU'][1],MJ['nU'][2]); e=V(MJ['E'][0][0],g*MJ['E'][0][1],MJ['E'][0][2]); a=a.cut(Part.makeCylinder(220,120,e+n*10,n))
    print(f'#brackets {v0/1000:.1f} -> {a.Volume/1000:.1f} cm3, width over both {b0.YLength:.0f} -> {a.BoundBox.YLength:.0f} mm, solids {len(a.Solids)}'); assert len(a.Solids)==2 and .5<a.Volume/v0<.75; done('403_angles',a,2)
run(main)
