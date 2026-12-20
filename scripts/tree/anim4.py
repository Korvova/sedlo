# blender -b: assembly film + "what can be adjusted"; stills and thumbnails. args: scratch, mode (stills | a-b | list of frames)
import bpy, bmesh, sys, json, math, os
from mathutils import Vector, Matrix
A=sys.argv[sys.argv.index('--')+1:]; S,MODE=A[0],A[1]; D=S+'/v6/r6/'; O=S+'/media3/'; ST=json.load(open(O+'steps.json',encoding='utf-8')); FT=json.load(open(O+'features.json',encoding='utf-8')); B=json.load(open(D+'bolts.json')); CA=json.load(open(D+'cantle.json')); FPS=24; NS=len(ST)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_cavity=True; sh.cavity_type='BOTH'; sh.show_object_outline=True; sh.object_outline_color=(.10,.12,.15); sc.display.render_aa='8'; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'; i=sc.render.image_settings; i.file_format='PNG'; i.color_mode='RGBA'; i.compression=30
def mat(n,c): m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.roughness=.6; return m
PL=mat('dark',(.24,.31,.41)); P2=mat('light',(.46,.56,.68)); SH=mat('shop',(.95,.42,.07)); BO=mat('bolt',(.62,.63,.65)); CUT=mat('cut',(.80,.16,.12)); HI=mat('accent',(.20,.55,.50)); LIGHT={'107_mid','281_inserts','594_cantle_sides','117_points','301_seat_splice','302_spacers_top','303_spacers_bottom'}; SHOP={'401_strip','402_plates','403_angles','404_backing'}; obs=[]
def obj(n,me,m): me.materials.clear(); me.materials.append(m); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
def stl(p): bpy.ops.wm.stl_import(filepath=p); o=bpy.context.object; me=o.data; me.transform(Matrix.Scale(.001,4)); bpy.data.objects.remove(o); return me
def half(me,g):
    b=bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b,geom=[v for v in b.verts if v.co.y*g<0],context='VERTS'); m=bpy.data.meshes.new(me.name+str(g)); b.to_mesh(m); b.free(); return m
def fin(o): o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(32)); return o
AX=Vector(CA['axis']).normalized(); PV={g:Vector(p)/1000 for g,p in zip((1,-1),CA['pivot'])}; X0,XR=.2758,.3909; SM=lambda t:(lambda t:t*t*(3-2*t))(min(max(t,0),1))
def turn(g,deg): return Matrix.Translation(PV[g])@Matrix.Rotation(math.radians(-g*deg),4,AX)@Matrix.Translation(-PV[g])
def flex(o):                                                  # shape key: rear wings follow the cantle sides, 10 degrees at the rear edge
    o.shape_key_add(name='b'); k=o.shape_key_add(name='flex')
    for v in o.data.vertices:
        c=v.co; g=1 if c.y>0 else -1
        if abs(c.y)>.0433 and c.x>X0: k.data[v.index].co=turn(g,5*SM((c.x-X0)/(XR-X0)))@c
    k.slider_min=-1; k.value=0; return k
for k,s in enumerate(ST):
    s['T']=max([d for _,_,d in s['p']]+[0])+1.3
    for n,off,dl in s['p']:
        m=SH if n in SHOP else P2 if n in LIGHT else PL; me=stl(D+n+'.stl'); pair=isinstance(off[1],str)
        for g,q in (((1,half(me,1)),(-1,half(me,-1))) if pair else ((0,me),)): obs.append(dict(o=fin(obj(n+('' if not g else '_R' if g>0 else '_L'),q,m)),k=k,n=n,d=dl,off=Vector((off[0],float(off[1])*(g or 1),off[2]))/1000,bolt=False,g=g))
DM={'M3':(1.45,2.75,1.7,3.1,2.4),'M4':(1.95,3.5,2.1,3.95,3.2),'M5':(2.45,4.5,2.6,4.5,4.0)}
def cyl(bm,r,h,z,seg): bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r/1000,radius2=r/1000,depth=h/1000,matrix=Matrix.Translation((0,0,(z+h/2)/1000)))
for i_,b in enumerate(B):
    sr,hr,hh,nr,nh=DM[b['m']]; n=Vector(b['n']); R=n.to_track_quat('Z','Y').to_matrix().to_4x4(); k=next(j for j,s in enumerate(ST) if b['g'] in s['b'])
    for part in ('screw','nut'):
        bm=bmesh.new()
        if part=='screw': cyl(bm,hr,hh,0,28); cyl(bm,sr,b['l'],-b['l'],16)
        else: cyl(bm,nr,nh,-b['nut']-nh,6)
        me=bpy.data.meshes.new(part); bm.to_mesh(me); bm.free(); me.transform(Matrix.Translation(Vector(b['p'])/1000)@R); obs.append(dict(o=obj(f'{part}_{i_}',me,BO),k=k,n=part,d=0,off=n*(.055 if part=='screw' else -.04),bolt=True,grp=b['g'],y=b['p'][1],g=(1 if b['p'][1]>0 else -1) if b['g']=='H' and abs(b['p'][1])>42 else 0))
