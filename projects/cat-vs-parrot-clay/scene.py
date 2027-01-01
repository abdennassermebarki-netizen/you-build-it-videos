import bpy,math,random,sys
from mathutils import Vector as V,Euler,Matrix,Quaternion
args=sys.argv[sys.argv.index("--")+1:]; OUT=args[0]; W=int(args[1]); SPP=int(args[2]); POSES=[int(x) for x in args[3].split(",")]; TH=int(args[4])
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection; random.seed(4); FPS=12
BOIL=[]
def srgb(h): return tuple(((int(h[i:i+2],16)/255)+.055)**2.4/1.055**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(1,3,5))+(1,)
def clay(name,c,patches=(),rough=.5,bump=.35,sss=0,scale=1,plain=False):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n["Principled BSDF"];b.inputs["Roughness"].default_value=rough
    if plain: b.inputs["Base Color"].default_value=srgb(c);b.inputs["Coat Weight"].default_value=.6;b.inputs["Roughness"].default_value=.18;return m
    b.inputs["Subsurface Weight"].default_value=sss;b.inputs["Subsurface Radius"].default_value=(.12,.06,.03);b.inputs["Subsurface Scale"].default_value=.25;b.inputs["Coat Weight"].default_value=.12;b.inputs["Coat Roughness"].default_value=.35
    tc=n.new("ShaderNodeTexCoord");mp=n.new("ShaderNodeMapping");l.new(tc.outputs["Object"],mp.inputs[0]);BOIL.append(mp)
    def noise(s,d=3):
        q=n.new("ShaderNodeTexNoise");q.inputs["Scale"].default_value=s*scale;q.inputs["Detail"].default_value=d;l.new(mp.outputs[0],q.inputs["Vector"]);return q
    # colour: slightly uneven, kneaded clay
    rgb=n.new("ShaderNodeRGB");rgb.outputs[0].default_value=srgb(c);cur=rgb.outputs[0];edge=noise(5)
    for ctr,rad,pc in patches:
        d=n.new("ShaderNodeVectorMath");d.operation="DISTANCE";l.new(tc.outputs["Object"],d.inputs[0]);d.inputs[1].default_value=ctr
        a=n.new("ShaderNodeMath");a.operation="MULTIPLY_ADD";l.new(edge.outputs["Fac"],a.inputs[0]);a.inputs[1].default_value=.16*rad;l.new(d.outputs["Value"],a.inputs[2])
        s=n.new("ShaderNodeMapRange");s.inputs["From Min"].default_value=rad*1.06;s.inputs["From Max"].default_value=rad*1.1;s.inputs["To Min"].default_value=1;s.inputs["To Max"].default_value=0;l.new(a.outputs[0],s.inputs["Value"])
        x=n.new("ShaderNodeMix");x.data_type="RGBA";l.new(s.outputs[0],x.inputs["Factor"]);l.new(cur,x.inputs[6]);x.inputs[7].default_value=srgb(pc);cur=x.outputs[2]
    v=noise(2.2,4);h=n.new("ShaderNodeHueSaturation");r=n.new("ShaderNodeMapRange");r.inputs["To Min"].default_value=.82;r.inputs["To Max"].default_value=1.16;l.new(v.outputs["Fac"],r.inputs["Value"]);l.new(r.outputs[0],h.inputs["Value"]);l.new(cur,h.inputs["Color"]);l.new(h.outputs[0],b.inputs["Base Color"])
    # fingerprints: fine curved ridges that only show in some places + thumb dents
    w=n.new("ShaderNodeTexWave");w.wave_type="RINGS";w.inputs["Scale"].default_value=9*scale;w.inputs["Distortion"].default_value=5;w.inputs["Detail"].default_value=1;w.inputs["Detail Scale"].default_value=.7;l.new(mp.outputs[0],w.inputs["Vector"])
    k=noise(2.6,1);kr=n.new("ShaderNodeMapRange");kr.inputs["From Min"].default_value=.52;kr.inputs["From Max"].default_value=.64;l.new(k.outputs["Fac"],kr.inputs["Value"]);mu=n.new("ShaderNodeMath");mu.operation="MULTIPLY";l.new(w.outputs["Fac"],mu.inputs[0]);l.new(kr.outputs[0],mu.inputs[1])
    dent=noise(3.4,2);b1=n.new("ShaderNodeBump");b1.inputs["Strength"].default_value=bump;b1.inputs["Distance"].default_value=.16;l.new(dent.outputs["Fac"],b1.inputs["Height"])
    b2=n.new("ShaderNodeBump");b2.inputs["Strength"].default_value=bump*.75;b2.inputs["Distance"].default_value=.012;l.new(mu.outputs[0],b2.inputs["Height"]);l.new(b1.outputs[0],b2.inputs["Normal"])
    gr=noise(38,2);b3=n.new("ShaderNodeBump");b3.inputs["Strength"].default_value=bump*.35;b3.inputs["Distance"].default_value=.012;l.new(gr.outputs["Fac"],b3.inputs["Height"]);l.new(b2.outputs[0],b3.inputs["Normal"]);l.new(b3.outputs[0],b.inputs["Normal"])
    return m
