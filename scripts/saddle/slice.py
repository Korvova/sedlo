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
o=f'{tag}.3mf'; r=subprocess.run([EXE,'--load-settings',P[0]+';'+P[1],'--load-filaments',P[2],'--arrange','1','--curr-bed-type','Textured PEI Plate','--slice','0','--debug','2','--export-3mf',o,'--outputdir',OUT,stl],capture_output=True,timeout=400,creationflags=0x4000); z=os.path.join(OUT,o)
if not os.path.exists(z): print('#',tag,'not sliced, code',r.returncode); print((r.stdout+r.stderr).decode('utf-8','replace')[-900:]); sys.exit(1)
Z=zipfile.ZipFile(z); c=Z.read('Metadata/slice_info.config').decode('utf-8','replace'); g=lambda k:re.findall(k+r'" value="([^"]*)"',c); s=int(g('prediction')[0]); print(f"#{tag}: {fn}; {s//3600} h {s%3600//60} min, {g('weight')[0]} g, supports {g('support_used')}, warnings {re.findall(r'<warning msg=.([^ ]*).',c)}")