SEAT={'103_seat_L','103_seat_R','301_seat_splice','281_inserts'}; KEYS=[]; CANT={'595_cantle_body','594_cantle_sides','596_cantle_cover'}
for q in obs:
    if q['n'] in ('103_seat_L','103_seat_R','281_inserts'): KEYS.append(flex(q['o']))
ALT={}                                                        # other seat lengths
if MODE!='stills':
    for z,dx in (('170',-.0127),('180',.0127),('185',.0254)):
        ALT[z]=(dx,[fin(obj(n+z,stl(f'{S}/v6/b3_s{z}/{n}.stl'),HI if n=='103_seat' else P2)) for n in ('103_seat','281_inserts','301_seat_splice')])
    YC=.1727; TIP=[]                                          # wings sawn at the third mark
    for q in list(obs):
        if q['n'] in ('105_head_L','105_head_R','117_points'):
            for side,keep in (('tip',False),('rest',True)):
                b=bmesh.new(); b.from_mesh(q['o'].data); g=1 if sum(v.co.y for v in b.verts)>0 else -1; bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(0,g*YC,0),plane_no=(0,g,0),clear_outer=keep,clear_inner=not keep); e=[x for x in b.edges if x.is_boundary]
                if e: bmesh.ops.holes_fill(b,edges=e,sides=0)
                me=bpy.data.meshes.new(side); b.to_mesh(me); b.free(); TIP.append((side,g,fin(obj(q['o'].name+side,me,CUT if side=='tip' else q['o'].data.materials[0]))))
cd=bpy.data.cameras.new('c'); cd.lens=50; co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; E=SM; STAGE=Vector((.115,0,.02))
def cam(d,g,r): d=Vector(d).normalized(); co.matrix_world=Matrix.Translation(Vector(g)-d*r)@d.to_track_quat('-Z','Y').to_matrix().to_4x4()
def extras(alt=None,trim=None):
    for z,(dx,l) in ALT.items():
        for o in l: o.hide_render=z!=alt
    for side,g,o in (TIP if MODE!='stills' else []): o.hide_render=trim is None; o.location=(0,g*.045*trim,-.04*trim) if side=='tip' and trim else (0,0,0)
def pose(k,t,fr=None):
    extras()
    for K in KEYS: K.value=0
    for q in obs:
        o=q['o']; vis=q['k']<k or (q['k']==k and (fr is not None or t>=(ST[k]['T']-.15 if q['bolt'] else q['d']))); o.hide_render=not vis; v=Vector((0,0,0))
        if q['k']==k: v=q['off']*((.75 if q['bolt'] else .6) if fr is not None else 1-E((t-ST[k]['T'])/1.1 if q['bolt'] else (t-q['d'])/1.2))
        if q['n'] in SEAT: v=v+STAGE*(1 if k<=3 else (.55 if fr is not None else 1-E(t/1.2)) if k==4 else 0)
        o.matrix_world=Matrix.Translation(v)
def sides(deg):
    for K in KEYS: K.value=deg/5
    for q in obs:
        if q['g'] and (q['n']=='594_cantle_sides' or q['bolt']): q['o'].matrix_world=turn(q['g'],deg)