def add(o,parent=None):
    if o.name not in col.objects: col.objects.link(o)
    if parent:o.parent=parent
    return o
def empty(loc=(0,0,0),parent=None): o=bpy.data.objects.new("e",None);o.location=loc;return add(o,parent)
def finish(o,mat):
    o.data.materials.clear();o.data.materials.append(mat)
    for p in o.data.polygons:p.use_smooth=True
    return o
def ball(r,loc,mat,parent=None,rot=(0,0,0),seg=36):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=1);o=bpy.context.object;o.data.transform(Matrix.Diagonal((*((r,)*3 if isinstance(r,(int,float)) else r),1)));o.location=loc;o.rotation_euler=rot;
    if parent:o.parent=parent
    return finish(o,mat)
def fuse(parts,mat,parent=None,vox=.035,lump=.03):  # pieces kneaded together into one lump. part: (radii,loc,rot) or ("cap",a,b,ra,rb)
    obs=[]
    for p in parts:
        if p[0]=="cap":
            a,b=V(p[1]),V(p[2]);n=max(2,int((b-a).length/.07))
            for i in range(n+1):
                k=i/n;obs.append(ball(p[3]+(p[4]-p[3])*k,a.lerp(b,k),mat,seg=16))
        else: obs.append(ball(p[0],p[1],mat,rot=p[2] if len(p)>2 else (0,0,0),seg=28))
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();o=bpy.context.object;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    m=o.modifiers.new("r","REMESH");m.mode="VOXEL";m.voxel_size=vox;s=o.modifiers.new("s","SMOOTH");s.factor=.5;s.iterations=7
    t=bpy.data.textures.new("t","CLOUDS");t.noise_scale=.34;d=o.modifiers.new("d","DISPLACE");d.texture=t;d.strength=lump;d.mid_level=.5;d.texture_coords="LOCAL"
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me;finish(o,mat)
    if parent:o.parent=parent
    return o
def cone_ear(base,tip,w,th,mat,parent):  # soft pinched ear
    a,b=V(base),V(tip);return fuse([((w*(1-i/8)**.75+.02,th*(1-i/9)+.015,w*.55*(1-i/9)+.02),a.lerp(b,i/8)) for i in range(9)],mat,parent,vox=.02,lump=.012)
class Limb: # stretchy clay limb between two points
    def __init__(s,ra,rb,mat,parent=None): s.o=fuse([("cap",(0,0,0),(0,0,1),ra,rb)],mat,parent,vox=.03,lump=.02)
    def set(s,a,b): a,b=V(a),V(b);d=b-a;s.o.location=a;s.o.rotation_mode="QUATERNION";s.o.rotation_quaternion=V((0,0,1)).rotation_difference(d);s.o.scale=(1,1,max(.05,d.length))
def line(pts,r,mat,parent):
    c=bpy.data.curves.new("c","CURVE");c.dimensions="3D";c.bevel_depth=r;c.bevel_resolution=4;c.use_fill_caps=True;s=c.splines.new("NURBS");s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts):p.co=(*q,1)
    s.use_endpoint_u=True;s.order_u=3;o=bpy.data.objects.new("l",c);c.materials.append(mat);return add(o,parent)

