# Closed regions (holes, slots, pockets, rib cells) of a plan figure -> positions and sizes in mm.
import sys, re, json
from PIL import Image
S, name = sys.argv[1:3]
MAN = {'seat_3A': ('3A',541,701.5,.2761,1392,188,1215), 'head_3C': ('3C',694,581,.3263,1331,135,1028)}
if name in MAN: fig,x0,cy,mm,x1,y0,y1 = MAN[name]
else:
    j=json.load(open(f'{S}/contours/{name}.json')); b=j['bbox_px']; mm=j['mm_per_px']; fig=name.split('_')[1]; x0,y0,x1,y1=b; cy=(b[1]+b[3]-1)/2
front = name.startswith('cantle')
im=Image.open(f"{S}/figs/fig{'5CD' if front else fig}.png").convert('L').crop((x0,y0,x1,y1)).point(lambda v:255 if v>=150 else 0)
W,H=im.size; raw=im.tobytes(); par=[]; st=[]; prev=[]
def find(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
for y in range(H):
    cur=[]
    for m in re.finditer(b'\xff+', raw[y*W:(y+1)*W]):
        a,e=m.span(); i=len(par); par.append(i); n=e-a; st.append([n,a,e-1,y,y,n*(a+e-1)/2,n*y]); cur.append((a,e,i))
        for (pa,pe,pi) in prev:
            if pa<e and a<pe:                       # 4-connected
                r,q=find(pi),find(i)
                if r!=q: par[q]=r
    prev=cur
reg={}
for i,s in enumerate(st):
    r=reg.setdefault(find(i),[0,1e9,-1,1e9,-1,0,0]); r[0]+=s[0]; r[1]=min(r[1],s[1]); r[2]=max(r[2],s[2]); r[3]=min(r[3],s[3]); r[4]=max(r[4],s[4]); r[5]+=s[5]; r[6]+=s[6]
out=[]
for r in reg.values():
    if r[1]==0 or r[3]==0 or r[2]==W-1 or r[4]==H-1: continue      # touches the frame
    w,h=(r[2]-r[1]+1)*mm,(r[4]-r[3]+1)*mm
    if max(w,h)<1.2: continue
    px,py=(r[1]+r[2])/2,(r[3]+r[4])/2
    X,Y = ((px-W/2)*mm,(H-py)*mm) if front else (px*mm,(cy-(y0+py))*mm)
    out.append([round(v,1) for v in (X,Y,w,h,r[0]*mm*mm,100*r[0]/((r[2]-r[1]+1)*(r[4]-r[3]+1)))])
out.sort(); json.dump({'name':name,'cols':['x','y','w','h','area','fill%'],'regions':out},open(f'{S}/features/{name}.json','w'))
half=[o for o in out if (o[0] if front else o[1])>=-1.0]
def mirrored(o):
    i=0 if front else 1; return any(abs(q[1-i]-o[1-i])<1.5 and abs(q[i]+o[i])<1.5 for q in out)
print(f'## {name}: {len(out)} closed regions, {sum(map(mirrored,out))} have a mirror twin; x y w h area fill% (one side)')
print(' | '.join(' '.join(f'{v:g}' for v in o) for o in half if o[4]>=1.0))
