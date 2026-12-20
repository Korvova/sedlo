import os, sys, traceback
code=1
try:
    import FreeCAD, Part; S=os.environ['SDIR']; d=FreeCAD.newDocument('Dressage_V61'); n=0
    T={'105_head':'105 Головка PETG','107_mid':'107 Переходник PETG','103_seat':'103 Сиденье 17.5 PETG','301_seat_splice':'301 Стыковая планка PETG','281_inserts':'281 Вставки PETG','595_cantle_body':'595 Корпус луки PETG','596_cantle_cover':'596 Крышка луки PETG','594_cantle_sides':'594 Боковины луки PETG','117_points':'117 Накладки крыльев PETG','302_spacers_top':'302 Прокладки верхние PETG','303_spacers_bottom':'303 Прокладки нижние PETG','401_strip':'401 Полоса 20x4, металл','402_plates':'402 Пластины 180x40x2, металл','403_angles':'403 Уголки KUR 50x50x50x2, металл','404_backing':'404 Ответные пластины, металл','119_fixings':'119 Винты и гайки'}
    for k,t in T.items(): s=Part.Shape(); s.read(f'{S}/v6/r6/{k}.brep'); o=d.addObject('Part::Feature','P'+k); o.Label=t; o.Shape=s; n+=1; assert s.isValid(),k
    for z in ('170','180','185'):
        g=d.addObject('App::DocumentObjectGroup','Seat'+z); g.Label=f'Сиденье {z[:2]}.{z[2]} вместо 17.5'
        for k in ('103_seat','301_seat_splice','281_inserts'): s=Part.Shape(); s.read(f'{S}/v6/b3_s{z}/{k}.brep'); o=d.addObject('Part::Feature',f'P{k}_{z}'); o.Label=f'{T[k][:3]} {z[:2]}.{z[2]}'; o.Shape=s; o.Visibility=False; g.addObject(o); n+=1; assert s.isValid(),k+z
    d.recompute(); d.saveAs(S+'/v62/Dressage-V6.1.FCStd'); print(f'#saved {n} parts'); code=0
except Exception: traceback.print_exc()
sys.stdout.flush(); sys.stderr.flush(); os._exit(code)
