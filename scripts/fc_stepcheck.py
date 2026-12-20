# every solid of the STEP against its source solid: validity, position and volume measured on fine meshes
import os,sys,traceback
code=1
try:
    import Part; S=os.environ['SDIR']
    def mv(s):
        p,f=s.tessellate(.05); return abs(sum(p[a].dot(p[b].cross(p[c])) for a,b,c in f))/6
    src=[]
    for n in ('105_head','107_mid','103_seat','281_inserts','592_cantle_body','594_cantle_sides','111_gullet_bar','117_points','115_stirrup_bars','119_fixings'):
        s=Part.Shape(); s.read(f'{S}/v6/parts/{n}.brep'); src+=[(n,q) for q in s.Solids]
    t=Part.Shape(); t.read(S+'/v6/out/Dressage-V6.step'); st=list(t.Solids); c=lambda q:q.BoundBox.Center; worst=0; inv=0
    for n,q in src:
        m=min(st,key=lambda r:(c(r)-c(q)).Length+abs(r.BoundBox.DiagonalLength-q.BoundBox.DiagonalLength)); st.remove(m); a,b=mv(q),mv(m); e=abs(a-b)/a*100; worst=max(worst,e); inv+=not m.isValid()
        if q.Volume>3000: print(f'#{n:17s} mesh cm3 source {a/1000:8.3f} step {b/1000:8.3f} diff {e:.3f} %   (kernel: {q.Volume/1000:.2f} / {m.Volume/1000:.2f})  shift {(c(m)-c(q)).Length:.3f} mm valid={m.isValid()}')
    print(f'#all {len(src)} solids matched, worst mesh difference {worst:.3f} %, invalid in STEP: {inv}'); assert not st and worst<.2 and inv==0; code=0; print('#OK')
except Exception: traceback.print_exc()
sys.stdout.flush(); sys.stderr.flush(); os._exit(code)
