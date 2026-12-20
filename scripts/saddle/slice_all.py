# every printable saddle part sliced for the P2S, three at a time; says time and weight, stops counting nothing silently
import sys, os, zipfile, re, json, subprocess, concurrent.futures as cf
S,OUT=sys.argv[1:3]; D=S+'/scripts/'; os.makedirs(OUT+'/bed',exist_ok=True); P,H,F=S+'/fut/p5/',S+'/fut/h7/',S+'/fut/soft5/'
SHEET=['PLASTIC=TPU','wall_loops=3','top_shell_layers=20','bottom_shell_layers=20','sparse_infill_density=15%','sparse_infill_pattern=grid','enable_support=0']; FOAM=['PLASTIC=TPU','wall_loops=2','top_shell_layers=3','bottom_shell_layers=3','sparse_infill_density=12%','sparse_infill_pattern=gyroid','enable_support=0']; SP=lambda q:['PLASTIC=TPU','wall_loops=0','top_shell_layers=0','bottom_shell_layers=0',f'sparse_infill_density={q}%','sparse_infill_pattern=gyroid','enable_support=0']; STRAP=['PLASTIC=TPU','wall_loops=5','sparse_infill_density=15%','sparse_infill_pattern=grid','enable_support=0']; HARD=['PLASTIC=PETG','wall_loops=4','sparse_infill_density=40%','sparse_infill_pattern=grid','enable_support=1','support_type=tree(auto)']
J=[]
for s in 'RL':
    for n in ('511_yubka','512_yubka','513_yubka','521_krylo','522_krylo','523_krylo','524_krylo'): J.append((f'{n}_{s}',P+f'{n}_{s}.stl',SHEET,1,'TPU лист'))
    J+=[(f'531_upor_{s}',H+f'531_upor_{s}.stl',FOAM,1,'TPU мягкий'),(f'551_valik_{s}',H+f'551_valik_{s}.stl',FOAM+['enable_support=1','support_type=tree(auto)'],1,'TPU мягкий'),(f'561_podushka_pered_{s}',H+f'561_podushka_pered_{s}.stl',FOAM+['enable_support=1','support_type=tree(auto)'],1,'TPU мягкий'),(f'562_podushka_zad_{s}',H+f'562_podushka_zad_{s}.stl',FOAM+['enable_support=1','support_type=tree(auto)'],1,'TPU мягкий'),(f'601_nakladka_{s}',H+f'601_nakladka_{s}.stl',HARD,1,'PETG')]
J+=[('541_putlische',H+'541_putlische.stl',STRAP,2,'TPU ремни'),('542_pristruga',H+'542_pristruga.stl',STRAP,4,'TPU ремни'),('543_remeshok',H+'543_remeshok.stl',STRAP,2,'TPU ремни'),('545_remen_1m',H+'545_remen_1m.stl',STRAP,2,'TPU ремни'),('602_podkladka',H+'602_podkladka.stl',HARD,2,'PETG'),('603_stoyka',H+'603_stoyka.stl',HARD,2,'PETG'),('604_planka',H+'604_planka.stl',HARD,1,'PETG'),('501_plastina_pered',F+'501_plastina_pered.stl',HARD,1,'PETG'),('501_plastina_zad',F+'501_plastina_zad.stl',HARD,1,'PETG')]
J+=[(f'502_{k}_{e}',F+f'502_{k}_{e}.stl',SP(20 if k=='plotnaya' else 10),1,'TPU губка') for k in ('plotnaya','myagkaya') for e in ('pered','zad')]+[(f'503_kozha_soty_{e}',F+f'503_kozha_soty_{e}.stl',SHEET,1,'TPU лист') for e in ('pered','zad')]
def run(j):
    n,p,o,c,g=j; z=f'{OUT}/{n}.3mf'
    if os.path.exists(z):                                     # sliced earlier from the same part with the same settings
        t=zipfile.ZipFile(z).read('Metadata/slice_info.config').decode('utf-8','replace'); q=lambda k:re.findall(k+r'" value="([^"]*)"',t); x=int(q('prediction')[0]); return n,c,g,(x//60,float(q('weight')[0]),q('support_used'),re.findall(r'<warning msg=.([^ ]*).',t)),''
    b=f'{OUT}/bed/{n}.stl'; assert os.path.exists(p),p; subprocess.run([sys.executable,'-I',D+'tobed.py',p,b],check=True,capture_output=True); r=subprocess.run([sys.executable,'-I','-X','utf8',D+'slice.py',S,OUT,b,n]+o,capture_output=True,text=True,encoding='utf-8',env={**os.environ,'PYTHONUTF8':'1'}); t=(r.stdout+r.stderr).strip(); m=re.search(r'; (\d+) h (\d+) min, ([\d.]+) g, supports (\S+), warnings (.*)',t); return n,c,g,(int(m[1])*60+int(m[2]),float(m[3]),m[4],m[5]) if m else None,t[-300:]
T={}; bad=[]; R={}
with cf.ThreadPoolExecutor(1) as ex:
    for n,c,g,v,t in ex.map(run,J):
        if not v: bad.append(n); print(f'#{n}: NOT SLICED {t}',flush=True); continue
        R[n]=dict(min=v[0],g=v[1],count=c,group=g); a=T.setdefault(g,[0,0.]); a[0]+=v[0]*c; a[1]+=v[1]*c; print(f'#{n} x{c}: {v[0]//60} h {v[0]%60} min, {v[1]:.0f} g, supports {v[2]}, warnings {v[3]}',flush=True)
print('#== totals'); [print(f'#{g}: {m/60:.1f} h, {w/1000:.2f} kg') for g,(m,w) in T.items()]; print(f'#all: {sum(m for m,_ in T.values())/60:.0f} h, {sum(w for _,w in T.values())/1000:.1f} kg; not sliced: {bad}'); json.dump(R,open(OUT+'/times.json','w'),indent=1); sys.exit(1 if bad else 0)
