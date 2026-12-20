import os,sys,traceback
code=1
try:
    import Part; S=os.environ['SDIR']+'/v6/parts/'; c={}
    def g(n):
        if n not in c: s=Part.Shape(); s.read(S+n+'.brep'); c[n]=s
        return c[n]
    for p in os.environ['PAIRS'].split():
        a,b=p.split(':'); q=g(a).common(g(b)); print(f'#{a} x {b}: overlap {q.Volume:.1f} mm3'+(f'  at X[{q.BoundBox.XMin:.0f},{q.BoundBox.XMax:.0f}] Y[{q.BoundBox.YMin:.0f},{q.BoundBox.YMax:.0f}]' if q.Volume>.5 else ''))
    code=0; print('#OK')
except Exception: traceback.print_exc()
sys.stdout.flush(); sys.stderr.flush(); os._exit(code)
