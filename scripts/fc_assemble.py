# parts -> one FCStd + one STEP in a staging folder, then both files are reopened and checked
import os,sys,json,traceback
code=1
try:
    import FreeCAD as A, Part, Import
    S=os.environ['SDIR']; D=S+'/v6/parts/'; O=S+'/v6/out/'; os.makedirs(O,exist_ok=True)
    N=[('105_head','105 Головка'),('107_mid','107 Переходник'),('103_seat','103 Сиденье'),('281_inserts','281 Усиливающие вставки'),('592_cantle_body','592 Задняя лука'),('594_cantle_sides','594 Боковины луки'),('111_gullet_bar','111 Дуга'),('117_points','117 Накладки крыльев'),('115_stirrup_bars','115 Путлищные замки'),('119_fixings','119 Головки винтов')]
    doc=A.newDocument('Dressage_V6'); ref={}; objs=[]
    for n,l in N:
        s=Part.Shape(); s.read(D+n+'.brep'); assert s.isValid(),n; o=doc.addObject('Part::Feature','Part_'+n); o.Label=l; o.Shape=s; objs.append(o); ref[o.Name]=(s.Volume,len(s.Solids))
    doc.recompute(); doc.saveAs(O+'Dressage-V6.FCStd'); Import.export(objs,O+'Dressage-V6.step'); A.closeDocument(doc.Name)
    d=A.openDocument(O+'Dressage-V6.FCStd')
    for n,(v,k) in ref.items(): s=d.getObject(n).Shape; assert s.isValid() and abs(s.Volume-v)<1 and len(s.Solids)==k,'FCStd: '+n
    print('#FCStd reopened:',len(d.Objects),'objects, all valid, volumes unchanged'); A.closeDocument(d.Name)
    t=Part.Shape(); t.read(O+'Dressage-V6.step'); tv=sum(v for v,k in ref.values()); tk=sum(k for v,k in ref.values()); b=t.optimalBoundingBox(False)
    print(f'#STEP reopened: {len(t.Solids)} solids (expected {tk}), volume {t.Volume/1000:.1f} cm3 (expected {tv/1000:.1f}), size {b.XLength:.0f} x {b.YLength:.0f} x {b.ZLength:.0f} mm')
    assert len(t.Solids)==tk and abs(t.Volume-tv)<tv*1e-3; code=0; print('#OK')
except Exception: traceback.print_exc()
sys.stdout.flush(); sys.stderr.flush(); os._exit(code)
