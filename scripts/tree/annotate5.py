import sys, json, os
from PIL import Image, ImageDraw, ImageFont
S=sys.argv[1]; O=S+'/media3/'; ST=json.load(open(O+'steps.json',encoding='utf-8')); M=json.load(open(S+'/metal.json')); V=dict(strip=round(M['L'][-1]-M['L'][0]),plate=round(M['plate']['len'])); FT=json.load(open(O+'features.json',encoding='utf-8')); Q=[json.load(open(f'{O}timeline_{a}-3.json')) for a in range(3)]; tl=Q[0]['tl']; TG={int(k):v for q in Q for k,v in q['tags'].items()}; NS=len(ST); F=lambda n,s:ImageFont.truetype('C:/Windows/Fonts/'+n,s); b,r,m=F('arialbd.ttf',34),F('arial.ttf',25),F('arialbd.ttf',25); os.makedirs(O+'frames',exist_ok=True); gif=[]
for f,(k,t) in enumerate(tl):
    im=Image.open(f'{O}raw/{f:04d}.png').convert('RGBA'); bg=Image.new('RGBA',im.size,(243,245,247,255)); bg.alpha_composite(im); d=ImageDraw.Draw(bg)
    title=f'{k+1}. {ST[k]["t"]}' if k<NS else FT[k-NS]['t']; cap=ST[k]['c'].format(**V) if k<NS else FT[k-NS]['c']; shop=cap.startswith('МАГАЗИН')
    pl=lambda x0,y0,x1,y1: bg.alpha_composite(Image.new('RGBA',(int(x1-x0),int(y1-y0)),(243,245,247,232)),(int(x0),int(y0))); pl(24,20,48+d.textlength(title,font=b),76); d.text((36,28),title,font=b,fill=(22,32,44)); d.rectangle((0,654,1280,720),fill=(201,84,8) if shop else (34,48,66)); d.text((36,672),cap,font=m if shop else r,fill='white'); w=d.textlength(cap,font=m if shop else r); assert w<1210,(k,w)
    tg=TG.get(f)
    if k>=NS and tg is not None:
        big=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',64); tx=(tg[:2]+'.'+tg[2]+' дюйма') if isinstance(tg,str) else ('нейтраль' if abs(tg)<.5 else f'{tg:+.0f} мм'); d.text((1244,560),tx,font=big,fill=(22,32,44),anchor='ra')
    lf=F('arial.ttf',22); rows=[((62,79,105),'печать: PETG, твёрдый пластик')]+([((242,107,18),'покупной металл')] if k>=1 else [])+([((158,161,166),'винты и гайки')] if k>=0 else [])
    if k>=NS and FT[k-NS]['id']=='size': rows.insert(0,((51,140,128),'сменное сиденье, тоже PETG'))
    if k>=NS and FT[k-NS]['id']=='trim': rows.insert(0,((204,41,31),'отпилить'))
    pl(872,24,1270,36+31*len(rows))
    for i_,(c_,t_) in enumerate(rows): d.rectangle((884,34+i_*31,904,54+i_*31),fill=c_); d.text((914,31+i_*31),t_,font=lf,fill=(22,32,44)); assert 914+d.textlength(t_,font=lf)<1270,t_
    out=bg.convert('RGB'); out.save(f'{O}frames/{f:04d}.png',compress_level=1)
    if f%3==0: gif.append(out.resize((640,360),Image.LANCZOS))
pal=Image.new('RGB',(640,360*6)); [pal.paste(gif[int(i*(len(gif)-1)/5)],(0,360*i)) for i in range(6)]; pal=pal.quantize(128,method=Image.Quantize.MEDIANCUT); q=[g.quantize(palette=pal,dither=Image.Dither.NONE) for g in gif]
q[0].save(O+'Dressage-V6-assembly.gif',save_all=True,append_images=q[1:],duration=125,loop=0,optimize=False,disposal=1); g=Image.open(O+'Dressage-V6-assembly.gif'); print('#gif',g.n_frames,'frames',round(os.path.getsize(O+'Dressage-V6-assembly.gif')/2**20,1),'MB'); assert g.n_frames>150
