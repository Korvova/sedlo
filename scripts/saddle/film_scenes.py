# new scenes of the voiced film: plastics, first prints, shopping, soft seat, sewing, putting the saddle on. args: scratch, mode (a-b | probe)
import bpy, bmesh, sys, json, math, os, numpy as np
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
S,MODE=sys.argv[sys.argv.index('--')+1:]; O=S+'/film/'; SC={r['n']:r for r in json.load(open(O+'scenes.json',encoding='utf-8'))}; FPS=24; sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_cavity=True; sh.cavity_type='BOTH'; sh.show_object_outline=True; sh.object_outline_color=(.10,.12,.15); sh.show_shadows=False; sc.display.render_aa='8'; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'; i=sc.render.image_settings; i.file_format='PNG'; i.color_mode='RGBA'; i.compression=30; sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=1280,720,100
def M(n,c): m=bpy.data.materials.new('f_'+n); m.diffuse_color=(*c,1); m.roughness=.55; return m
PET,PET2,TP,TP2_,MET,BOL,RD,WH,SI,HX,G20,G10,YL,GR,TB,NZ=M('petg',(.24,.31,.41)),M('petg2',(.46,.56,.68)),M('tpu',(.075,.08,.09)),M('tpu2',(.13,.14,.155)),M('metal',(.95,.42,.07)),M('bolt',(.62,.63,.65)),M('red',(.80,.03,.03)),M('white',(.93,.95,.97)),M('silver',(.63,.65,.68)),M('hex',(.17,.18,.20)),M('g20',(.12,.42,.20)),M('g10',(.48,.76,.22)),M('stitch',(1.,.78,.10)),M('grey',(.55,.58,.62)),M('table',(.80,.83,.86)),M('noz',(.85,.55,.15))
def paint(o,m): 
    if o.type=='MESH': o.data.materials.clear(); o.data.materials.append(m)
A=[o for o in bpy.data.objects if o.type=='MESH']; col=lambda c:[o for o in bpy.data.collections[c].objects if o.type=='MESH']; G={}
G['tree']=[o for o in col('9 Ленчик внутри')]; [paint(o,MET if o.name[7:8]=='4' else BOL if '119' in o.name else PET2 if any(k in o.name for k in ('107','281','594','117','302','303')) else PET) for o in G['tree']]
H=col('A Твёрдые PETG'); G['plate']=[o for o in H if o.name[:3]=='501']; G['cover']=[o for o in H if o.name[:3] in ('601','604')]; G['post']=[o for o in H if o.name[:3]=='603']; G['pad602']=[o for o in H if o.name[:3]=='602']; [paint(o,PET2) for k in ('plate','post','pad602') for o in G[k]]; [paint(o,SI) for o in G['cover']]
W=col('B Мягкие блоки TPU'); G['roll']=[o for o in W if o.name[:3]=='551']; G['cush']=[o for o in W if o.name[:3] in ('561','562')]; [paint(o,TP) for o in W]; G['skirt']=[o for o in col('C Панели TPU') if o['panel'][:2]=='51']; G['flap']=[o for o in col('C Панели TPU') if o['panel'][:2]=='52']; [paint(o,TP) for o in G['skirt']]; [paint(o,TP2_) for o in G['flap']]
P5=col('D Губка TPU'); G['firm']=[o for o in P5 if 'плотная' in o.name]; G['soft']=[o for o in P5 if 'мягкая' in o.name]; [paint(o,G20) for o in G['firm']]; [paint(o,G10) for o in G['soft']]; G['skin']=[o for o in A if 'соты' in o.name or 'кант' in o.name]; [paint(o,HX) for o in G['skin']]; G['knee']=[o for o in A if 'Упор под колено' in o.name]; [paint(o,TP2_) for o in G['knee']]
FB=[o for o in A if o.name.startswith('Ткань')]; G['redback']=[o for o in FB if 'угловая' in o.name]; G['redroll']=[o for o in FB if 'полоса' in o.name]; G['white']=[o for o in FB if 'белая' in o.name]; [paint(o,RD) for o in G['redback']+G['redroll']]; [paint(o,WH) for o in G['white']]; G['strap']=[o for o in col('5 Ремни и стремена')]; [paint(o,BOL if 'Стремя, дуга' in o.name else TP2_) for o in G['strap']]; G['button']=[o for o in A if o.name.startswith('Кнопка')]; [paint(o,BOL) for o in G['button']]
known={o.name for v in G.values() for o in v}
for o in bpy.data.objects:
    if o.type in ('LIGHT',) or (o.type=='MESH' and o.name not in known): o.hide_render=True
