import sys, json
from PIL import Image, ImageDraw, ImageChops
S,v=sys.argv[1],int(sys.argv[2]); n=('6A','1A')[v]; fig=Image.open(f'{S}/figs/fig{n}.png').convert('RGB'); im=Image.new('RGB',fig.size,(255,255,255)); d=ImageDraw.Draw(im); C=((120,170,235),(240,190,90),(140,210,150),(225,170,200),(190,160,225),(190,190,190),(170,210,225),(235,205,120),(200,220,170),(120,120,130))
for r in json.load(open(f'{S}/v6/proj{v}.json')):
    s=.45+.55*r[2]; d.polygon([tuple(r[3+2*i:5+2*i]) for i in range(3)],fill=tuple(int(q*s) for q in C[r[1]]))
ImageChops.multiply(im,fig).save(f'{S}/v6/overlay2_{n}.png'); im.save(f'{S}/v6/render_{n}.png'); print('overlay',n)
