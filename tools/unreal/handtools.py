import unreal; TOOLS=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+"tools/unreal"
import sys, os, importlib, math, random, asyncio
sys.path.insert(0,TOOLS)
import scmesh
importlib.reload(scmesh)
from scmesh import Mesh,add,mul,sub,nrm,cross,dot
exec(open(TOOLS+"/mats.py").read().split("R=[]")[0].replace("import asyncio",""))
R=[]; H="/Game/StormCrew/Tools/"
def inst(name,parent,sc={},vec={}):
    p=D+"/"+name; m=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(name,D,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    M.set_material_instance_parent(m,unreal.load_asset(D+"/"+parent))
    for k,v in sc.items(): M.set_material_instance_scalar_parameter_value(m,k,v)
    for k,v in vec.items(): M.set_material_instance_vector_parameter_value(m,k,unreal.LinearColor(*v,1))
    M.update_material_instance(m); EAL.save_loaded_asset(m); return p
def paint(n,c,rough,metal=0): return inst(n,"M_Paint",{"Roughness":rough,"Metallic":metal},{"Color":c})
# ---- the tester's lamp: 0 is off, 1 is live and flashes red, 2 is dead and stays green
g=G("M_Tester"); g.out(g.custom("float on=S>.5&&S<1.5?step(.45,frac(Time*4.2)):step(1.5,S); return (S<1.5?float3(1,.02,.01):float3(.03,1,.18))*on*Glow;",3,S=g.sc("State",0.0,0),Time=g.n("Time",-900),Glow=g.sc("Glow",60)),"MP_EMISSIVE_COLOR"); g.out(g.vec("OffColor",(.05,.05,.05,1)),"MP_BASE_COLOR"); g.out(g.sc("Roughness",.15),"MP_ROUGHNESS"); R.append(g.done())
# ---- sawdust: chips that keep coming while "On" is 1. Uses the same streak mesh as the sparks.
g=G("M_Sawdust")
def tr(cls): e=g.n("TruncateLWC",-1000); g.link(g.n(cls,-1100),e,""); return e
w=g.custom("""float s=U2.y*37.7; float a=frac(Time*1.9+s)*.55; float3 d=float3(U1.x,U1.y,U2.x)*.6+float3(0,0,.35); float3 p=Obj+d*(50+150*frac(s*3.1))*a+float3(0,0,-490*a*a); float3 f=normalize(Cam-p); float3 r=normalize(cross(f,float3(0,0,1))); float3 u=cross(r,f); float z=(.3+.6*frac(s*7.7))*On; p.z=max(p.z,6); return p+(r*U0.x+u*(U0.y-.5)*1.6)*z-WP;""",3,U0=g.n("TextureCoordinate",-1100),U1=g.n("TextureCoordinate",-1100,coordinate_index=1),U2=g.n("TextureCoordinate",-1100,coordinate_index=2),Time=g.n("Time",-900),On=g.sc("On",0.0,0),Obj=tr("ObjectPositionWS"),Cam=tr("CameraPositionWS"),WP=g.wpos()); g.out(w,"MP_WORLD_POSITION_OFFSET")
g.out(g.vec("Color",(.62,.46,.27,1)),"MP_BASE_COLOR"); g.out(g.sc("Roughness",.9),"MP_ROUGHNESS"); g.out(g.vec("Lift",(.34,.24,.12,1)),"MP_EMISSIVE_COLOR"); R.append(g.done(two_sided=True))
steel,dark,red,brass=D+"/MI_Steel",D+"/MI_Dark",D+"/MI_Handle_Red",D+"/MI_Brass"
mats=dict(steel=steel,dark=dark,red=red,brass=brass,tube=D+"/MI_Fuse_Tube",lamp=D+"/M_Tester",yellow=D+"/MI_Warning_Yellow",
 glove=paint("MI_Glove",(.50,.16,.025),.55),cuff=paint("MI_Glove_Cuff",(.05,.045,.04),.5),sleeve=paint("MI_Sleeve_HiVis",(.42,.58,.02),.42),band=paint("MI_Reflective",(.72,.74,.76),.22,.6),
 glass=paint("MI_Fiberglass",(.78,.56,.06),.3),saw=paint("MI_Saw_Orange",(.75,.13,.01),.3),bar=paint("MI_Saw_Bar",(.50,.51,.53),.25,.9),cable=paint("MI_Ground_Cable",(.80,.46,.02),.35))
def save(m,n): R.append(m.save(H+n,{k:mats[k] for k in m.b}))
def hand(m,c,u,back,arm,r=1.7,k=1):
    """A gloved right fist. c: middle of the grip. u: along what it holds, towards the thumb. back: from the grip out through the back of the hand. arm: where the forearm goes. k=-1 mirrors it."""
    u=nrm(u); b=nrm(sub(back,mul(u,dot(back,u)))); s=mul(cross(u,b),k); P=lambda a,d,x:add(add(c,mul(u,x)),add(mul(b,d*math.cos(a)),mul(s,d*math.sin(a))))
    for i in range(4): # fingers wrap from the back of the hand round to the palm
        x=3.9-2.65*i; q=r+1.55; n=11; m.tube("glove",[P(math.radians(-15+235*j/n),q+(.5 if j<3 else 0),x) for j in range(n+1)],[1.75,1.8,1.75,1.7,1.72,1.66,1.6,1.6,1.55,1.4,1.0,.4],9)
        m.tube("glove",[P(math.radians(-14),q+.7,x-1.0),P(math.radians(-14),q+.7,x+1.0)],1.9,9) # knuckle
    m.tube("glove",[P(math.radians(-30),r+2.1,-5.0),P(math.radians(-34),r+2.4,-1.5),P(math.radians(-34),r+2.4,2.5),P(math.radians(-26),r+1.9,5.0)],[2.3,3.0,2.9,1.6],16) # back of the hand
    m.tube("glove",[P(math.radians(-70),r+2.2,-2.5),P(math.radians(-105),r+2.1,1.2),P(math.radians(-150),r+1.7,4.0),P(math.radians(-195),r+1.5,5.2),P(math.radians(-222),r+1.5,5.6)],[2.3,2.1,1.75,1.5,.6],10) # thumb
    a=nrm(arm); w=P(math.radians(-45),r+2.4,-2.5); e=lambda d:add(w,mul(a,d))
    m.tube("glove",[w,e(4),e(8),e(16),e(17)],[3.1,3.5,4.1,6.2,6.3],28); m.tube("cuff",[e(16.4),e(17.8)],[6.7,6.7],28)
    m.tube("sleeve",[e(11),e(20),e(30),e(48),e(70)],[4.4,5.4,6.4,7.4,8.4],24,False); m.tube("band",[e(27),e(32)],[6.6,7.0],24,False)
# ---- both hands on a long stick, which points along X. The rest of the stick is a separate piece that stretches.
m=Mesh(); m.tube("glass",[(-34,0,0),(72,0,0)],1.7,14); m.tube("dark",[(-35,0,0),(-31,0,0)],2.2,14); m.tube("dark",[(68,0,0),(73,0,0)],2.3,14)
hand(m,(0,0,0),(1,0,0),(0,.75,.65),(-.80,.42,-.42)); hand(m,(40,0,0),(1,0,0),(0,-.7,.7),(-.80,-.52,-.30),k=-1); save(m,"SM_Hands_Stick")
m=Mesh(); m.tube("glass",[(0,0,0),(100,0,0)],1.35,12); save(m,"SM_Stick_Pole")
# ---- things that go on the end of the stick
m=Mesh(); m.tube("dark",[(0,0,0),(5,0,0)],2.2,12); m.box("yellow",(4,-4.2,-3.2),(20,4.2,3.2)); m.box("dark",(7,-3,3.2),(15,3,3.6)); m.tube("lamp",[(20,0,0),(21,0,0),(24,0,0),(25.4,0,0)],[3.0,3.0,2.7,.8],14); m.tube("lamp",[(-1.5,0,0),(-6,0,0)],[2.5,2.5],14); m.tube("steel",[(25,0,0),(33,0,0),(36,0,2),(37,0,5),(35,0,8)],.7,8); save(m,"SM_Tip_Tester")
m=Mesh(); m.tube("dark",[(0,0,0),(4,0,0)],2,12); m.tube("steel",[(4,0,0),(8,0,0)],1,8); m.tube("brass",[(8,0,-24),(8,0,-18)],3.4,12); m.tube("tube",[(8,0,-18),(8,0,18)],2.7,12); m.tube("brass",[(8,0,18),(8,0,24)],3.3,12); save(m,"SM_Tip_Fuse")
m=Mesh(); m.tube("dark",[(0,0,0),(5,0,0)],2.2,12); m.tube("steel",[(4,0,0),(18,0,0),(24,0,3),(25,0,9),(21,0,13),(15,0,12)],[1.4,1.4,1.4,1.3,1.1,.5],10); save(m,"SM_Tip_Hook")
def clamp(m,c,s=1): # a C-shaped clamp closed on a wire that runs along X
    x,y,z=c; q=lambda *p:[(x+a*s,y+b*s,z+d*s) for a,b,d in p]
    m.tube("brass",q((0,-4,-7),(0,-5,0),(0,-4,5),(0,0,7),(0,4,5),(0,4.5,1)),2.0*s,8); m.tube("steel",q((0,2,-15),(0,2,-1)),1.3*s,8); m.tube("steel",q((0,2,-17),(0,5,-19),(0,2,-21),(0,-1,-19),(0,2,-17)),.7*s,6)
def smooth(pts,n=8):
    out=[]
    for i in range(len(pts)-1):
        a,b,c,d=pts[max(i-1,0)],pts[i],pts[i+1],pts[min(i+2,len(pts)-1)]
        for t in[k/n for k in range(n)]: out.append(tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in range(3)))
    return out+[pts[-1]]