for c in bpy.data.collections: c.hide_render=False
EX=[]                                                        # extra props
def new(n,V,F,m,smooth=False):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in V],[],[tuple(f) for f in F]); b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); me.materials.append(m); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); EX.append(o); me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); smooth and me.set_sharp_from_angle(angle=.6); return o
def box(n,x,y,z,m,c=(0,0,0)): V=[(c[0]+a*x/2,c[1]+b*y/2,c[2]+d*z/2) for a in (-1,1) for b in (-1,1) for d in (-1,1)]; return new(n,V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m)
def cyl(n,r,h,m,seg=40,r2=None,c=(0,0,0),axis='z'):
    q=np.linspace(0,2*np.pi,seg,endpoint=False); V=[(r*np.cos(a),r*np.sin(a),-h/2) for a in q]+[((r if r2 is None else r2)*np.cos(a),(r if r2 is None else r2)*np.sin(a),h/2) for a in q]; F=[(i,(i+1)%seg,seg+(i+1)%seg,seg+i) for i in range(seg)]+[tuple(range(seg))[::-1],tuple(range(seg,2*seg))]; V=[(v[2],v[1],v[0]) if axis=='x' else (v[0],v[2],v[1]) if axis=='y' else v for v in V]; return new(n,[(v[0]+c[0],v[1]+c[1],v[2]+c[2]) for v in V],F,m,True)
def group(*o): return list(o)
def spool(n,m): return group(cyl(n+'a',.100,.004,GR,64,axis='y',c=(0,-.033,0)),cyl(n+'b',.100,.004,GR,64,axis='y',c=(0,.033,0)),cyl(n+'c',.086,.062,m,64,axis='y'))
def stl(p,m,n):
    old=set(bpy.data.objects); bpy.ops.wm.stl_import(filepath=p); o=(set(bpy.data.objects)-old).pop(); [c.objects.unlink(o) for c in list(o.users_collection)]; sc.collection.objects.link(o); o.data.transform(Matrix.Scale(.001,4)); o.name=n; o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.set_sharp_from_angle(angle=.55); EX.append(o); return o
def rot(o,e): o.data.transform(Matrix.Rotation(e[1],4,e[0])); return o
def centre(o): V=np.array([v.co for v in o.data.vertices]); c=(V.min(0)+V.max(0))/2; o.data.transform(Matrix.Translation(-Vector(c))); return o
sp1,sp2=spool('s1',PET),spool('s2',TP)
NB_=40; strip=lambda n,m:new(n,[(0,0,0)]*(NB_*4),[(i*4+a,i*4+(a+1)%4,i*4+4+(a+1)%4,i*4+4+a) for i in range(NB_-1) for a in range(4)]+[(0,1,2,3),((NB_-1)*4+3,(NB_-1)*4+2,(NB_-1)*4+1,(NB_-1)*4)],m)
st1,st2=strip('bar1',PET),strip('bar2',TP)
def bendstrip(o,k,L=.20,w=.045,h=.005,at=(0,0,0)):           # k: total angle in radians
    s=np.linspace(-L/2,L/2,NB_); th=k*s/L; R=L/k if abs(k)>1e-4 else None; x=R*np.sin(th) if R else s; z=R*(1-np.cos(th)) if R else 0*s
    V=[]
    for a,b,t in zip(x,z,th): nx,nz=-np.sin(t),np.cos(t); V+=[(at[0]+a+nx*d,at[1]+y,at[2]+b+nz*d) for y,d in ((-w/2,0),(w/2,0),(w/2,h),(-w/2,h))]
    for v,c in zip(o.data.vertices,V): v.co=c
    o.data.update()