mBlack=clay("blk","#1b1416",plain=True);mWhite=clay("eye","#fffaf0",plain=True);mBrown=clay("iris","#6b3514",plain=True);mYel=clay("yel","#ffc81e",plain=True);mPink=clay("pink","#ee9a98");mMouth=clay("mouth","#5b1420")
KW,KD="#f7f1e6","#28242a"
mKHead=clay("kh",KW,[((-.2,-.06,.4),.33,KD),((.2,-.06,.4),.33,KD)],scale=1.7,bump=.3);mKBody=clay("kb",KW,[((.1,.42,.35),.24,KD)],scale=1.7,bump=.3);mKW=clay("kw",KW,scale=1.7,bump=.3);mKD=clay("kd",KD,scale=1.7,bump=.3)
GR="#2f8a3e";mG=clay("g",GR,scale=1.6);mG2=clay("g2","#1f6b34",scale=1.6);mG3=clay("g3","#56a63f",scale=1.6);mPB=clay("pb",GR,[((0,-.42,.55),.47,"#f4cf2e")],scale=1.6);mY=clay("y","#f4cf2e",scale=1.6);mPH=clay("ph","#f5c832",[((0,-.1,.27),.3,"#ee7423")],scale=1.8);mO=clay("o","#ee7423",scale=1.8);mBeak=clay("bk","#8a5a45",scale=2);mFoot=clay("ft","#77706c",scale=2)
def slab(sz,loc,mat,bev=.06):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.data.transform(Matrix.Diagonal((*sz,1)));m=o.modifiers.new("b","BEVEL");m.width=bev;m.segments=5;return finish(o,mat)
def tuft(mat,parent,p,d,s,wid=.42): # pinched lock of clay fur
    o=fuse([((s*wid*(1-i/7)**.7+.012,s*.2*(1-i/8)+.012,s*.2),V((0,0,i/6*s))) for i in range(7)],mat,parent,vox=.03,lump=.015);o.location=p;o.rotation_mode="QUATERNION";o.rotation_quaternion=V(d).to_track_quat("Z","Y");return o
def eye(parent,x,y,z,r,iris,ir,pup):
    e=empty((x,y,z),parent);ball(r,(0,0,0),mWhite if iris is mBrown else iris,e);g=empty((0,0,0),e)
    if iris is mBrown: ball((ir,ir*.45,ir),(0,-r*.84,0),mBrown,g)
    p=ball((pup[0],r*.2,pup[1]),(0,-r*.84,0),mBlack,g);ball(r*.17,(-r*.28,-r*1.02,r*.34),mWhite,e);return e,g,p
def lid(parent,x,y,z,r,mat): # clay eyelid: half shell
    o=ball(r*1.13,(x,y,z),mat,parent,seg=28);import bmesh;b=bmesh.new();b.from_mesh(o.data);bmesh.ops.delete(b,geom=[v for v in b.verts if v.co.z<-.001],context="VERTS");b.to_mesh(o.data);b.free();m=o.modifiers.new("t","SOLIDIFY");m.thickness=.025;return o

# ---------- set: the same kitchen corner
fw=[clay("w%d"%i,c,bump=.4,scale=.8) for i,c in enumerate(("#b98a55","#a87947","#c4965f"))]
for r_ in range(9):
    for q_ in range(4): slab((3.55,.86,.3),(-5.4+q_*3.6+(r_%3)*1.2-1,-4.4+r_*.88,-.15),fw[(r_*2+q_)%3],.035)
wl=clay("wall","#e9e4da",bump=.45,scale=.5);tr=clay("trim","#f8f5ee",bump=.3,scale=.7);slab((14,.4,9),(0,3.2,4),wl);slab((.4,8,9),(-3.1,0,4),wl);slab((14,.16,.42),(0,2.95,.21),tr)
tl=clay("tile","#b5ab84",bump=.35);tp=clay("petal","#e6dfc2",bump=.3);slab((1.5,.22,7),(-2.1,2.7,4.1),tl)
for a_ in range(9):
    for b_ in range(3):
        for k_ in range(4):
            an=math.pi/4+k_*math.pi/2;ball((.085,.04,.25),(-2.55+b_*.62+math.cos(an)*.2,2.57,.95+a_*.62+math.sin(an)*.2),tp,rot=(0,math.pi/2-an,0),seg=14)
