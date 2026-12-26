import unreal; TOOLS=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+"tools/unreal"
import sys, importlib, math, random, asyncio
sys.path.insert(0,TOOLS)
import scmesh
importlib.reload(scmesh)
from scmesh import Mesh,add,mul,sub
exec(open(TOOLS+"/mats.py").read().split("R=[]")[0].replace("import asyncio",""))
HASH=open(TOOLS+"/mats.py").read().split('HASH="""')[1].split('"""')[0]
R=[]; H="/Game/StormCrew/Town/"
def inst(name,parent,sc={},vec={}):
    p=D+"/"+name; m=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(name,D,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    M.set_material_instance_parent(m,unreal.load_asset(D+"/"+parent))
    for k,v in sc.items(): M.set_material_instance_scalar_parameter_value(m,k,v)
    for k,v in vec.items(): M.set_material_instance_vector_parameter_value(m,k,unreal.LinearColor(*v,1))
    M.update_material_instance(m); EAL.save_loaded_asset(m); return p
# ---- rain: thousands of thin streaks the graphics chip keeps wrapped around the camera (or around a street light)
g=G("M_Rain"); wp=g.wpos()
def tr(cls): e=g.n("TruncateLWC",-1000); g.link(g.n(cls,-1100),e,""); return e
cam=tr("CameraPositionWS"); obj=tr("ObjectPositionWS"); u0=g.n("TextureCoordinate",-1100); u1=g.n("TextureCoordinate",-1100,coordinate_index=1); u2=g.n("TextureCoordinate",-1100,coordinate_index=2)
code="""float3 B=float3(Box,Box,Box*Tall); float3 c=float3(U1.x,U1.y,U2.x)*B; float3 v=float3(90,330,-1150)*(0.85+.3*U2.y); float3 O=lerp(Obj,Cam,Follow); float3 p=c+v*Time-O*1.0; p=(frac(p/B)-.5)*B; float3 W=O+p; float3 d=normalize(v); float3 toC=normalize(Cam-W); float3 s=normalize(cross(d,toC)); return W+s*U0.x*max(Width,length(Cam-W)*.00055)+d*(U0.y-.5)*Len-WP;"""
box=g.sc("Box",1800); fol=g.sc("Follow",1)
w=g.custom(code,3,U0=u0,U1=u1,U2=u2,Time=g.n("Time",-900),Cam=cam,Obj=obj,WP=wp,Box=box,Tall=g.sc("Tall",.6),Follow=fol,Width=g.sc("Width",.2),Len=g.sc("Length",42)); g.out(w,"MP_WORLD_POSITION_OFFSET")
fade=g.custom("float d=length(Cam-WP); return Op*saturate((d-70)/160)*saturate(1-abs(U.x))*Rain;",1,Cam=cam,WP=wp,U=u0,Op=g.sc("Opacity",.20),Rain=g.mpc("Rain")); g.out(fade,"MP_OPACITY")
g.out(g.vec("Color",(.75,.82,.9,1)),"MP_BASE_COLOR"); g.out(g.sc("Roughness",.5),"MP_ROUGHNESS"); em=g.mul(g.vec("Ambient",(.004,.006,.009,1)),g.add(1.0 and g.sc("AmbientAmount",1),g.mul(g.mpc("Lightning"),60.0))); g.out(em,"MP_EMISSIVE_COLOR")
R.append(g.done(blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,two_sided=True,translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL,enable_responsive_aa=True))
inst("MI_Rain_Lamp","M_Rain",{"Follow":0,"Box":900,"Tall":1.0,"Opacity":.20,"Width":.25})
r=random.Random(8)
for n,N in(("SM_Rain",7000),("SM_Rain_Lamp",1600)):
    m=Mesh(); B=900 if N<3000 else 1800
    for i in range(N):
        c=(r.random(),r.random(),r.random()); k=r.random(); p=((c[0]-.5)*B,(c[1]-.5)*B,(c[2]-.5)*B*.6)
        m.poly("rain",[add(p,(-1,0,-2)),add(p,(1,0,-2)),add(p,(1,0,2)),add(p,(-1,0,2))],[(-1,0),(1,0),(1,1),(-1,1)],(0,-1,0),u1=[c[:2]]*4,u2=[(c[2],k)]*4)
    R.append(m.save(H+n,{"rain":D+"/M_Rain" if N>3000 else D+"/MI_Rain_Lamp"},uvsets=3)); await asyncio.sleep(0)
    sm=unreal.load_asset(H+n); sm.set_editor_property("positive_bounds_extension",unreal.Vector(900,900,900)); sm.set_editor_property("negative_bounds_extension",unreal.Vector(900,900,900))
    ss=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); bs=ss.get_lod_build_settings(sm,0); bs.set_editor_property("use_full_precision_u_vs",True); bs.set_editor_property("generate_lightmap_u_vs",False); bs.set_editor_property("distance_field_resolution_scale",0.0); ss.set_lod_build_settings(sm,0,bs); EAL.save_loaded_asset(sm)
