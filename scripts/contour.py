# Silhouette of one part in a patent figure -> outline in mm.
import sys, os, json
from PIL import Image, ImageDraw, ImageFilter, ImageChops
figs, out, name = sys.argv[1:4]
JOBS = {  # fig, seed, mm/px, orientation
 'seat_7A': ('7A',(927,550),.2746,'up'),   'seat_1E': ('1E',(1200,450),.4402,'right'),
 'mid_1E':  ('1E',(700,560),.4402,'right'),'mid_1G':  ('1G',(1420,520),.4606,'right'),
 'mid_3B':  ('3B',(1280,800+-60),.2380,'right'),
 'head_1G': ('1G',(810,450),.3713,'right'),'head_3C': ('3C',(1000,560),.3263,'right'),
 'cantle_5C':('5C',(480,220),.3600,'front')}
fig, seed, mm, ori = JOBS[name]
src = 'fig5CD' if fig == '5C' else 'fig'+fig
im = Image.open(os.path.join(figs, src+'.png')).convert('L')
if fig == '5C': im = im.crop((0,0,1040,im.size[1]))
ink = im.point(lambda v: 0 if v < 150 else 255)
W,H = ink.size
pad = Image.new('L',(W+40,H+40),255); pad.paste(ink,(20,20))
ImageDraw.floodfill(pad,(0,0),128)                       # outside = 128
sil = pad.point(lambda v: 0 if v == 128 else 255)
op = sil.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(9))  # drop leader lines
sx,sy = seed[0]+20, seed[1]+20
assert op.getpixel((sx,sy)) == 255, f'{name}: seed is outside the part'
ImageDraw.floodfill(op,(sx,sy),200)
m = op.point(lambda v: 255 if v == 200 else 0)
box = m.getbbox(); px = m.load()
# Moore boundary trace
x0 = next(x for x in range(box[0],box[2]) if px[x,box[1]]); s=(x0,box[1])
N=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]
cur,d,pts = s,0,[s]
for _ in range(60000):
    for k in range(8):
        e=(d+6+k)%8; n=(cur[0]+N[e][0],cur[1]+N[e][1])
        if px[n]: cur,d=n,e; break
    if cur==s and len(pts)>50: break
    pts.append(cur)
closed = cur==s
pts=[(x-20,y-20) for x,y in pts]; b=[v-20 for v in box]
if ori=='right':   cy=(b[1]+b[3]-1)/2; P=[((x-b[0])*mm,(cy-y)*mm) for x,y in pts]
elif ori=='up':    cx=(b[0]+b[2]-1)/2; P=[((b[3]-1-y)*mm,(x-cx)*mm) for x,y in pts]
else:              cx=(b[0]+b[2]-1)/2; P=[((x-cx)*mm,(b[3]-1-y)*mm) for x,y in pts]
ax = 0 if ori=='front' else 1            # mirrored axis
prof={}
for p in P:
    k=round(p[1-ax]); v=p[ax]; a=prof.setdefault(k,[0,0]); a[0]=min(a[0],v); a[1]=max(a[1],v)
sym=max(abs(a[0]+a[1]) for k,a in prof.items())
size=[max(p[i] for p in P)-min(p[i] for p in P) for i in (0,1)]
json.dump({'name':name,'bbox_px':b,'mm_per_px':mm,'points':P},open(os.path.join(out,name+'.json'),'w'))
ov=im.convert('RGB'); ImageDraw.Draw(ov).line(pts+[pts[0]],fill=(255,0,0),width=4)
ov.save(os.path.join(out,name+'_overlay.png'))
print(f'{name:10s} closed={closed} pts={len(pts):5d} size={size[0]:.1f} x {size[1]:.1f} mm  max asymmetry={sym:.1f} mm')
assert closed, 'outline did not close'
