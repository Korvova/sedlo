# titles, subtitles and material labels of the voiced film. args: scratch, a-b | probe
import sys, json, os, re
from PIL import Image, ImageDraw, ImageFont
S,MODE=sys.argv[1:3]; O=S+'/film/'; SC=json.load(open(O+'scenes.json',encoding='utf-8')); ST=json.load(open(S+'/media3/steps.json',encoding='utf-8')); FT=json.load(open(S+'/media3/features.json',encoding='utf-8')); NS=len(ST); FPS=24; F=lambda n,s:ImageFont.truetype('C:/Windows/Fonts/'+n,s); INK=(22,32,44); fb,fs,fl,fh,fm=F('arialbd.ttf',34),F('arial.ttf',27),F('arial.ttf',23),F('arialbd.ttf',62),F('arial.ttf',25)
probe=MODE=='probe'; NJ=[json.load(open(f'{O}new_{"probe" if probe else f"{a}-4"}.json',encoding='utf-8')) for a in range(1 if probe else 4)]; LB={int(k):v for j in NJ for k,v in j['labels'].items()}; NT=NJ[0]['tl']
import glob; TJ=[json.load(open(p)) for p in (sorted(glob.glob(O+'tree_*.json')) if probe else [f'{O}tree_{a}-4.json' for a in range(4)])]; TT=TJ[0]['tl']; TG={int(k):v for j in TJ for k,v in j['tags'].items()}
new,tree={},{}; [new.setdefault(n,[]).append(i) for i,(n,_) in enumerate(NT)]; [tree.setdefault(n,[]).append(i) for i,(_,_,n) in enumerate(TT)]
PLAN=[]
for r in SC:
    L=(tree if r['n'] in tree else new)[r['n']]; PLAN+=[(r['n'],k/len(L),'t' if r['n'] in tree else 'n',i) for k,i in enumerate(L)]
D_=ImageDraw.Draw(Image.new('RGB',(8,8))); W=lambda t,f:D_.textlength(t,font=f)
def wrap(t,f,w):
    R=['']
    for x in t.split(): 
        if W((R[-1]+' '+x).strip(),f)<=w: R[-1]=(R[-1]+' '+x).strip()
        else: R.append(x)
    return R
def chunks(t):                                               # subtitles of at most two lines, cut at sentence and comma
    P=[p for p in re.split(r'(?<=[.!?])\s+',t) if p]; R=[]
    for p in P:
        while len(wrap(p,fs,1180))>2: i=max(p.rfind(', ',0,150),p.rfind(' ',0,110) if ', ' not in p[:150] else 0); R.append(p[:i+1].strip()); p=p[i+1:].strip()
        if R and len(R[-1])+len(p)<70: R[-1]+=' '+p
        else: R.append(p)
    c=0; n=sum(map(len,R)); Q=[]
    for x in R: Q.append((c/n,x)); c+=len(x)
    return Q