slab((.2,.3,8),(1.62,2.8,4),tr);slab((3,.1,8),(3.2,2.95,4),clay("dark","#2b2a30",bump=.3))
def dish(x,y,z,r,h,m):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=.06,location=(x,y,z+h));finish(bpy.context.object,m)
    bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=r*1.18,radius2=r,depth=h,location=(x,y,z+h/2));finish(bpy.context.object,m)
mBowl=clay("bowl","#6c747c",bump=.3);dish(-.28,.55,0,.5,.34,mBowl);mK=[clay("k%d"%i,c,scale=3) for i,c in enumerate(("#6b3d20","#7d4a28"))]
for i in range(46):
    a=random.random()*6.283;q=math.sqrt(random.random())*.42;ball((.075,.07,.05),(-.28+math.cos(a)*q,.55+math.sin(a)*q,.36+.1*(1-q/.42)+random.random()*.03),mK[i%2],rot=(random.random(),random.random(),a),seg=12)
slab((.95,.8,.2),(.82,1.15,.1),fw[2],.04);dish(.82,1.1,.2,.27,.14,clay("steel","#aeb3b6",bump=.25));ball((.25,.25,.03),(.82,1.1,.33),clay("water","#b9dbe6",plain=True))
# ---------- kitten (local space: feet at z=0, faces -Y)
kit=empty((1.0,-.55,0));kb=empty((0,0,0),kit)
fuse([((.3,.27,.34),(0,.06,.36)),((.25,.23,.3),(0,-.02,.66))],mKBody,kb,vox=.022,lump=.025)
for s in(-1,1): fuse([((.15,.19,.17),(s*.19,.02,.2)),((.11,.19,.085),(s*.2,-.16,.085))],mKW,kb,vox=.02,lump=.015)
ktail=[Limb(.085,.075,mKD,kb),Limb(.075,.08,mKD,kb),Limb(.08,.05,mKW,kb)]
kh=empty((0,-.06,1.2),kb);fuse([((.43,.38,.36),(0,0,0)),((.2,.16,.14),(-.1,-.27,-.11)),((.2,.16,.14),(.1,-.27,-.11))],mKHead,kh,vox=.022,lump=.02)
KEAR=[]
for s,m in((-1,mKD),(1,mKD)):
    p=empty((s*.25,.02,.24),kh);cone_ear((0,0,0),(s*.1,0,.36),.17,.07,m,p);cone_ear((0,-.055,.03),(s*.085,-.05,.27),.1,.03,mPink,p);KEAR.append(p)
KE=[eye(kh,s*.165,-.3,.07,.118,mYel,.1,(.026,.08)) for s in(-1,1)];KL=[lid(kh,s*.165,-.3,.07,.118,m) for s,m in((-1,mKW),(1,mKW))]
ball((.04,.03,.03),(0,-.45,-.06),mPink,kh);kmouth=ball((.075,.04,.075),(0,-.405,-.185),mMouth,kh);kline=line([(-.1,-.41,-.13),(-.05,-.435,-.165),(0,-.445,-.115),(.05,-.435,-.165),(.1,-.41,-.13)],.011,mBlack,kh)
for s in(-1,1):
    for j in range(3): line([(s*.17,-.38,-.1-j*.035),(s*.36,-.42,-.07-j*.06),(s*.5,-.4,-.05-j*.09)],.007,mWhite,kh)
KA=[Limb(.1,.085,mKW,kb) for _ in(0,1)];KP=[fuse([((.125,.12,.11),(0,0,0))]+[((.045,.05,.045),(x,-.09,-.03)) for x in(-.07,0,.07)],mKW,kb,vox=.018,lump=.01) for _ in(0,1)]