m=Mesh(); m.tube("dark",[(0,0,0),(5,0,0)],2.2,12); clamp(m,(9,0,14)); m.tube("cable",smooth([(9,-4,6),(6,-9,-10),(0,-6,-45),(-6,3,-80),(-14,6,-112)]),1.5,8); save(m,"SM_Tip_Clamp")
# ---- chainsaw
m=Mesh(); m.box("saw",(-4,-6,-6),(24,6,7)); m.box("saw",(-2,-4.5,7),(20,4.5,11)); m.box("dark",(3,-8.5,-5),(20,-6,6)); m.box("dark",(24,-5,-5),(28,5,5)); m.box("saw",(-9,-5,-7),(-4,5,1))
m.tube("dark",[(6,6,0),(6,9,0)],7,22); m.tube("saw",[(6,9,0),(6,9.8,0)],[6.2,5.6],22)
for k in range(8): a=k*math.pi/4; m.box("dark",(6+4*math.cos(a)-.5,9.6,4*math.sin(a)-.5),(6+4*math.cos(a)+.5,10.4,4*math.sin(a)+.5))
m.tube("dark",smooth([(-7,0,0),(-14,0,2),(-22,0,1),(-29,0,-3),(-28,0,-8),(-18,0,-8),(-8,0,-6)],6),1.9,10); m.tube("dark",smooth([(14,-8,-7),(12,-10.5,2),(11,-9,13),(11,0,16.5),(11,9,13),(12,10.5,2),(14,8,-6)],7),1.6,10); m.box("dark",(23,-7,9),(25,7,19))
bar=[(24,3.4),(62,3.1)]+[(62+3.6*math.sin(a),3.1*math.cos(a)) for a in[math.pi*k/8 for k in range(1,8)]]+[(62,-3.1),(24,-3.4)]
for y,o in((-3.5,(0,-1,0)),(-2.7,(0,1,0))): m.poly("bar",[(x,y,z-1) for x,z in bar],[(x/100,z/100) for x,z in bar],o)
edge=smooth([(x,-3.1,z-1) for x,z in bar],3); m.tube("dark",edge,.62,6,False); L=0
for i in range(1,len(edge)): # teeth
    a,b=edge[i-1],edge[i]; ln=math.dist(a,b); L+=ln
    if L<1.9 and ln<6: continue
    for j in range(max(1,int(ln/2.2))): t=(j+.5)/max(1,int(ln/2.2)); p=add(mul(a,1-t),mul(b,t)); d=nrm(sub(b,a)); n=(-d[2],0,d[0]); m.poly("steel",[p,add(p,mul(d,1.3)),add(p,mul(n,1.35))],[(0,0),(1,0),(0,1)],(0,-1,0)); m.poly("steel",[add(p,(0,.5,0)),add(p,add(mul(d,1.3),(0,.5,0))),add(p,add(mul(n,1.35),(0,.5,0)))],[(0,0),(1,0),(0,1)],(0,1,0)); 
    L=0