SUB={r['n']:chunks(r['text']) for r in SC}; TI={r['n']:r['title'] for r in SC}
def make(p,n,u,kind,i,src):
    im=Image.open(src).convert('RGBA'); bg=Image.new('RGBA',im.size,(243,245,247,255)); bg.alpha_composite(im); d=ImageDraw.Draw(bg); pl=lambda a,b,c,e,al=228: bg.alpha_composite(Image.new('RGBA',(int(c-a),int(e-b)),(243,245,247,al)),(int(a),int(b)))
    if kind=='n':
        for x,y,t in LB.get(i,[]):
            w=W(t,fl); x=min(max(x,w/2+16),1264-w/2); y=min(max(y,92),600); pl(x-w/2-8,y-16,x+w/2+8,y+16,236); d.text((x,y),t,font=fl,fill=INK,anchor='mm')
    if n==1 or n==14:
        t='Седло для Джексон Вили'; w=W(t,fh); pl(640-w/2-20,24,640+w/2+20,108,225); d.text((640,66),t,font=fh,fill=INK,anchor='mm')
        if n==14 and u>.12:
            for k,t in enumerate(('файлы для печати 3MF и STL','инструкция в PDF','ролики сборки','размеры и выкройки')): w=W(t,fm); pl(52,236+k*44,52+w+36,236+k*44+36); d.rectangle((62,248+k*44,72,258+k*44),fill=(204,41,31)); d.text((84,254+k*44),t,font=fm,fill=INK,anchor='lm')
    elif n==13: t='Макет. Не для верховой езды'; f=F('arialbd.ttf',46); w=W(t,f); d.rectangle((640-w/2-24,26,640+w/2+24,98),fill=(176,32,26)); d.text((640,62),t,font=f,fill='white',anchor='mm')
    else: w=W(TI[n],fb); pl(24,20,48+w,74); d.text((36,26),TI[n],font=fb,fill=INK)
    if kind=='t':
        k=TT[i][0]; t=f'шаг {k+1}: {ST[k]["t"].lower()}' if k<NS else FT[k-NS]['t'].split(': ')[-1]; w=W(t,fm); pl(24,74,48+w,110); d.text((36,78),t,font=fm,fill=(70,84,100)); rows=[((62,79,105),'печать: PETG, твёрдый'),((242,107,18),'покупной металл'),((158,161,166),'винты и гайки')]; rows=[((51,140,128),'сменное сиденье, PETG')]+rows if k>=NS and FT[k-NS]['id']=='size' else [((204,41,31),'отпилить')]+rows if k>=NS and FT[k-NS]['id']=='trim' else rows; pl(930,24,1270,36+31*len(rows))
        for j,(c,x) in enumerate(rows): d.rectangle((942,34+j*31,962,54+j*31),fill=c); d.text((972,31+j*31),x,font=F('arial.ttf',22),fill=INK)
        tg=TG.get(i)
        if tg is not None: x=(tg[:2]+'.'+tg[2]+' дюйма') if isinstance(tg,str) else ('нейтраль' if abs(tg)<.5 else f'{tg:+.0f} мм'); f=F('arialbd.ttf',56); w=W(x,f); pl(1236-w,516,1268,588); d.text((1252,552),x,font=f,fill=INK,anchor='rm')
        c=ST[k]['c'] if k<NS else ''
        if c.startswith('МАГАЗИН'): t=c.replace('МАГАЗИН: ','').format(strip=469,plate=126); w=W(t,fl); d.rectangle((24,592,52+w,628),fill=(201,84,8)); d.text((38,610),t,font=fl,fill='white',anchor='lm')
    t=[x for a,x in SUB[n] if a<=u+1e-9][-1]; L=wrap(t,fs,1180); assert len(L)<=2,t; d.rectangle((0,636,1280,720),fill=(34,48,66)); [d.text((640,678+(j-(len(L)-1)/2)*34),x,font=fs,fill='white',anchor='mm') for j,x in enumerate(L)]; bg.convert('RGB').save(p,compress_level=1)
if probe:
    os.makedirs(O+'probe_text',exist_ok=True); m=0
    for q,(n,u,kind,i) in enumerate(PLAN):
        s=f'{O}{"probe_tree" if kind=="t" else "probe"}/{i:05d}.png'
        if os.path.exists(s): make(f'{O}probe_text/{q:05d}.png',n,u,kind,i,s); m+=1
    print('#text on',m,'frames of',len(PLAN),'film seconds',round(len(PLAN)/24)); [print(n,[x for _,x in SUB[n]]) for n in (3,9)]
else:
    a,b=[int(x) for x in MODE.split('-')]; os.makedirs(O+'frames',exist_ok=True)
    for q,(n,u,kind,i) in enumerate(PLAN):
        if q%b==a: make(f'{O}frames/{q:05d}.png',n,u,kind,i,f'{O}{"raw_tree" if kind=="t" else "raw"}/{i:05d}.png')
    print('#frames with text',MODE,'of',len(PLAN))
