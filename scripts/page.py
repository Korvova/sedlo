import sys, json, base64, io, os
from PIL import Image
S=sys.argv[1]; O=S+'/v6/out/'; v=json.load(open(S+'/v6/verify.json'))
def b(p,w=1500):
    im=Image.open(p).convert('RGB'); im.thumbnail((w,w)); f=io.BytesIO(); im.save(f,'JPEG',quality=88); return 'data:image/jpeg;base64,'+base64.b64encode(f.getvalue()).decode()
pair=lambda i,t,a,c: f'<section><h2>{t}</h2><div class="cmp"><img src="{b(a)}" alt="Чертёж патента"><img class="top" id="i{i}" src="{b(c)}" alt="Модель V6 на чертеже"></div><input type="range" min="0" max="100" value="50" aria-label="Граница сравнения" oninput="document.getElementById(\'i{i}\').style.clipPath=\'inset(0 0 0 \'+this.value+\'%)\'"></section>'
names={'Fig6A-view':'Ракурс фиг. 6A','Exploded':'Разнесённая сборка','Top':'Сверху','Bottom':'Снизу','Under34':'Снизу под углом','Left':'Сбоку','Front':'Спереди','Rear':'Сзади','Rear34':'Сзади под углом','HeadClose':'Передняя лука'}
views=''.join(f'<figure><img src="{b(O+"views/"+n+".png",1200)}" alt="{t}"><figcaption>{t}</figcaption></figure>' for n,t in names.items())
r=lambda n,d: f'<tr><td>{n}</td><td>{d["median_mm"]}</td><td>{d["p90_mm"]}</td><td>{d["points"]}</td></tr>'
q=lambda n,d: f'<tr><td>{n}</td><td>{d["rms_mm"]}</td><td>{d["worst_mm"]}</td></tr>'
h=f'''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Dressage V6: сверка с патентом</title>
<style>body{{font:16px/1.5 system-ui;margin:2rem auto;max-width:1200px;padding:0 1rem;color:#1b2630;background:#f5f7f8}}.cmp{{position:relative;background:#fff}}.cmp img{{width:100%;display:block}}.cmp .top{{position:absolute;inset:0;clip-path:inset(0 0 0 50%)}}input{{width:100%}}.g{{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:1rem}}figure{{margin:0;background:#fff}}figure img{{width:100%}}figcaption{{padding:.5rem .75rem}}table{{border-collapse:collapse;margin:1rem 0}}td,th{{padding:.35rem .9rem;border-bottom:1px solid #ccd5da;text-align:left}}</style>
<h1>Dressage V6: сверка с чертежами GB2636177A</h1><p>Ползунок сдвигает границу: слева чертёж, справа та же фигура с наложенной моделью.</p>
{pair(1,'Фиг. 6A',S+'/figs/fig6A.png',S+'/v6/overlay2_6A.png')}{pair(2,'Фиг. 1A (другое исполнение луки и крыльев)',S+'/figs/fig1A.png',S+'/v6/overlay2_1A.png')}
<h2>Отклонения, мм</h2><table><tr><th>Точки на перспективной фигуре</th><th>медиана</th><th>90 % точек не хуже</th><th>точек</th></tr>{r('Фиг. 6A',v['fig6A'])}{r('Фиг. 1A',v['fig1A'])}</table>
<table><tr><th>Контур в плане, фиг. 1E</th><th>среднеквадратичное</th><th>наибольшее</th></tr>{q('103 Сиденье',v['103_seat'])}{q('107 Переходник',v['107_mid'])}</table>
<h2>Виды модели</h2><div class="g">{views}</div></html>'''
open(O+'Compare-V6.html','w',encoding='utf-8').write(h); print('#page',os.path.getsize(O+'Compare-V6.html')//1024,'KB')