# ---- night sky: fast low cloud that flashes with the lightning
g=G("M_Storm_Sky"); wp=g.wpos()
sky=g.custom(HASH+"""float3 d=normalize(WP); float2 u=d.xy/(max(d.z,0)+.22); u+=Time*float2(.012,.05); float a=H::fbm(u*1.6+H::fbm(u*2.7)*.8); float b=H::fbm(u*4+9); float c=smoothstep(.25,.85,a*.75+b*.3); float hz=exp(-max(d.z,0)*5); float3 col=lerp(float3(.0014,.0022,.0040),float3(.0060,.0075,.0100),c)+float3(.012,.0085,.005)*hz*.35; float bolt=smoothstep(.35,1,dot(normalize(d.xy+1e-4),normalize(float2(.93,-.36)))*.5+.5); return (col+Lt*float3(.55,.65,1)*(c*.9+.08)*(.15+bolt))*Br;""",3,WP=wp,Time=g.n("Time",-900),Lt=g.mpc("Lightning"),Br=g.sc("Brightness",15)); g.out(sky,"MP_EMISSIVE_COLOR")
R.append(g.done(shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True))
# ---- blow-up flamingo
def ell(m,mat,c,rad,rot=0,n=14,k=18):
    def pt(i,j): 
        a=math.pi*i/n; b=2*math.pi*j/k; x,y,z=rad[0]*math.sin(a)*math.cos(b),rad[1]*math.sin(a)*math.sin(b),rad[2]*math.cos(a); cr,sr=math.cos(rot),math.sin(rot); nx,ny,nz=x/rad[0]**2,y/rad[1]**2,z/rad[2]**2
        q=(c[0]+x*cr+z*sr,c[1]+y,c[2]-x*sr+z*cr); l=math.sqrt(nx*nx+ny*ny+nz*nz) or 1; return q,(((nx*cr+nz*sr)/l),ny/l,(-nx*sr+nz*cr)/l),(j/k,i/n)
    for i in range(n):
        for j in range(k):
            q=[pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)]
            if i==0: q=[q[0],q[1],q[2]]
            elif i==n-1: q=[q[0],q[1],q[3]]
            m.poly(mat,[x[0] for x in q],[x[2] for x in q],q[1][1],None,[x[1] for x in q])
f=Mesh(); ell(f,"pink",(0,0,130),(78,46,48),-.12); ell(f,"pink",(-78,0,150),(34,22,26),.5)
neck=[(52,0,140),(82,0,165),(92,0,200),(80,0,232),(62,0,258),(62,0,284),(82,0,300)]
sm_=[]; 
for i in range(len(neck)-1):
    for t in range(4): sm_.append(add(mul(neck[i],1-t/4),mul(neck[i+1],t/4)))
f.tube("pink",sm_+[neck[-1]],[24-10*i/len(sm_) for i in range(len(sm_)+1)],14); ell(f,"pink",(88,0,300),(25,19,21),.2); ell(f,"black",(116,0,288),(19,8,9),.75); 
for y in(-17,17): ell(f,"black",(96,y,306),(3.5,2.5,4.5))
for y in(-18,18): f.tube("legs",[(4,y,96),(0,y*1.2,50),(4,y*1.5,8)],[9,7,10],10)
ell(f,"black",(4,0,6),(55,42,9))
# a hard hat, because it is on the crew
ell(f,"hat",(84,0,318),(29,25,20),.1); f.tube("hat",[(84,0,316),(84,0,319)],34,18)
pk=inst("MI_Flamingo","M_Glow",{"Glow":9,"Roughness":.35,"SoftEdge":1},{"Color":(1,.13,.30),"OffColor":(.62,.10,.20)}); hat=inst("MI_HardHat","M_Glow",{"Glow":9,"Roughness":.3,"SoftEdge":1},{"Color":(1,.62,.03),"OffColor":(.7,.42,.02)}); lg=inst("MI_Flamingo_Legs","M_Glow",{"Glow":5,"SoftEdge":1},{"Color":(1,.35,.12),"OffColor":(.55,.2,.08)})
R.append(f.save(H+"SM_Flamingo",{"pink":pk,"black":D+"/MI_Dark","legs":lg,"hat":hat}))
"\n".join(R)