SEQ=[('175',0),('170',-.0127),('175',0),('180',.0127),('185',.0254),('175',0)]
def feature(f,t):                                             # returns camera
    pose(NS,0); n=f['id']
    if n=='size':
        j=min(int(t/1.5),5); u=E((t-j*1.5)/.45); z,dx=SEQ[j]; d0=SEQ[max(j-1,0)][1]; d=d0+(dx-d0)*u; z1=z; z=SEQ[j-1][0] if j and u<1 and d0<dx else z; extras(alt=None if z=='175' else z)   # while the cantle travels the shorter seat is shown, so nothing passes through
        for q in obs:
            if q['n'] in SEAT: q['o'].hide_render=z!='175'
            if q['n'] in CANT or (q['bolt'] and q['grp'] in 'HIJ'): q['o'].matrix_world=Matrix.Translation((d,0,0))
        return (.42,.62,-.62),(.24,0,.04),1.12,z1
    if n=='curve':
        off=E(t/1.2)-E((t-8.4)/1.2); deg=5*(E((t-1.6)/1.3)-2*E((t-3.6)/2.0)+E((t-6.4)/1.3)); sides(deg)
        for q in obs:
            if q['n']=='596_cantle_cover' or (q['bolt'] and q['grp']=='J'): q['o'].matrix_world=Matrix.Translation(Vector((-.06,0,.30))*off)
        return (.80,.10,-.34),(.385,0,.075),.62,round(deg*1.4,1)
    if n=='trim':
        u=E((t-1.6)/1.6)
        if t>.8:
            extras(trim=u)
            for q in obs:
                if q['n'] in ('105_head_L','105_head_R','117_points'): q['o'].hide_render=True
        return (.70,.40,-.42),(.03,0,-.02),.95,None
    u=t/f['sec']; w=math.atan2(.40,.70)+2*math.pi*E(u); return (.84*math.cos(w),.84*math.sin(w),-.50),(.215,0,.04),1.08,None
def shot(p,w,h): sc.render.resolution_x,sc.render.resolution_y=w,h; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
TL=[]
for k,s in enumerate(ST): TL+=[(k,f/FPS) for f in range(int(FPS*(s['T']+(1.2 if s['b'] else 0)+1.3)))]
for j,f in enumerate(FT): TL+=[(NS+j,x/FPS) for x in range(int(FPS*f['sec']))]
if MODE=='stills':
    os.makedirs(O+'stills',exist_ok=True)
    for k,s in enumerate(ST): pose(k,0,1); cam(s['d'],s['g'],s['r']*1.12); shot(f'{O}stills/step{k+1}.png',1500,980)
    pose(NS,0)
    for n,d in (('final',(.62,.52,-.5)),('final_back',(-.6,.6,-.5)),('final_under',(.35,.55,.75))): cam(d,(.215,0,.04),.98); shot(f'{O}stills/{n}.png',1600,1050)
    for q in obs:
        if q['n']=='596_cantle_cover' or (q['bolt'] and q['grp']=='J'): q['o'].hide_render=True
    for a in (-5,0,5): sides(a); cam((.93,0,-.35),(.385,0,.07),.62); shot(f'{O}stills/curve{a+5}.png',1300,800)
    pose(NS,0); seen=set()
    for q in obs:
        if q['bolt'] or q['n'] in seen: continue
        seen.add(q['n'])
        for r in obs: r['o'].hide_render=r['n']!=q['n']
        pts=[v.co for r in obs if r['n']==q['n'] for v in r['o'].data.vertices]; lo=Vector([min(p[a] for p in pts) for a in range(3)]); hi=Vector([max(p[a] for p in pts) for a in range(3)]); cam((.55,.5,-.6),(lo+hi)/2,max((hi-lo).length*1.55,.1)); shot(f"{O}stills/part_{q['n']}.png",700,520)
    print('#stills',len(os.listdir(O+'stills')))
else:
    if '-' in MODE: a,m=[int(x) for x in MODE.split('-')]; W=[f for f in range(len(TL)) if f%m==a]; out='raw'
    elif MODE=='probe':                                       # a few telling moments of every scene
        W=[]; out='probe'
        for k in range(NS+len(FT)):
            f=[i for i,x in enumerate(TL) if x[0]==k]; W+=[f[int(len(f)*q)] for q in ((.28,.97) if k<NS else (.1,.3,.5,.62,.8) if FT[k-NS]['id']!='final' else (.5,))]
    else: W=[int(x) for x in MODE.split(',')]; out='probe'
    os.makedirs(O+out,exist_ok=True); tags={}
    for f in range(len(TL)):
        k,t=TL[f]
        if f not in W: continue
        if k<NS:
            s=ST[k]; pv=ST[k-1] if k else s; e=E(t/.9); mix=lambda x,y:[p+(r-p)*e for p,r in zip(x,y)]; pose(k,t); cam(mix(Vector(pv['d']).normalized(),Vector(s['d']).normalized()),mix(pv['g'],s['g']),pv['r']+(s['r']-pv['r'])*e)
        else: d,g,r,tag=feature(FT[k-NS],t); cam(d,g,r); tags[f]=tag
        shot(f'{O}{out}/{f:04d}.png',1280,720)
    json.dump(dict(tl=TL,tags=tags),open(O+f'timeline_{MODE.replace(",","_")[:20]}.json','w')); print('#frames',MODE[:12],len(W),'of',len(TL))
