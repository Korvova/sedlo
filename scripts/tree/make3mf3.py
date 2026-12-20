# one 3MF per print bed, geometry in mm; every file is reopened and checked
import sys, struct, os, zipfile, re, json
S=sys.argv[1]; I0=S+'/v6/out3/stl/'; O0=S+'/v6/out3/3mf/'; BED=256; GAP=6; bad=0
M0='Основной комплект, сиденье 17.5/'
PL=[(M0,'Стол 1 Головка левая 105L',['105_head_L']),(M0,'Стол 2 Головка правая 105R',['105_head_R']),(M0,'Стол 3 Сиденье левое 103L',['103_seat_L']),(M0,'Стол 4 Сиденье правое 103R',['103_seat_R']),(M0,'Стол 5 Переходник 107',['107_mid']),(M0,'Стол 6 Корпус луки 595',['595_cantle_body']),(M0,'Стол 7 Крышка луки 596',['596_cantle_cover']),(M0,'Стол 8 Вставки 281',['281_inserts_L','281_inserts_R']),(M0,'Стол 9 Боковины луки 594',['594_cantle_sides_L','594_cantle_sides_R']),(M0,'Стол 10 Мелкие 117 301 302 303',['117_points_L','117_points_R','301_seat_splice','302_spacers_top_L','302_spacers_top_R','303_spacers_bottom_L','303_spacers_bottom_R'])]
for z in ('17.0','18.0','18.5'): PL+=[(f'Сиденье {z}/',f'{z} Стол 1 Сиденье левое 103L',['103_seat_L']),(f'Сиденье {z}/',f'{z} Стол 2 Сиденье правое 103R',['103_seat_R']),(f'Сиденье {z}/',f'{z} Стол 3 Вставки 281 и планка 301',['281_inserts_L','281_inserts_R','301_seat_splice'])]
def stl(n):
    b=open(I+n+'.stl','rb').read(); m=struct.unpack('<I',b[80:84])[0]; V={}; vs=[]; ts=[]
    for i in range(m):
        f=struct.unpack_from('<9f',b,84+50*i+12); t=[]
        for j in (0,3,6):
            k=(round(f[j],3),round(f[j+1],3),round(f[j+2],3))
            if k not in V: V[k]=len(vs); vs.append(k)
            t.append(V[k])
        if len(set(t))==3: ts.append(t)
    return vs,ts
def pack(sz):
    best=None; n=len(sz)
    for mask in (range(2**n) if n<9 else range(0,2**n,1)):
        r=[(b,a,1) if mask>>i&1 else (a,b,0) for i,(a,b) in enumerate(sz)]; x=y=h=0; W=BED-2; pos=[]; w=0
        for i in sorted(range(n),key=lambda i:-r[i][1]):
            if x and x+r[i][0]>W: y+=h+GAP; x=h=0
            pos.append((i,x,y,r[i])); x+=r[i][0]+GAP; h=max(h,r[i][1]); w=max(w,x-GAP)
        if w<=W and y+h<=BED-2 and (best is None or y+h<best[0]): best=(y+h,w,pos)
    return best
for sub_,name,parts in PL:
    I=I0+sub_; O=O0+sub_; os.makedirs(O,exist_ok=True)
    M=[stl(n) for n in parts]; sz=[(max(v[0] for v in vs)-min(v[0] for v in vs),max(v[1] for v in vs)-min(v[1] for v in vs)) for vs,_ in M]; q=pack(sz)
    if not q: print('#',name,'DOES NOT FIT',sz); bad+=1; continue
    H,W,pos=q; obj=[]; it=[]
    for i,x,y,(w,h,rot) in pos:
        vs,ts=M[i]; cx=BED/2-W/2+x+w/2; cy=BED/2-H/2+y+h/2; R='0 1 0 -1 0 0 0 0 1' if rot else '1 0 0 0 1 0 0 0 1'
        obj.append(f'<object id="{i+1}" type="model" name="{parts[i]}"><mesh><vertices>'+''.join(f'<vertex x="{a}" y="{b}" z="{c}"/>' for a,b,c in vs)+'</vertices><triangles>'+''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in ts)+'</triangles></mesh></object>'); it.append(f'<item objectid="{i+1}" transform="{R} {cx:.3f} {cy:.3f} 0"/>')
    x='<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="ru" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><metadata name="Title">'+name+'</metadata><resources>'+''.join(obj)+'</resources><build>'+''.join(it)+'</build></model>'; p=O+name+'.3mf'
    with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'); z.writestr('3D/3dmodel.model',x)
    import xml.etree.ElementTree as ET
    r=ET.fromstring(zipfile.ZipFile(p).read('3D/3dmodel.model')); ns='{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'; B=[]
    for item in r.iter(ns+'item'):
        t=list(map(float,item.get('transform').split())); ob=next(o for o in r.iter(ns+'object') if o.get('id')==item.get('objectid')); P=[(float(v.get('x')),float(v.get('y'))) for v in ob.iter(ns+'vertex')]; X=[a*t[0]+b*t[3]+t[9] for a,b in P]; Y=[a*t[1]+b*t[4]+t[10] for a,b in P]; B.append((min(X),max(X),min(Y),max(Y)))
    ok=all(b[0]>=1 and b[1]<=255 and b[2]>=1 and b[3]<=255 for b in B) and all(a[1]<b[0]+.01 or b[1]<a[0]+.01 or a[3]<b[2]+.01 or b[3]<a[2]+.01 for i,a in enumerate(B) for b in B[:i]) and len(B)==len(parts); bad+=not ok
    print(f'#{name}: {len(B)} parts, uses {W:.0f} x {H:.0f} mm','' if ok else '  <-- PROBLEM')
sys.exit(1 if bad else 0)