# ---------- parrot (faces -Y, feet at z=0)
par=empty((-1.22,-.35,0));pb=empty((0,0,0),par)
fuse([((.34,.31,.42),(0,.03,.62)),((.26,.25,.28),(0,-.02,.9))],mPB,pb,vox=.024,lump=.03)
for s in(-1,1):
    fuse([("cap",(s*.14,0,.3),(s*.15,-.02,.06),.07,.05)]+[("cap",(s*.15,-.02,.05),(s*.15+d,-.2,.035),.045,.04) for d in(-.07,.05)]+[("cap",(s*.15,0,.05),(s*.15,.14,.035),.045,.04)],mFoot,par,vox=.018,lump=.008)
for i in range(3): tuft((mG2,mG,mG2)[i],pb,(-.1+i*.1,.2,.42),(-.12+i*.12,.75,-.55),.62,.24)
for i in range(7): a=-.75+i*.25;tuft(mY if i%2 else mG3,pb,(math.sin(a)*.29,-math.cos(a)*.27,.62+.1*(i%3)),(math.sin(a)*.2,-.15,-1),.24,.5)
WG=[]
for s in(-1,1):
    e=empty((s*.29,.0,.92),pb)
    for i in range(5): tuft((mG2,mG,mG2,mG,mG2)[i],e,(s*.045,-.14+i*.075,-.1-.03*i),(s*.1,.1+.07*i,-1),.5+.05*i,.28)
    for i in range(4): tuft((mG3,mG)[i%2],e,(s*.085,-.13+i*.085,.03),(s*.08,.12,-1),.3,.42)
    WG.append(e)
ph=empty((0,-.04,1.2),pb);fuse([((.27,.26,.26),(0,0,0)),((.2,.16,.16),(0,-.1,-.08))],mPH,ph,vox=.02,lump=.018)
for i in range(3): tuft(mO,ph,(-.06+i*.06,.02,.2),(-.3+i*.3,.7,.55),.2,.4)
fuse([((.1*(1-i/8)+.018,.1*(1-i/9)+.02,.09*(1-i/9)+.02),(0,-.25-.1*math.sin(i/7*2.2),.02-.2*i/7)) for i in range(8)],mBeak,ph,vox=.016,lump=.008);jaw=empty((0,-.2,-.1),ph);ball((.06,.07,.045),(0,-.05,-.03),mBeak,jaw)
PL=[]
for s in(-1,1):
    ball((.04,.085,.09),(s*.225,-.12,.05),mWhite,ph,rot=(0,0,s*.55));ball(.052,(s*.245,-.14,.05),mBlack,ph);ball(.014,(s*.27,-.185,.075),mWhite,ph);o=ball((.05,.092,.097),(s*.24,-.128,.05),mPH,ph,rot=(0,0,s*.55));PL.append(o)
crumb=ball((.07,.065,.05),(0,-.4,-.13),mK[0],ph,seg=12)
dust=[ball((.1,.1,.09),(0,0,-9),tr,seg=14) for _ in range(6)];star=[fuse([((.03,.03,.11),(0,0,0),(0,k*math.pi/5,0)) for k in range(5)],mYel,vox=.014,lump=0) for _ in range(4)]
# ---------- lights and camera
def area(loc,tgt,size,e,c):
    l=bpy.data.lights.new("a","AREA");l.size=size;l.energy=e;l.color=c;o=bpy.data.objects.new("a",l);o.location=loc;o.rotation_euler=(V(tgt)-V(loc)).to_track_quat("-Z","Y").to_euler();add(o)
area((4.6,-5,6.2),(0,0,1.2),1.3,760,(1,.86,.66));area((-5,-5,3),(0,0,1.4),5,190,(.72,.82,1));area((-3.5,2.4,5.5),(-.6,0,2),1.5,260,(1,.8,.55))
w=bpy.data.worlds.new("w");sc.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(.9,.85,.75,1);w.node_tree.nodes["Background"].inputs[1].default_value=.28
cd=bpy.data.cameras.new("c");cam=bpy.data.objects.new("c",cd);add(cam);sc.camera=cam;cd.lens=58;cd.sensor_fit="VERTICAL";cd.sensor_height=36;cd.dof.use_dof=True;cd.dof.aperture_fstop=1.1

import wave,struct,json
VT=json.load(open("times.json"));VE=json.load(open("env.json"))
def talk(ch,t):
    for n,s0 in VT.items():
        if n[0]==ch:
            k=int((t-s0)*12)
            if t>=s0 and k<len(VE[n]):return VE[n][k]
    return 0