bed=group(box('bed',.256,.256,.004,TB,(0,0,-.002)),box('base',.36,.38,.05,GR,(0,0,-.045)),box('pl',.022,.022,.34,GR,(-.185,.05,.12)),box('pr',.022,.022,.34,GR,(.185,.05,.12))); gan=group(box('gx',.39,.02,.024,GR,(0,.05,0))); noz=group(box('head',.030,.030,.034,PET,(0,0,.040)),cyl('tip',.007,.024,NZ,24,.0012,(0,0,.012)))
noz[1].data.transform(Matrix.Rotation(math.pi,4,'X')@Matrix.Translation((0,0,-.024)))
plank=centre(stl(S+'/v6/out3/stl/301_seat_splice.stl' if os.path.exists(S+'/v6/out3/stl/301_seat_splice.stl') else S+'/v6/r7/301_seat_splice.stl',PET2,'plank')); pad=stl(S+'/v6/r7/117_points.stl',PET2,'pad'); bmp=bmesh.new(); bmp.from_mesh(pad.data); bmesh.ops.delete(bmp,geom=[v for v in bmp.verts if v.co.y<0],context='VERTS'); bmp.to_mesh(pad.data); bmp.free(); GB=[b for b in json.load(open(S+'/v6/r7/bolts.json')) if b['g']=='G' and b['p'][1]>0][0]; PV_=np.array([v.co for v in pad.data.vertices]); HP,HN=np.array(GB['p'])/1000,np.array(GB['n'])
def flatten(o):                                              # thinnest direction up
    V=np.array([v.co for v in o.data.vertices]); w,E_=np.linalg.eigh(np.cov(V.T)); R=E_[:,::-1].T; R=R if np.linalg.det(R)>0 else np.diag([1,1,-1])@R; o.data.transform(Matrix(R.tolist()).to_4x4()); centre(o); V=np.array([v.co for v in o.data.vertices]); o.data.transform(Matrix.Translation((0,0,-V[:,2].min()))); return o
