import unreal; TOOLS=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+"tools/unreal"
import sys, importlib, math, random, asyncio
sys.path.insert(0,TOOLS)
import scmesh
importlib.reload(scmesh)
from scmesh import Mesh,add,mul,sub,nrm,cross,ln
D="/Game/StormCrew/Materials/"; H="/Game/StormCrew/Town/"; PR="/Game/StormCrew/Props/"
M=unreal.MaterialEditingLibrary; EAL=unreal.EditorAssetLibrary; AT=unreal.AssetToolsHelpers.get_asset_tools(); out=[]
def mi(name,parent,tex={},sc={},vec={}):
    p=D+name; m=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(name,D[:-1],unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    M.set_material_instance_parent(m,unreal.load_asset(D+parent))
    for k,v in tex.items(): M.set_material_instance_texture_parameter_value(m,k,unreal.load_asset("/Game/StormCrew/Textures/"+v))
    for k,v in sc.items(): M.set_material_instance_scalar_parameter_value(m,k,v)
    for k,v in vec.items(): M.set_material_instance_vector_parameter_value(m,k,unreal.LinearColor(*v,1))
    M.update_material_instance(m); EAL.save_loaded_asset(m); return p
def prop(n,**sc): return mi("MI_"+n,"M_Prop",{"Color":f"T_{n}_C","Normal":f"T_{n}_N","ARM":f"T_{n}_M"},sc)
glass=mi("MI_Lamp_Glass","M_Glow",sc={"Glow":420},vec={"Color":(1,.66,.33)}); smooth=mi("MI_Glass_Dark","M_Paint",sc={"Roughness":.08},vec={"Color":(.03,.03,.03)})
fol={"grass_bermuda_01":mi("MI_Grass","M_Foliage",{"Color":"T_grass_bermuda_01_C","Normal":"T_grass_bermuda_01_N"},{"BendHeight":30,"WindBend":2.5,"UpNormal":.85},{"Tint":(2.6,2.7,1.9)}),"shrub_02":mi("MI_Shrub","M_Foliage",{"Color":"T_shrub_02_C","Normal":"T_shrub_02_N"},{"BendHeight":140,"WindBend":7,"UpNormal":.3},{"Tint":(1,1,.9)})}
for a in EAL.list_assets(PR):
    sm=unreal.load_asset(a)
    if not isinstance(sm,unreal.StaticMesh): continue
    for i,s in enumerate(sm.static_materials):
        n=str(s.material_slot_name)
        p=fol.get(n) or (glass if n in("security_light_bulb","security_light_glass") else smooth if n=="portable_generator_glass" else prop(n,**({"WetRoughness":.3} if n in("covered_car","utility_box_02") else {})))
        sm.set_material(i,unreal.load_asset(p))
    EAL.save_loaded_asset(sm)
await asyncio.sleep(0)
bark=mi("MI_Palm_Bark","M_Surface",{"Color":"T_palm_bark_C","Normal":"T_palm_bark_N","Rough":"T_palm_bark_R"},{"TileMetres":1.0,"Grime":.3})
def palm(seed,hgt,lean):
    r=random.Random(seed); m=Mesh(); N=14; path=[]; rad=[]
    for i in range(N+1): t=i/N; path.append((lean[0]*t*t,lean[1]*t*t,hgt*t)); rad.append(21*(1-.45*t)+(14*math.exp(-t*14))+1.2*(i%2))
    m.tube("bark",path,rad,12,vscale=2); top=path[-1]; F=26
    for k in range(F):
        a=k*2.39996+r.uniform(-.2,.2); q=k/F; el=math.radians(78-118*q+r.uniform(-8,8)); L=r.uniform(270,330)*(.82+.25*math.sin(q*3.1)); old=max(0,(q-.72)/.28)
        d=nrm((math.cos(a)*math.cos(el)+.05,math.sin(a)*math.cos(el)+.42*(1-old*.5),math.sin(el))); p=top; pts=[p]; S=16
        for i in range(S): d=nrm(add(d,(0.012,.035,-.085-.05*old))); p=add(p,mul(d,L/S)); pts.append(p)
        col=lambda i,o=old:(.15+.85*(i/S)**1.4,o,0,1)
        m.tube("frond",pts,[3.2*(1-i/(S+2)) for i in range(S+1)],4,False,col)
        for i in range(2,S*3+1):
            t=i/(S*3+1); j=min(int(t*S),S-1); f=t*S-j; b=add(mul(pts[j],1-f),mul(pts[j+1],f)); ax=nrm(sub(pts[j+1],pts[j])); sd=cross(ax,(0,0,1)); sd=nrm(sd) if ln(sd)>.05 else(1,0,0); l=78*math.sin(math.pi*min(1,.12+t*.9))**.6*r.uniform(.85,1.1); g=(.15+.85*t**1.4,old+r.uniform(0,.18),0,1); g2=(min(1,g[0]+.12),g[1]+.1,0,1)
            for sgn in(-1,1):
                dd=nrm(add(add(mul(sd,sgn),mul(ax,.75)),(0,.15,-.38-.5*old))); w=mul(ax,3.0); mid=add(b,mul(dd,l*.5)); tip=add(add(b,mul(dd,l)),(0,0,-l*.14))
                m.poly("frond",[b,add(mid,w),tip,sub(mid,w)],[(0,0),(1,.5),(0,1),(0,.5)],(0,0,1),[g,g,g2,g])
    return m
pm={"bark":bark,"frond":D+"M_Palm"}
for n,s,h,l in(("SM_Palm_A",2,760,(40,90)),("SM_Palm_B",5,980,(-60,150)),("SM_Palm_C",9,560,(30,60))): out.append(palm(s,h,l).save(H+n,pm)); await asyncio.sleep(0)
# ---- the switch: a long steel handle that swings from down (open) to up (closed)
red=mi("MI_Handle_Red","M_Paint",sc={"Roughness":.28},vec={"Color":(.55,.02,.012)}); steel=mi("MI_Steel","M_Paint",sc={"Roughness":.32,"Metallic":.9},vec={"Color":(.42,.42,.43)}); yel=mi("MI_Warning_Yellow","M_Paint",sc={"Roughness":.4},vec={"Color":(.75,.45,.01)}); dark=D+"MI_Dark"
L=Mesh(); L.box("steel",(-6,-3.2,-8),(6,3.2,8)); L.box("steel",(-3.4,-1.6,6),(3.4,1.6,58)); L.tube("grip",[(0,0,55),(0,0,60),(0,0,82),(0,0,86)],[3.0,4.4,4.4,2.6],14); L.tube("steel",[(0,-9,0),(0,9,0)],4.5,14); out.append(L.save(H+"SM_Switch_Lever",{"steel":steel,"grip":red}))
B=Mesh(); B.box("steel",(-20,0,-24),(20,3,24)); B.box("yellow",(-17,-.6,-21),(17,0,21)); B.box("dark",(-8,-1.2,-3),(8,-.5,3)); B.tube("steel",[(0,0,0),(0,-12,0)],5.5,14)
for a in(-1,1): B.box("steel",(-9,-13,a*20-2),(9,0,a*20+2))
for x in(-16,16):
    for z in(-20,20): B.tube("dark",[(x,0,z),(x,-2,z)],1.6,6)
out.append(B.save(H+"SM_Switch_Plate",{"steel":steel,"yellow":yel,"dark":dark}))
# ---- small things
A=Mesh(); A.tube("steel",[(0,0,0),(0,-60,42),(0,-140,62),(0,-205,60)],3.2,10); out.append(A.save(H+"SM_Lamp_Arm",{"steel":steel}))
X=Mesh(); X.box("post",(-5,-5,0),(5,5,105)); X.box("post",(-5,-30,96),(5,20,104)); X.box("box",(-9,-32,104),(9,18,118)); X.tube("box",[(0,-32,118),(0,18,118)],9,14); X.box("flag",(9,-6,112),(10,-2,136)); X.box("flag",(9,-2,128),(10,8,136)); out.append(X.save(H+"SM_Mailbox",{"post":D+"MI_Deck","box":D+"MI_Metal","flag":red}))
Fm=Mesh(); r=random.Random(1)
for k in range(16): x=-120+15*k; h=182+r.uniform(-3,3); Fm.box("wood",(x+.8,-1.2,4),(x+14.2,1.2,h),swap=True)
for z in(40,140): Fm.box("wood",(-120,1.2,z),(120,5,z+9))
Fm.box("wood",(-125,1,0),(-116,10,190)); out.append(Fm.save(H+"SM_Fence",{"wood":D+"MI_Deck"}))
Y=Mesh(); Y.box("ply",(-74,-4,-80),(74,-2,80)); 
for x in(-60,0,60):
    for z in(-70,70): Y.tube("dark",[(x,-4,z),(x,-4.8,z)],1.5,6)
out.append(Y.save(H+"SM_Plywood",{"ply":mi("MI_Plywood","M_Surface",{"Color":"T_wood_planks_grey_C","Normal":"T_wood_planks_grey_N","Rough":"T_wood_planks_grey_R"},{"TileMetres":3.0,"NormalAmount":.3},{"Tint":(2.6,1.9,1.1)}),"dark":dark}))
G=Mesh(); r=random.Random(3); nx,ny=14,9
g=[[(-210+30*i+r.uniform(-3,3),-130+30*j+r.uniform(-3,3),r.uniform(0,3.5)) for j in range(ny+1)] for i in range(nx+1)]
for i in range(nx):
    for j in range(ny): G.poly("tarp",[g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]],[(0,0),(1,0),(1,1),(0,1)],(0,0,1))
for x,y in((-190,-110),(0,-110),(190,-110),(-190,110),(0,110),(190,110)): G.box("bag",(x-22,y-12,2),(x+22,y+12,14))
out.append(G.save(H+"SM_Roof_Tarp",{"tarp":mi("MI_Tarp_Blue","M_Paint",sc={"Roughness":.22},vec={"Color":(.01,.07,.32)}),"bag":D+"MI_Plywood"}))
"\n".join(out)