def ss(a,b,x): x=min(1,max(0,(x-a)/(b-a)));return x*x*(3-2*x)
def pulse(a,b,c,d,t): return ss(a,b,t)*(1-ss(c,d,t))
SC=1.5
def pose(i):
    t=i/FPS;r=random.Random(i*7+1);j=lambda a:(r.random()-.5)*a
    for m in BOIL:m.inputs["Location"].default_value=(.012*(i%3),.01*((i*2)%3),.008*((i+1)%3))
    hit=3.1<=t<5.0;n=int((t-3.1)*6);ph6=((t-3.1)*6)%1;leap=6.35<=t<7.5;u=min(1,max(0,(t-6.35)/1.15));stuck=7.5<=t<8.0;slide=ss(8.0,8.75,t);pop=8.95;flat=(1 if t>=7.5 else 0)*(1 if t<pop else 0);back=ss(9.7,10.5,t)
    cv,pv=talk("c",t),talk("p",t)
    # cat position: sits, leaps in a high arc, sticks to the wing, slides down, pops back, backs away
    x=1.02;z=0;y=-.55
    if leap: x=1.02+(-.28-1.02)*u;z=1.45*math.sin(math.pi*u*.9)+.25*u*0
    if stuck or 0<slide<1 or(t>=8 and t<pop): x=-.28+.18*slide;z=.45*(1-slide)
    if t>=pop: x=-.1+1.12*ss(9.0,9.45,t)+.52*back;z=.35*math.sin(math.pi*min(1,max(0,(t-9.0)/.45)))
    w=math.exp(-max(0,t-pop)*5)*math.sin(max(0,t-pop)*24)*.3 if t>=pop else 0;ant=pulse(6.05,6.25,6.3,6.4,t)
    sy=(.2+.05*math.sin(t*20)*(t<7.8)) if flat else 1;sx=1.35 if flat else 1;sz=1.28 if flat else 1+w-.28*ant+(.14 if leap else 0)
    if not flat: sx=sy=1/math.sqrt(sz)
    kit.scale=(SC*sx,SC*sy,SC*sz);kit.location=(x,y,z);yaw0=1.9-2.85*ss(.0,.55,t) if t<.55 else -.95;kit.rotation_euler=(-.55*math.sin(math.pi*u)*0+(.35 if leap else 0),0,yaw0+j(.02) if not flat else -.7)
    kb.rotation_euler=(.14 if hit else .02+.02*math.sin(t*11)*(1+2*(5<t<6.1)),j(.02),0);kh.rotation_euler=(-.02+j(.04)+(.16 if t<6 else 0)+(-.25 if leap else 0)+.1*back,j(.05),-.02);kh.location=(0,-.06,1.2+(.025*math.sin(t*18) if 5<t<6.1 else 0))
    dz=pop<t<9.7;ang=.5 if t<6.3 or leap else 0
    for k,p in enumerate(KEAR):p.rotation_euler=(0,(1 if k else -1)*(.25 if hit or leap else .9*ss(9.0,9.3,t) if t>pop else .08),0)
    for L in KL:L.rotation_euler=(1.25 if flat or 2.95<t<3.03 or 10.9<t<11.05 else -.3 if t<5 else -.62 if t<6 else -.25 if t<7.5 else -1.0 if t<9.9 else -.45,0,0)
    for k,(e,g,p) in enumerate(KE):g.rotation_euler=(-.05+(.35*math.sin(t*13+k*3) if dz else 0),0,(.35*math.cos(t*13+k*3) if dz else 0));p.scale=(1+1.2*(t>pop),1,1)
    op=max(cv,.45+.3*math.sin(t*20) if 5<t<6 else 0,.75 if leap else 0);kmouth.scale=(1,1,max(.05,op*1.1));kmouth.hide_render=op<.12
    for s in(0,1):
        sg=-1 if s==0 else 1;sh=V((sg*.2,-.1,.78));g=V((sg*.2,-.3,.18))
        if hit: g=V((sg*.03+.1*math.sin(n*2.3),-.3-.5*math.sin(math.pi*min(1,ph6*1.15+.15)),.9+.22*math.sin(n*1.7))) if n%2==s else V((sg*.24,-.2,1.05))
        if leap or flat: g=V((sg*.42,-.42,1.2))
        KA[s].set(sh,g);KP[s].location=g+V((0,-.03,0));KP[s].rotation_euler=(-1.2 if hit or leap or flat else 0,0,0)
    w2=math.sin(t*8)*.14*(2 if hit else 1);q=[V((0,.28,.25)),V((.08+w2*.3,.58,.22)),V((.14+w2,.8,.52)),V((.1+w2*1.8,.78,.9))];[ktail[k].set(q[k],q[k+1]) for k in range(3)]
    # parrot: never leaves its place, only leans out of the way
    lean=0;duck=0
    if hit:
        m=n%3;a=math.sin(math.pi*min(1,ph6*1.15+.12));lean=(.42,-.38,0)[m]*a;duck=(0,0,1)[m]*a
    wing=pulse(7.05,7.35,8.1,8.5,t);hop=max(0,math.sin(math.pi*min(1,max(0,(t-1.75)/.3))))*.12;peck=pulse(1.85,2.05,2.1,2.3,t)+pulse(11.15,11.3,11.35,11.55,t)
    par.location=(-1.22,-.35,hop);par.rotation_euler=(0,0,.95+j(.015));pb.rotation_euler=(.05+.5*peck,lean,0);pb.scale=(1+.18*duck,1+.18*duck,1-.36*duck)
    ph.rotation_euler=(.04+.35*peck+j(.03),-lean*.7+(.28*pulse(5.3,5.5,6.1,6.3,t)),(.0 if t<7 else -.1));jaw.rotation_euler=(.75*pv,0,0);crumb.hide_render=not(2.08<t<3.0)
    bl=(t%2.3<.1) or 7.5<=t<7.62;half=.5 if 5<t<7.4 else 0
    for L in PL:L.hide_render=not bl
    WG[0].rotation_euler=(0,.05,0);WG[1].rotation_euler=(-.9*wing,-1.75*wing-.05*abs(math.sin(t*3)),-.5*wing) # far / near wing
    WG[0].rotation_euler=(-.9*wing,1.55*wing+.05,.5*wing)
    for k,o in enumerate(dust):
        a=t-8.72;o.location=(0,0,-9)
        if 0<a<.5:an=k*1.05;o.location=(-.1+math.cos(an)*(.5+a*1.3),-.6+math.sin(an)*(.4+a*.8),.08+a*.3);o.scale=(1.2-2*a,)*3
    for k,o in enumerate(star):
        o.location=(0,0,-9)
        if pop+.05<t<9.75:an=t*6+k*1.57;o.location=(x+math.cos(an)*.55,y+math.sin(an)*.4,2.6+z);o.rotation_euler=(0,t*3,0)
    zz=ss(2.6,5,t)*(1-ss(6.2,6.8,t))+ss(7.4,7.6,t)*(1-ss(9.4,10,t));sk_=.05*(1 if i%2 else -1)*max(0,1-abs(t-7.5)*4)*(t>=7.5);cam.location=(-.05,-10.4+1.0*zz,1.95+sk_);tg=V((-.02,0,1.55+.1*zz));cam.rotation_euler=(tg-cam.location).to_track_quat("-Z","Y").to_euler();cd.dof.focus_distance=(V((0,-.6,1))-cam.location).length
sc.render.engine="CYCLES";sc.cycles.device="CPU";sc.cycles.samples=SPP;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.06;sc.cycles.use_denoising=True;sc.cycles.denoiser="OPENIMAGEDENOISE";sc.cycles.max_bounces=3;sc.cycles.seed=3
sc.render.resolution_x=W;sc.render.resolution_y=W*16//9;sc.render.threads_mode="FIXED";sc.render.threads=TH;sc.render.use_persistent_data=True;sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast";sc.view_settings.exposure=.35;sc.render.image_settings.file_format="PNG"
import time;print("built",len(bpy.data.objects))
for i in POSES:
    q=time.time();pose(i);sc.render.filepath=f"{OUT}/{i:03d}.png";bpy.ops.render.render(write_still=True);print("pose",i,round(time.time()-q,1),flush=True)