flatten(plank); flatten(pad)
X_=np.array([v.co for v in pad.data.vertices]); a_=PV_-PV_.mean(0); b_=X_-X_.mean(0); U_,_,Vt=np.linalg.svd(a_.T@b_); RT=U_@np.diag([1,1,np.sign(np.linalg.det(U_@Vt))])@Vt; HP=(HP-PV_.mean(0))@RT+X_.mean(0); HN=HN@RT; flip=HN[2]<0
if flip: pad.data.transform(Matrix.Rotation(math.pi,4,'X')); X_=X_*[1,-1,-1]; HP,HN=HP*[1,-1,-1],HN*[1,-1,-1]; dz=-X_[:,2].min(); pad.data.transform(Matrix.Translation((0,0,dz))); HP=HP+[0,0,dz]
SR=Vector(HN).to_track_quat('Z','Y').to_matrix(); Pz=np.array([v.co for v in plank.data.vertices])
cal=group(box('c1',.16,.012,.003,BOL,(.05,0,.0)),box('c2',.010,.050,.003,BOL,(-.019,-.028,0)),box('c3',.010,.050,.003,BOL,(.019,-.028,0)))
scr=group(cyl('sh',.00145,.012,BOL,20,c=(0,0,-.006)),cyl('hd',.00275,.0017,BOL,24,c=(0,0,.0008)))
shop={'strip':flatten(stl(S+'/v6/r7/401_strip.stl',MET,'shop1')),'plates':centre(stl(S+'/v6/r7/402_plates.stl',MET,'shop2'))}; bolts=[cyl(f'b{i}',.0035,.0025,BOL,24,c=(.016*(i%6)-.04,.016*(i//6)-.016,.0125)) for i in range(18)]+[cyl(f'bb{i}',.002,.012,BOL,16,c=(.016*(i%6)-.04,.016*(i//6)-.016,.006)) for i in range(18)]; cloth=group(new('cl1',[(x,y,.004*math.sin(x*55)) for x in np.linspace(-.07,.07,24) for y in (-.05,.05)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(23)],RD,True),new('cl2',[(x+.03,y-.035,.012+.004*math.sin(x*55)) for x in np.linspace(-.07,.07,24) for y in (-.05,.05)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(23)],WH,True))
cubes=[box(f'cube{i}',.06,.06,.025,m) for i,m in enumerate((G10,M('g15',(.28,.60,.22)),G20))]; hand=box('press',.10,.10,.012,GR); table=box('table',.62,1.62,.004,TB,(.205,0,-.004)); needle=group(cyl('n1',.0018,.06,BOL,16,.0002),box('n2',.016,.016,.04,GR,(0,0,-.05)))
for o in needle: o.data.transform(Matrix.Rotation(math.pi,4,'X')@Matrix.Translation((0,0,-.030)))
SEAM={k:np.array(v)/1000 for k,v in json.load(open(O+'seams.json')).items()}; ORDER=['skirt1R','skirt2R','skirt1L','skirt2L','ringR','ringL','levelR','uprightR','levelL','uprightL','hemR','hemL']
def ribbon(n,P,r=.0017,k=6):
    t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-12; a=np.cross(t,(.13,.21,.97)); a/=np.linalg.norm(a,axis=1)[:,None]+1e-12; b=np.cross(a,t); q=np.linspace(0,2*np.pi,k,endpoint=False); V=(P[:,None]+(np.cos(q)[None,:,None]*a[:,None]+np.sin(q)[None,:,None]*b[:,None])*r).reshape(-1,3); m=len(P); return new(n,V,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(m-1) for j in range(k)],YL)
seam={k:ribbon('seam '+k,SEAM[k]) for k in ORDER}; FULL={k:np.array([v.co for v in o.data.vertices]) for k,o in seam.items()}
BASE={o.name:o.matrix_world.copy() for v in G.values() for o in v}; co=bpy.data.objects.new('Съёмка',bpy.data.cameras.new('Съёмка')); sc.collection.objects.link(co); sc.camera=co; co.data.type='PERSP'; co.data.lens=50; co.data.clip_start=.01; LAB=[]
E=lambda t:(lambda t:t*t*(3-2*t))(min(max(t,0.),1.))
def show(**k):                                               # group name -> offset
    for n,l in G.items():
        for o in l: o.hide_render=n not in k; o.matrix_world=Matrix.Translation(Vector(k.get(n,(0,0,0))))@BASE[o.name]
    for o in EX: o.hide_render=True
    LAB.clear()
def put(l,at=(0,0,0),R=None):
    for o in (l if isinstance(l,list) else [l]): o.hide_render=False; o.matrix_world=Matrix.Translation(Vector(at))@(R.to_4x4() if R else Matrix.Identity(4))
def cam(d,g,r,up=(0,0,1)): d=Vector(d).normalized(); z=-d; x=Vector(up).cross(z).normalized(); y=z.cross(x); co.matrix_world=Matrix.Translation(Vector(g)-d*r)@Matrix((x,y,z)).transposed().to_4x4()
def label(p,t): bpy.context.view_layer.update(); q=world_to_camera_view(sc,co,Vector(p)); LAB.append([round(q.x*1280),round((1-q.y)*720),t])
orb=lambda a,e=-.42:(math.cos(a),math.sin(a),e); ALL=('tree','plate','cover','post','pad602','roll','cush','skirt','flap','skin','knee','redback','redroll','white','strap','button'); flat=lambda v:[setattr(o.data.shape_keys.key_blocks['flat'],'value',v) for k in ('skirt','flap') for o in G[k]]
def scene(n,t,T):
    u=t/T; flat(0.)
    if n in (1,13,14): show(**{k:(0,0,0) for k in ALL}); a={1:2.3+1.5*E(u),13:.75+.5*u,14:-2.2+4.4*E(u)}[n]; cam(orb(a,-.38),(.19,0,-.13),1.95); return
    if n==2:
        e=E((t-.6)/2.2); z=lambda k:(0,0,k*e); show(tree=z(-.16),plate=z(-.05),firm=z(.02),soft=z(.08),skirt=z(.26),flap=z(.26),skin=z(.26),white=z(.26),knee=z(.26),button=z(.26),cover=(.22*e,0,.10*e),redback=(.22*e,0,.10*e),roll=(.10*e,0,-.26*e),redroll=(.10*e,0,-.26*e),cush=z(-.30)); cam((.55,.80,-.30),(.25,0,.0),2.75)
        if t>2.6: [label(p,s) for p,s in (((.16,.16,-.12),'ленчик, PETG'),((.47,.0,.075),'губка, TPU'),((.05,.22,.14),'юбки и крылья, TPU'),((.64,.02,.24),'накладка луки, PETG'),((.30,.12,-.34),'подушки, TPU'))]
        return
    if n==3:
        show(); put(sp1,(-.19,.12,.10),Matrix.Rotation(.95,3,'Z')); put(sp2,(.19,.12,.10),Matrix.Rotation(-.95,3,'Z')); put(st1); put(st2); a=max(0,math.sin((u-.16)*2*math.pi/.16)) if .16<u<.40 else 0; b=0.
        if .42<u<.84: b=2.9*(.5-.5*math.cos((u-.42)*2*math.pi/.21))
        bendstrip(st1,.22*a,at=(-.19,-.10,.02)); bendstrip(st2,b,at=(.19,-.10,.02)); cam((0,.86,-.42),(0,0,.055),.92); label((-.19,-.13,-.035),'PETG: твёрдый, чуть пружинит'); label((.19,-.13,-.035),'TPU: гнётся, как резина'); return
    if n==4:
        show(); p=E(u/.27); h=Pz[:,2].max()
        if u<.30:
            zc=max(.0004,h*p); [setattr(v,'co',(c[0],c[1],min(c[2],zc))) for v,c in zip(plank.data.vertices,Pz)]; plank.data.update(); put(bed); put(plank); x=.030*math.sin(t*9); y=.012*math.sin(t*2.3); put(noz,(x,y,zc)); put(gan,(0,0,zc+.045)); put(sp1,(.06,.28,.15),Matrix.Rotation(.9,3,'Z')); cam((-.35,.80,-.46),(0,.02,.045),.80); label((0,-.075,0),'планка 301, PETG'); return
        if u<.48:
            [setattr(v,'co',c) for v,c in zip(plank.data.vertices,Pz)]; plank.data.update(); k=E((u-.31)/.07); put(plank,(0,0,0),Matrix.Rotation(math.pi/2,3,'Z')); gap=.0285-.0145*0; put(cal[0],(0,.050,.006)); put(cal[1],(-.022*(1-k),.050,.006)); put(cal[2],(.022*(1-k),.050,.006)); cam((.10,.55,-.83),(.025,.012,0),.40); label((.02,-.052,0),'ширина 28 мм') if k>.9 else None; return
        if u<.62: k=E((u-.50)/.07); put(pad,(0,0,0)); put(scr,HP+HN*(.035*(1-k)-.0035),SR); cam((-.35,.70,-.62),(0,0,.008),.26); label((0,-.050,0),'накладка 117, винт M3'); return
        put(bed); put(sp2,(.06,.28,.15),Matrix.Rotation(.9,3,'Z')); w=E((u-.62)/.36); q=.21*w; put(sheetp,(0,0,0)); clipy(sheetp,-.105+q); put(noz,(.09*math.sin(t*8),-.105+q,.0024)); put(gan,(0,0,.047)); cam((-.35,.80,-.50),(0,.02,.045),.80); label((0,-.15,0),'TPU: медленно, с внешней катушки'); return
    if n==5:
        show(); it=[(shop['strip'],(-.37,.02,.0),'полоса стальная 20×4 мм'),(shop['plates'],(-.05,0,.05),'2 пластины 180×40×2 мм'),(bolts,(.22,-.02,0),'винты и гайки M3–M5'),(cloth,(.47,0,.02),'светоотражающая ткань')]
        for k,(o,at,s) in enumerate(it):
            f=E((u-(.06,.24,.44,.66)[k])/.06)
            if f>0: put(o,(at[0],at[1],at[2]+.14*(1-f)),Matrix.Rotation(.5*math.sin(t*.7+k),3,'Z')); cam((0,.80,-.60),(.05,0,.0),1.62); label((at[0],-.17,-.02),s) if f>.9 else None
        cam((0,.80,-.60),(.05,0,.0),1.62); return
    if n==10:
        if u>.74:
            show(); k=(u-.74)/.26
            for j,c in enumerate(cubes): s=.5-.5*math.cos(max(0,min(1,(k*3.4-j)))*2*math.pi); z=1-(.55,.36,.22)[j]*s; c.hide_render=False; c.matrix_world=Matrix.Translation((.10*(j-1),0,.0125*z))@Matrix.Diagonal((1+.10*s,1+.10*s,z,1)); 
            j=min(2,int(k*3.4)); s=.5-.5*math.cos(max(0,min(1,(k*3.4-j)))*2*math.pi); put(hand,(.10*(j-1),0,.025*(1-(.55,.36,.22)[j]*s)+.0065)); cam((0,.80,-.55),(0,0,.01),.52); [label((.10*(q-1),-.05,-.004),s_) for q,s_ in enumerate(('10 %, мягкая','15 %','20 %, плотная'))]; return
        d=lambda a,b=.10,h=.30:(0,0,h*(1-E((u-a)/b))); k=dict(tree=(0,0,0))
        for nme,a in (('plate',.07),('firm',.25),('soft',.38),('skin',.54)):
            if u>a: k[nme]=d(a)
        show(**k); cam((.50,.80,-.52),(.21,0,.05),1.15); lb='пластина, PETG' if u<.25 else 'губка плотная 20 %, TPU' if u<.38 else 'губка мягкая 10 %, TPU' if u<.54 else 'кожа с сотами, TPU'; label((.40,.16,.02),lb) if u>.10 else None; return
    if n==11:
        show(skirt=(0,0,0),flap=(0,0,0)); e=E((u-.16)/.22); flat(1-e); put(table) if e<.02 else None; a=E((u-.16)/.22); mix=lambda p,q:[x+(y-x)*a for x,y in zip(p,q)]; w=E((u-.40)/.5)*.9; cam(mix((.10,0,-1),orb(.95+w,-.50)),mix((.205,0,0),(.19,0,-.10)),2.32+(1.75-2.32)*a,up=mix((1,0,.15),(0,0,1)))
        if u<.15: [label((c[0],c[1],0),s_) for c,s_ in (((.42,0),'юбки'),((-.09,.62),'крыло левое' if False else 'крыло'),((-.09,-.62),'крыло'))]
        if u>.38:
            for o in G['skin']: o.hide_render=False
        L=len(ORDER); q=(u-.42)/.34*L
        for j,k in enumerate(ORDER):
            f=min(max(q-j,0),1); o=seam[k]
            if f<=0: continue
            o.hide_render=False; m=len(SEAM[k]); i=max(1,int(f*(m-1))); V=FULL[k].reshape(m,-1,3).copy(); V[i:]=V[i].mean(0); o.data.vertices.foreach_set('co',V.reshape(-1)); o.data.update()
            if f<1: put(needle,SEAM[k][i]+np.array([0,0,.006*abs(math.sin(t*22))]))
        for nme,a0 in (('white',.80),('knee',.86)):
            if u>a0: [(setattr(o,'hide_render',False),setattr(o,'matrix_world',Matrix.Translation(Vector(((-.16 if nme=='white' else 0)*(1-E((u-a0)/.08)),math.copysign(.14,sum(v.co.y for v in o.data.vertices))*(1-E((u-a0)/.08)),0)))@BASE[o.name])) for o in G[nme]]
        return
    if n==12:
        f=lambda a,b=.13:E((u-a)/b); k=dict(tree=(0,0,0),plate=(0,0,0),firm=(0,0,0),soft=(0,0,0),post=(0,0,0)); z=(0,0,.36*(1-f(.04,.22)))
        for nme in ('skirt','flap','skin','white','knee','button','strap'): k[nme]=z
        if u>.28: k['pad602']=(0,0,0)
        if u>.34: q=(.34*(1-f(.34,.16)),0,.06*(1-f(.34,.16))); k['cover']=q; k['redback']=q
        if u>.52: q=(.0,0,-.34*(1-f(.52,.14))); k['cush']=q
        if u>.64: q=(.22*(1-f(.64,.12)),0,-.10*(1-f(.64,.12))); k['roll']=q; k['redroll']=q
        show(**k); a=.80+(-1.25)*f(.30,.14)+5.2*f(.78,.22)*.6; cam(orb(a if u<.78 else -.45+4.2*f(.78,.22),-.40),(.19,0,-.08),2.15)
        s=None if u<.06 else 'чехол с крыльями, TPU' if u<.30 else 'накладка луки на двух стойках, PETG' if u<.52 else 'подушки, TPU' if u<.64 else 'валики, TPU' if u<.78 else None
        if s: label({'ч':(.0,.22,.05),'н':(.52,.0,.20),'п':(.20,.16,-.30),'в':(.50,.12,-.06)}[s[0]],s)
        return
# a hole of the pad for the screw, the sheet that is printed
sheetp=centre(stl(S+'/fut/p5/512_yubka_R.stl',TP,'sheet')); VS=np.array([v.co for v in sheetp.data.vertices]); sheetp.data.transform(Matrix.Translation((0,0,-VS[:,2].min()))); VS=np.array([v.co for v in sheetp.data.vertices])
bs=bmesh.new(); bs.from_mesh(sheetp.data); bmesh.ops.triangulate(bs,faces=bs.faces)
for _ in range(7):
    lg=[e for e in bs.edges if e.calc_length()>.006]
    if not lg: break
    bmesh.ops.subdivide_edges(bs,edges=lg,cuts=1); bmesh.ops.triangulate(bs,faces=bs.faces)
bs.to_mesh(sheetp.data); bs.free(); VS=np.array([v.co for v in sheetp.data.vertices]); FC=np.array([[v for v in p.vertices] for p in sheetp.data.polygons])
def clipy(o,y): W=VS.copy(); W[:,1]=np.minimum(W[:,1],y); o.data.vertices.foreach_set('co',W.reshape(-1)); o.data.update()
NEW=(1,2,3,4,5,10,11,12,13,14); TL=[(n,f/FPS) for n in NEW for f in range(int(SC[n]['T']*FPS))]
if '-' in MODE: a,m=[int(x) for x in MODE.split('-')]; W_=[f for f in range(len(TL)) if f%m==a]; out='raw'
else:
    W_=[]; out='probe'
    for n in NEW: f=[i for i,x in enumerate(TL) if x[0]==n]; W_+=[f[int(len(f)*q)] for q in {1:(.5,),2:(.6,),3:(.28,.52),4:(.2,.5,.7,.92),5:(.9,),10:(.2,.45,.7,.85),11:(.08,.28,.6,.95),12:(.12,.42,.6,.95),13:(.5,),14:(.5,)}[n]]
os.makedirs(O+out,exist_ok=True); LB={}
for f in W_: n,t=TL[f]; scene(n,t,SC[n]['T']); LB[f]=[list(x) for x in LAB]; sc.render.filepath=f'{O}{out}/{f:05d}.png'; bpy.ops.render.render(write_still=True)
json.dump(dict(tl=TL,labels=LB),open(f'{O}new_{MODE}.json','w'),ensure_ascii=False); print('#frames',MODE,len(W_),'of',len(TL))