hand(m,(-20,0,1.5),(1,0,.1),(0,.55,.85),(-.80,.40,-.45),1.9); hand(m,(11,-1,16.2),(0,1,0),(-.45,0,.9),(-.62,-.30,-.74),1.7,k=1); save(m,"SM_Hands_Saw")
# ---- splicer: two long handles that squeeze a small pair of jaws
m=Mesh()
for s in(-1,1):
    m.tube("steel",[(44,s*2.2,0),(30,s*5,0),(20,s*8.5,0)],[1.5,1.4,1.3],10); m.tube("red",[(21,s*8.2,0),(8,s*11.5,0),(-9,s*13.5,0)],2.0,12); m.box("dark",(43,min(0,s*5),-1.6),(52,max(0,s*5),1.6)); m.box("steel",(52,min(s*.4,s*4),-1.4),(60,max(s*.4,s*4),1.4))
m.tube("brass",[(47,-3,2),(47,-3,-2)],1.2,8); m.tube("brass",[(47,3,2),(47,3,-2)],1.2,8); m.tube("bar",[(56,0,-5),(56,0,5)],1.0,10)
hand(m,(-1,12.5,0),(1,-.15,0),(0,.75,.65),(-.84,.30,-.45),2.0); hand(m,(-1,-12.5,0),(1,.15,0),(0,-.75,.65),(-.84,-.30,-.45),2.0,k=-1); save(m,"SM_Hands_Splicer")
# ---- the grounds in place. The origin is on the lawn, and both kinds come down to the same spot.
def rod(m): m.tube("steel",[(42,-22,-10),(42,-22,46)],1.6,10); m.tube("brass",[(36,-22,36),(48,-22,36)],2.4,8); m.box("red",(40,-24,46),(44,-20,50))
def tail(m,top): m.tube("cable",smooth([top,(top[0]*.6-6,top[1]*.4-16,top[2]*.62),(-2,-34,top[2]*.27),(6,-40,45),(22,-52,5),(52,-44,4),(56,-26,20),(43,-22,36)],10),1.9,8)
m=Mesh(); z=(831,851,831); y=(-26,50,126)
for a,b in zip(y,z): clamp(m,(0,a,b),1.5)
for i in(0,1): a,b=(0,y[i],z[i]-14),(0,y[i+1],z[i+1]-14); m.tube("cable",[(6*math.sin(math.pi*t/12),a[1]+(b[1]-a[1])*t/12,a[2]+(b[2]-a[2])*t/12-70*4*(t/12)*(1-t/12)) for t in range(13)],1.7,8)
tail(m,(0,-30,817)); rod(m); save(m,"SM_Grounds_High")
m=Mesh(); clamp(m,(0,0,606),1.4); tail(m,(0,-5,592)); rod(m); save(m,"SM_Grounds_Pole")
# ---- sounds
S=os.path.expanduser("~")+"/storm-crew-src/sounds/"; ns=("S_Stick_Out","S_Tester_Live","S_Tester_Dead","S_Ground_On","S_Ground_Off","S_Saw_Loop","S_Saw_Start","S_Crimp_Loop","S_Generator_Start","S_Generator_Stall","S_Palm_Fall","S_Splice"); ts=[]
for q in ns:
    x=unreal.AssetImportTask()
    for k,v in dict(filename=S+q+".wav",destination_path="/Game/StormCrew/Audio",destination_name=q,automated=True,replace_existing=True,save=False).items(): x.set_editor_property(k,v)
    ts.append(x)
AT.import_asset_tasks(ts)
for q in ns: a=unreal.load_asset("/Game/StormCrew/Audio/"+q); a.set_editor_property("looping","Loop" in q); assert EAL.save_loaded_asset(a),q+" did not save. Lock it first."
"\n".join(R)
