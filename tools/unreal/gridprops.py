import unreal; TOOLS=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+"tools/unreal"
import sys, os, importlib, math, random, asyncio
sys.path.insert(0,TOOLS)
import scmesh
importlib.reload(scmesh)
from scmesh import Mesh,add,mul,sub,nrm
exec(open(TOOLS+"/mats.py").read().split("R=[]")[0].replace("import asyncio",""))
R=[]; H="/Game/StormCrew/Town/"
def inst(name,parent,sc={},vec={}):
    p=D+"/"+name; m=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(name,D,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    M.set_material_instance_parent(m,unreal.load_asset(D+"/"+parent))
    for k,v in sc.items(): M.set_material_instance_scalar_parameter_value(m,k,v)
    for k,v in vec.items(): M.set_material_instance_vector_parameter_value(m,k,unreal.LinearColor(*v,1))
    M.update_material_instance(m); EAL.save_loaded_asset(m); return p
steel,dark,red=D+"/MI_Steel",D+"/MI_Dark",D+"/MI_Handle_Red"
porcelain=inst("MI_Porcelain","M_Paint",{"Roughness":.12},{"Color":(.62,.60,.56)}); tube=inst("MI_Fuse_Tube","M_Paint",{"Roughness":.35},{"Color":(.50,.20,.05)}); brass=inst("MI_Brass","M_Paint",{"Roughness":.25,"Metallic":1},{"Color":(.62,.42,.14)})
ember=inst("MI_Ember","M_Glow",{"Glow":55},{"Color":(1,.16,.02),"OffColor":(.10,.08,.07)}); mat=inst("MI_Trampoline_Mat","M_Paint",{"Roughness":.5},{"Color":(.012,.012,.014)}); pad=inst("MI_Trampoline_Pad","M_Paint",{"Roughness":.3},{"Color":(.02,.16,.55)}); orange=inst("MI_Orange_Cord","M_Paint",{"Roughness":.4},{"Color":(.80,.16,.01)})
# ---- fuse on the pole: a porcelain body with a tube that swings down when it blows. Local X points at the player.
b=Mesh(); prof=[]
for i in range(9): z=-24+6*i; prof+=[((0,0,z-1.6),4.2),((0,0,z),7.4),((0,0,z+1.2),7.0),((0,0,z+2.0),4.2)]
b.tube("porcelain",[p for p,_ in prof],[r for _,r in prof],14); b.box("steel",(-34,-2.5,-2.5),(-3,2.5,2.5)); b.box("steel",(-2,-2.2,25),(17,2.2,28)); b.box("brass",(11,-3.4,22),(17,3.4,25)); b.box("steel",(-2,-2.2,-29),(15,2.2,-26)); b.tube("brass",[(14,-5,-27),(14,5,-27)],2.4,10)
R.append(b.save(H+"SM_Fuse_Body",{"porcelain":porcelain,"steel":steel,"brass":brass}))
t=Mesh(); t.tube("brass",[(0,0,0),(0,0,6)],3.4,12); t.tube("tube",[(0,0,6),(0,0,45)],2.7,12); t.tube("brass",[(0,0,45),(0,0,50)],3.3,12); t.tube("ember",[(0,0,50),(0,0,51.5)],2.9,12)
ring=[(4.6*math.cos(a)+7.5,0,47+4.6*math.sin(a)) for a in[2*math.pi*k/14 for k in range(15)]]; t.tube("brass",ring,.8,6,False); R.append(t.save(H+"SM_Fuse_Tube",{"tube":tube,"brass":brass,"ember":ember}))
# ---- somebody's trampoline
m=Mesh(); n=28; Pt=lambda r,k,z=0:(r*math.cos(2*math.pi*k/n),r*math.sin(2*math.pi*k/n),z)
m.tube("steel",[Pt(182,k) for k in range(n+1)],3.2,8,False)
for k in range(n):
    m.poly("mat",[(0,0,-1),Pt(142,k,-1),Pt(142,k+1,-1)],[(0,0),(1,0),(1,1)],(0,0,1)); m.poly("mat",[(0,0,-1.5),Pt(142,k,-1.5),Pt(142,k+1,-1.5)],[(0,0),(1,0),(1,1)],(0,0,-1))
    if k not in(4,5,6,17): # the storm took some of the padding
        m.quad("pad",Pt(150,k,4),Pt(150,k+1,4),Pt(190,k+1,4),Pt(190,k,4),(0,0,1)); m.quad("pad",Pt(190,k,4),Pt(190,k+1,4),Pt(190,k+1,-3),Pt(190,k,-3),Pt(1,k+.5)); m.quad("pad",Pt(150,k,3),Pt(150,k+1,3),Pt(190,k+1,3),Pt(190,k,3),(0,0,-1))
    for q in(.25,.75): m.tube("steel",[Pt(142,k+q,-1),Pt(180,k+q,0)],.9,4,False)
for k in range(4):
    a,b_=7*k+1.5,7*k+5.5; m.tube("steel",[Pt(182,a),Pt(186,a,-74),Pt(186,b_,-74),Pt(182,b_)],2.4,8)
R.append(m.save(H+"SM_Trampoline",{"steel":steel,"mat":mat,"pad":pad}))
await asyncio.sleep(0)
# ---- sparks: streaks thrown out from one point. The graphics chip moves them; "Age" is seconds since the bang.
g=G("M_Sparks")
def tr(cls): e=g.n("TruncateLWC",-1000); g.link(g.n(cls,-1100),e,""); return e
wp=g.wpos(); cam=tr("CameraPositionWS"); obj=tr("ObjectPositionWS"); u0=g.n("TextureCoordinate",-1100); u1=g.n("TextureCoordinate",-1100,coordinate_index=1); u2=g.n("TextureCoordinate",-1100,coordinate_index=2); age=g.sc("Age",9.0,0)
w=g.custom("""float3 d=float3(U1.x,U1.y,U2.x); float sp=U2.y*Speed; float k=2.4; float a=max(Age,0); float3 p=Obj+d*sp*(1-exp(-k*a))/k+float3(0,0,-490*a*a*.8); float3 v=d*sp*exp(-k*a)+float3(0,0,-784*a); float life=.35+1.1*frac(U2.y*37.7); float on=step(Age,life)*step(0.001,Age); float3 dir=normalize(v+1e-3); float3 s=normalize(cross(dir,normalize(Cam-p))); p.z=max(p.z,6); return p+(s*U0.x*max(.55,length(Cam-p)*.0011)+dir*(U0.y-.5)*clamp(length(v)*.035,5,46))*on-WP;""",3,U0=u0,U1=u1,U2=u2,Age=age,Speed=g.sc("Speed",1000),Obj=obj,Cam=cam,WP=wp); g.out(w,"MP_WORLD_POSITION_OFFSET")
em=g.custom("return lerp(float3(.55,.75,1),float3(1,.42,.08),saturate(Age*3.5))*Glow*exp(-Age*1.8);",3,Age=age,Glow=g.sc("Glow",420)); g.out(em,"MP_EMISSIVE_COLOR"); R.append(g.done(shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True))
r=random.Random(5); s=Mesh()
for i in range(170):
    d=nrm((r.gauss(0,1),r.gauss(0,1),r.gauss(.15,.8))); sp=r.uniform(.25,1)**1.3; q=mul(d,2)
    s.poly("spark",[add(q,(-1,0,-2)),add(q,(1,0,-2)),add(q,(1,0,2)),add(q,(-1,0,2))],[(-1,0),(1,0),(1,1),(-1,1)],(0,-1,0),u1=[d[:2]]*4,u2=[(d[2],sp)]*4)
R.append(s.save(H+"SM_Sparks",{"spark":D+"/M_Sparks"},uvsets=3)); sm=unreal.load_asset(H+"SM_Sparks")
for e in("positive_bounds_extension","negative_bounds_extension"): sm.set_editor_property(e,unreal.Vector(500,500,900))
ss=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); bs=ss.get_lod_build_settings(sm,0); bs.set_editor_property("use_full_precision_u_vs",True); bs.set_editor_property("generate_lightmap_u_vs",False); bs.set_editor_property("distance_field_resolution_scale",0.0); ss.set_lod_build_settings(sm,0,bs); EAL.save_loaded_asset(sm)
# ---- sounds made by make_sounds_grid.py
S=os.path.expanduser("~")+"/storm-crew-src/sounds/"; ns=("S_Line_Boom","S_Fuse_Pop","S_Fuse_In","S_Palm_Fall","S_Trampoline_Fall","S_Splice","S_Generator_Loop","S_Generator_Stop","S_Shock","S_Radio"); ts=[]
for q in ns:
    x=unreal.AssetImportTask()
    for k,v in dict(filename=S+q+".wav",destination_path="/Game/StormCrew/Audio",destination_name=q,automated=True,replace_existing=True,save=False).items(): x.set_editor_property(k,v)
    ts.append(x)
AT.import_asset_tasks(ts)
for q in ns: a=unreal.load_asset("/Game/StormCrew/Audio/"+q); a.set_editor_property("looping","Loop" in q); EAL.save_loaded_asset(a)
"\n".join(R)
