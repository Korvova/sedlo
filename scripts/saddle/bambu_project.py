# flatten Bambu system presets, apply overrides, slice headless, read time and weight back from the 3MF
import sys, json, os, subprocess, zipfile, re, glob
S,OUT,stl,tag=sys.argv[1:5]; ov=dict(a.split('=',1) for a in sys.argv[5:]); fil_want=ov.pop('FIL','Bambu TPU 95A HF @BBL P2S'); B=os.path.join(os.environ['APPDATA'],'BambuStudio','system','BBL'); EXE=r'C:\Program Files\Bambu Studio\bambu-studio.exe'
def flat(kind,name):
    d=json.load(open(os.path.join(B,kind,name+'.json'),encoding='utf-8')); p=d.get('inherits',''); q=flat(kind,p) if p else {}; q.update(d)
    for i in d.get('include',[]) or []:
        f=os.path.join(B,kind,i+'.json')
        if os.path.exists(f): t=json.load(open(f,encoding='utf-8')); [q.__setitem__(k,v) for k,v in t.items() if k not in ('name','type','inherits','from','instantiation')]
    return q
m=flat('machine','Bambu Lab P2S 0.4 nozzle'); pn=next(n for n in ('0.20mm Standard @BBL P2S',) if os.path.exists(os.path.join(B,'process',n+'.json'))); p=flat('process',pn); fs=[os.path.basename(f)[:-5] for f in glob.glob(os.path.join(B,'filament','*P2S*.json'))]; fn=next((n for n in ({'TPU':['Bambu TPU 95A HF @BBL P2S','Bambu TPU 95A @BBL P2S'],'PETG':['Bambu PETG HF @BBL P2S','Bambu PETG Basic @BBL P2S','Generic PETG @BBL P2S']}[ov.pop('PLASTIC','TPU')]) if n in fs),None); assert fn,[n for n in fs if 'PETG' in n or 'TPU' in n]; f=flat('filament',fn)
for q,n,t in ((m,m['name'],'machine'),(p,pn,'process'),(f,fn,'filament')): q.update(name=n,type=t); q['from']='system'; q.pop('inherits',None); q.pop('include',None)
p.update({k:v for k,v in ov.items()}); p['compatible_printers']=[m['name']]; f['compatible_printers']=[m['name']]; os.makedirs(OUT,exist_ok=True); P=[os.path.join(OUT,f'{tag}_{n}.json') for n in ('machine','process','filament')]
for q,x in zip((m,p,f),P): json.dump(q,open(x,'w',encoding='utf-8'),ensure_ascii=False)
o=f'{tag}.3mf'; r=subprocess.run([EXE,'--load-settings',P[0]+';'+P[1],'--load-filaments',P[2],'--arrange','1','--curr-bed-type','Textured PEI Plate','--debug','2','--export-3mf',o,'--outputdir',OUT,stl],capture_output=True,timeout=400,creationflags=0x4000); z=os.path.join(OUT,o)
if not os.path.exists(z): print('#',tag,'not sliced, code',r.returncode); print((r.stdout+r.stderr).decode('utf-8','replace')[-900:]); sys.exit(1)
# the file keeps the settings but no machine code; the folder of this computer is taken out of it
import hashlib; src=zipfile.ZipFile(z); items=[(i,src.read(i.filename)) for i in src.infolist()]; src.close(); base=os.path.dirname(os.path.abspath(stl)).replace('\\','/'); n=0; tmp=z+'.part'
with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as w:
    for i,b in items:
        for q in (base+'/',base.replace('/','\\')+'\\',base.replace('/','\\\\')+'\\\\'): n+=b.count(q.encode()); b=b.replace(q.encode(),b'')
        w.writestr(i.filename,b)
os.replace(tmp,z); t=zipfile.ZipFile(z); left=[i for i in t.namelist() if re.search(os.environ.get('PRIVATE','[\\/]Users[\\/]').encode(),t.read(i),re.I)]; code=[i for i in t.namelist() if i.endswith('.gcode')]; print(f'#{tag}: project {os.path.getsize(z)/1e6:.2f} MB, paths removed {n}, left {left}, machine code {code}'); sys.exit(1 if left or code else 0)
