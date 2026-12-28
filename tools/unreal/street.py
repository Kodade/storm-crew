import unreal; TOOLS=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+"tools/unreal"
import sys, importlib, math, random, json, asyncio
sys.path.insert(0,TOOLS)
import scmesh
importlib.reload(scmesh)
from scmesh import Mesh
LES=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); EAS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); EAL=unreal.EditorAssetLibrary; AT=unreal.AssetToolsHelpers.get_asset_tools(); M=unreal.MaterialEditingLibrary
P="/Game/StormCrew/Maps/L_FirstStreet"; V=unreal.Vector; Rt=lambda p,y,r=0: unreal.Rotator(r,p,y)
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0]!=P: LES.load_level(P) if EAL.does_asset_exist(P) else LES.new_level(P)
for a in EAS.get_all_level_actors(): EAS.destroy_actor(a)
await asyncio.sleep(0)
A=lambda p: unreal.load_asset("/Game/StormCrew/"+p); rnd=random.Random(12); count=[0]
def put(o,x,y,z=0,yaw=0,sc=1,folder="Yard",name=None,pitch=0,roll=0):
    a=EAS.spawn_actor_from_object(o,V(x,y,z),Rt(pitch,yaw,roll)); a.set_actor_scale3d(V(*sc) if isinstance(sc,tuple) else V(sc,sc,sc)); a.set_folder_path(folder)
    if name: a.set_actor_label(name)
    return a
def gmi(name,t,tile,tint=(1,1,1),**sc):
    p="/Game/StormCrew/Materials/"+name; m=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(name,"/Game/StormCrew/Materials",unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); M.set_material_instance_parent(m,A("Materials/M_Ground"))
    for k,s in(("Color","C"),("Normal","N"),("Rough","R"),("Height","H")): 
        x=unreal.load_asset(f"/Game/StormCrew/Textures/T_{t}_{s}")
        if x: M.set_material_instance_texture_parameter_value(m,k,x)
    for k,v in dict(sc,TileMetres=tile).items(): M.set_material_instance_scalar_parameter_value(m,k,v)
    M.set_material_instance_vector_parameter_value(m,"Tint",unreal.LinearColor(*tint,1)); M.update_material_instance(m); EAL.save_loaded_asset(m); return m
road=gmi("MI_Road","asphalt_02",3.0,(.75,.75,.78),RoadCrown=1,LaneLines=.6,PuddleLevel=.60,PuddleSize=380,WetDarken=.5,WetRoughness=.24); lawn=gmi("MI_Lawn","leafy_grass",2.0,(.55,.62,.42),PuddleLevel=.46,PuddleSize=260,WetRoughness=.7,WetDarken=.55,Bump=1.0); drive=gmi("MI_Driveway","brushed_concrete",2.5,(.8,.8,.77),PuddleLevel=.52,WetDarken=.6)
cube=unreal.load_asset("/Engine/BasicShapes/Cube")
def slab(n,x0,x1,y0,y1,top,mat,th=40): 
    a=put(cube,(x0+x1)/2,(y0+y1)/2,top-th/2,0,((x1-x0)/100,(y1-y0)/100,th/100),"Ground",n); a.static_mesh_component.set_material(0,mat); a.static_mesh_component.set_editor_property("cast_shadow",False); return a
slab("Road",-6000,20000,-330,330,0,road); slab("Lawn right",-6000,20000,330,9000,5,lawn); slab("Lawn left",-6000,20000,-9000,-330,5,lawn)
# ---- houses, both sides, facing the road
info=json.load(open(TOOLS+"/house_info.json")); W={k:A("Materials/"+v) for k,v in dict(yellow="MI_Siding_Yellow",mint="MI_Siding_Mint",coral="MI_Stucco_Coral",blue="MI_Siding_Blue",white="MI_Stucco_White").items()}
plan=[(1750,1,"Ranch","yellow"),(2500,-1,"Cracker","mint"),(4050,1,"Block","coral"),(4900,-1,"Ranch","white"),(6350,1,"Cracker","blue"),(7200,-1,"Block","yellow"),(8700,1,"Ranch","mint"),(9450,-1,"Cracker","coral"),(11000,1,"Block","white"),(11800,-1,"Ranch","blue")]
powered=[]; drops=[]; houses=[]; lights=[]; FR=1250
def world(x,s,p,fy): return (x+p[0]*s, s*(fy+p[1]), p[2]+5)
for i,(x,s,t,c) in enumerate(plan):
    fy=FR if t!="Cracker" else FR-120
    a=put(A("Blueprints/BP_House_"+t),x,s*fy,5,0 if s>0 else 180,1,"Houses",f"House {i+1:02d} ({t})"); body=a.get_component_by_class(unreal.StaticMeshComponent); k=[str(n) for n in body.get_material_slot_names()].index("wall"); body.set_material(k,W[c])
    powered.append((x+(200 if s>0 else 260),a)); houses.append(a); drops.append(world(x,s,info["SM_House_"+t]["drop"],fy))
    if t=="Ranch": g=x-355*s; slab(f"Drive {i+1}",g-260,g+260,*sorted((s*330,s*(fy-315))),8,drive)
    elif t=="Block": g=x+520*s; slab(f"Drive {i+1}",g-190,g+190,*sorted((s*330,s*(fy+20))),8,drive)
    if t=="Cracker": slab(f"Walk {i+1}",x-60,x+60,*sorted((s*330,s*(fy-120))),8,drive)
    mb=x+(420 if t!="Cracker" else -330)*s; put(A("Town/SM_Mailbox"),mb,s*385,5,90 if s>0 else -90,1,"Yard")
for x,s,t,yaw in((900,1,"Block",0),(3300,-1,"Ranch",180),(5600,1,"Cracker",0),(8100,-1,"Block",180),(10500,1,"Ranch",0)): put(A("Town/SM_House_"+t),x,s*4300,5,yaw,1,"Next street over")
# ---- poles, street lights and wires
poles=[(480+2520*i,500) for i in range(6)]; lamps=[]; kinds="BAAAAB"; Z=1.45
for i,(x,y) in enumerate(poles):
    put(A("Props/SM_Pole_"+kinds[i]),x,y,0,90,Z,"Power line",f"Pole {i+1}",roll=[0,1.5,-1,0,2.5,-2][i]); l=put(A("Blueprints/BP_StreetLight"),x,y-8,560,0,1,"Power line",f"Street light {i+1}"); powered.append((x,l)); lights.append(l)
w=Mesh()
def wire(a,b,sag,r=1.1): 
    n=14; w.tube("wire",[(a[0]+(b[0]-a[0])*t/n,a[1]+(b[1]-a[1])*t/n,a[2]+(b[2]-a[2])*t/n-sag*4*(t/n)*(1-t/n)) for t in range(n+1)],r,5,False)
ext=[(-2040,500)]+poles+[(480+2520*6,500)]
for a,b in zip(ext,ext[1:]):
    for dy,z in((-76,872),(0,892),(76,872),(-44,716),(44,716)): wire((a[0],a[1]+dy,z),(b[0],b[1]+dy,z),70 if z>800 else 85)
for i,d in enumerate(drops):
    if i!=1: px,py=min(poles,key=lambda p:abs(p[0]-d[0])); wire((px,py,600),d,55,1.4)  # house 2 has its own wire, because the storm broke it
w.save("/Game/StormCrew/Town/SM_Wires_FirstStreet",{"wire":"/Game/StormCrew/Materials/MI_Dark"}); wa=put(A("Town/SM_Wires_FirstStreet"),0,0,0,0,1,"Power line","Wires"); wa.static_mesh_component.set_editor_property("affect_distance_field_lighting",False); wa.static_mesh_component.set_editor_property("cast_shadow",False)  # one mesh as long as the street is slow to shadow, and nobody sees it
for x in(-2040,480+2520*6): put(A("Props/SM_Pole_B"),x,500,0,90,Z,"Power line")
# ---- the switch
sw=put(A("Blueprints/BP_PowerSwitch"),340,420,5,-90,1,"","THE SWITCH"); slab("Switch pad",270,410,300,520,9,drive,20)
fl=put(A("Blueprints/BP_YardFlamingo"),1890,-760,5,205,1.0,"Yard","Inflatable flamingo")
order=[a for _,a in sorted(powered,key=lambda t:t[0])]+[fl]; sw.set_editor_property("PowerOrder",order)
# ---- the grid: what feeds what, and what the storm did to it. Change these in the Details panel under Grid and Player.
K=unreal.GridKind; T=unreal.Text; B=lambda n: A("Blueprints/"+n)
def part(o,x,y,z,name,fed=None,yaw=0,**props):
    a=put(o,x,y,z,yaw,1,"Grid",name)
    if fed: a.set_editor_property("fed_by",fed)
    for k,v in props.items(): a.set_editor_property(k,v)
    return a
def fuse(n,fed,**k): x,y=poles[n-1]; a=part(B("BP_Fuse"),x-46,y-46,655,f"Fuse on pole {n}",fed,-150,**k); a.set_actor_scale3d(V(1.7,1.7,1.7)); a.rerun_construction_scripts() if hasattr(a,"rerun_construction_scripts") else None; return a
def can(n,fed): return part(B("BP_GridItem"),poles[n-1][0],poles[n-1][1],600,f"Transformer on pole {n}",fed,kind=K.TRANSFORMER)
HIGH,LOW=A("Tools/SM_Grounds_High"),A("Tools/SM_Grounds_Pole")
def grounds(a,mesh,x,y): a.set_editor_property("grounds_look",mesh); a.set_editor_property("grounds_go_at",V(x,y,5))
def turn(ax,ay,deg,yaw): # stand something up facing yaw, then tip it over towards (ax, ay)
    best=None
    for sg in(1,-1):
        t=unreal.MathLibrary.rotator_from_axis_and_angle(V(-ay*sg,ax*sg,0),deg); rr=unreal.MathLibrary.compose_rotators(Rt(0,yaw),t); u=unreal.MathLibrary.get_up_vector(rr); d=u.x*ax+u.y*ay
        if best is None or d>best[0]: best=(d,rr)
    return best[1]
def lands(a,x,y,z,rot,sc=1): a.set_editor_property("LandsAt",unreal.Transform(V(x,y,z),rot,V(sc,sc,sc)))
sw.set_editor_property("says_when_all_lit",T("Dispatch: Every meter on that street just answered. Good work. Don't get comfortable.")); sw.set_editor_property("says_when_some_lit",T("Dispatch: Some of them are back. The rest are calling me."))
fuseA=fuse(2,sw); canA=can(2,fuseA)
palm=part(B("BP_OnTheLine"),3650,905,0,"Palm on the main line",sw,reach=270.0,fixed_with=unreal.CrewTool.SAW,work_seconds=3.0,prompt=T("E   Hold to cut the palm off the line"),says_when_fixed=T("Neighbor: I've been meaning to trim that."),says_when_it_trips=T("Dispatch: It tripped. Caller says a palm tree on your street just lit up blue."))
palm.set_actor_rotation(turn(0,-1,19,180),False); palm.set_actor_scale3d(V(1.22,1.22,1.22)); lands(palm,3650,905,22,turn(-.86,.5,86,180),1.22)
fuseB=fuse(3,palm,starts_open=True,says_when_fixed=T("Dispatch: Copy, new fuse on pole three.")); canB=can(3,fuseB)
fuseC=fuse(4,palm,starts_open=True,says_when_fixed=T("Dispatch: Copy, new fuse on pole four. Did you find out why it blew?"))
tramp=part(B("BP_OnTheLine"),9250,470,835,"Trampoline on the side line",fuseC,reach=1500.0,fixed_with=unreal.CrewTool.HOOK,work_seconds=1.8,prompt=T("E   Hold to pull down the trampoline"),says_when_fixed=T("Dispatch: I've called every house on that street. Nobody owns a trampoline."),says_when_it_trips=T("Dispatch: Pole four just blew its fuse again. Something is still on that side line."),bBounces=True,FallSound=A("Audio/S_Trampoline_Fall"))
tramp.set_actor_rotation(Rt(-14,25,58),False); lands(tramp,9190,70,77,Rt(0,70))
canC=can(4,tramp); canD=can(5,tramp)
def palmparts(a,mesh,area,ext,arc):
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if c.get_name()=="Body": c.set_static_mesh(mesh)
    u=a.get_component_by_class(unreal.BoxComponent); u.set_box_extent(V(*ext)); u.set_relative_location(V(*area),False,False); a.get_component_by_class(unreal.PointLightComponent).set_relative_location(V(*arc),False,False)
palmparts(palm,A("Town/SM_Palm_A"),(0,0,130),(45,45,130),(-40,-85,700)); palmparts(tramp,A("Town/SM_Trampoline"),(0,0,-20),(190,190,60),(0,60,0))
# house 2's wire, in two versions: on the ground, and mended
hx,hy,hz=drops[1]; px,py=poles[1]; WX,WY=2760,40
def drop(name,paths):
    m=Mesh()
    for p in paths: m.tube("wire",[(x-WX,y-WY,z-6) for x,y,z in p],1.7,6)
    m.save("/Game/StormCrew/Town/"+name,{"wire":"/Game/StormCrew/Materials/MI_Dark"}); return A("Town/"+name)
def smooth(pts,n=9): # a curve through the points
    out=[]
    for i in range(len(pts)-1):
        a,b,c,d=pts[max(i-1,0)],pts[i],pts[i+1],pts[min(i+2,len(pts)-1)]
        for t in[k/n for k in range(n)]: out.append(tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in range(3)))
    return out+[pts[-1]]
down=drop("SM_Drop_Down",[smooth([(px,py,600),(px-14,py-22,420),(px-30,py-45,200),(px-50,py-85,40),(px-85,py-150,8),(px-170,py-190,7),(px-150,py-300,7),(px-260,py-330,7),(px-225,py-430,7),(px-320,py-470,9),(px-345,py-520,26)]),smooth([(hx,hy,hz),(hx+6,hy+18,hz-120),(hx+16,hy+40,60),(hx+40,hy+90,12),(hx+95,hy+150,12)])])
n=18; mended=drop("SM_Drop_Mended",[[(px+(hx-px)*t/n,py+(hy-py)*t/n,600+(hz-600)*t/n-220*(t/n)*(1-t/n)) for t in range(n+1)]])
wire2=part(B("BP_BrokenWire"),WX,WY,6,"House 2's wire",canA,reach=330.0,says_when_fixed=T("Neighbor: Take your time. I've only got forty pounds of shrimp in that freezer."))
for c in wire2.get_components_by_class(unreal.StaticMeshComponent):
    if c.get_name() in("Body","Mended"): c.set_static_mesh(down if c.get_name()=="Body" else mended); c.set_editor_property("cast_shadow",False)
wire2.get_component_by_class(unreal.PointLightComponent).set_relative_location(V(px-345-WX,py-520-WY,24),False,False)
gen=part(B("BP_Generator"),4900+230,-(FR-90),7,"House 4's generator",None,12,reach=280.0,house=houses[3],says_when_fixed=T("Neighbor: I wired it up myself. Watched a video."),says_when_it_trips=T("Neighbor: My generator just caught fire. Is that you?"))
gen7=part(B("BP_Generator"),8700-230,FR-90,7,"House 7's generator",None,192,reach=280.0,house=houses[6],starts_after_work_on=tramp,starts_after_seconds=5.0,says_when_it_starts=T("Neighbor: Got the generator going! You're welcome!"),says_when_it_stalls=T("Neighbor: It ran for one second and quit. Is that you?"),says_when_fixed=T("Neighbor: Fine. I was only charging the leaf blower."),says_when_it_trips=T("Neighbor: Something in my yard just went bang. Not the car. The other thing."))
part(B("BP_Grounds"),0,0,-5000,"Your grounds")
for a,n in((fuseA,2),(fuseB,3),(fuseC,4)): grounds(a,LOW,poles[n-1][0]-67,poles[n-1][1]-58)
grounds(palm,HIGH,poles[1][0]+450,450); grounds(tramp,HIGH,poles[3][0]+450,450); grounds(wire2,LOW,poles[1][0]+22,poles[1][1]-18)
cord=Mesh(); cord.tube("cord",smooth([(5112,-1172,34),(5085,-1190,12),(5030,-1172,8),(4985,-1205,9),(5010,-1228,30),(5012,-1243,92)]),1.5,6); cord.save("/Game/StormCrew/Town/SM_Generator_Cord",{"cord":"/Game/StormCrew/Materials/MI_Orange_Cord"}); put(A("Town/SM_Generator_Cord"),0,0,0,0,1,"Grid","Generator cord"); put(A("Town/SM_Generator_Cord"),8700+4900,0,0,180,1,"Grid","Generator cord")
for feeder,things in((canA,[houses[0],houses[2],lights[0],lights[1]]),(wire2,[houses[1],fl]),(canB,[houses[3],houses[4],lights[2]]),(canC,[houses[5],houses[6],lights[3]]),(canD,[houses[7],houses[8],houses[9],lights[4],lights[5]])):
    for a in things: a.set_editor_property("fed_by",feeder)
# ---- palms, shrubs, grass and what the storm left behind
for x,y,k,s in((1050,930,"A",1),(2750,1000,"B",1),(1500,-1050,"C",1.1),(3500,-900,"B",.95),(3650,-1080,"A",.8),(5250,850,"A",1.1),(6050,-930,"C",1.2),(7550,980,"B",1.05),(8350,-1000,"A",1.1),(9900,900,"C",1.2),(10600,-1000,"B",1),(12300,900,"A",1),(13200,-900,"B",1.1),(13900,800,"C",1.2),(-700,1100,"B",1),(-900,-900,"A",1.1),(14700,-300,"A",1.1),(15000,350,"B",1)): put(A("Town/SM_Palm_"+k),x,y,3,rnd.uniform(-25,25),s,"Palms")
for x,s,t,c in plan:
    for k in range(5):
        dx=rnd.choice((-1,1))*rnd.uniform(110,560); put(A("Props/SM_Shrub_"+rnd.choice("ABCD")),x+dx*(1 if t!="Ranch" else .0)+(rnd.uniform(150,600)*s if t=="Ranch" else 0),s*(FR-rnd.uniform(50,90)-(120 if t=="Cracker" else 0)),3,rnd.uniform(0,360),rnd.uniform(.55,.95),"Shrubs")
for k in range(46): put(A("Props/SM_Branch_"+rnd.choice("ABC")),rnd.uniform(-1200,12500),rnd.choice((-1,1))*abs(rnd.gauss(330,230)),9,rnd.uniform(0,360),rnd.uniform(.7,1.9),"Storm debris",roll=rnd.uniform(-20,20))
for x,y,yaw,ro in((3150,1500,0,0),(3390,1500,2,0),(3630,1490,4,-8),(3010,-1700,180,0),(5650,1650,0,0),(6000,-1650,175,0),(5760,-1640,182,12),(8000,1600,0,0),(790,1500,0,4),(550,1500,0,0)): put(A("Town/SM_Fence"),x,y,3,yaw,1,"Storm debris",roll=ro)
put(A("Town/SM_Fence"),3380,-640,16,32,1,"Storm debris",roll=-86)
can=put(A("Props/SM_TrashCan"),1010,-420,33,70,1,"Storm debris",pitch=-88); put(A("Props/SM_TrashBag"),1120,-460,4,20,1,"Storm debris"); put(A("Props/SM_TrashBag"),4650,520,4,80,1.1,"Storm debris"); put(A("Props/SM_TrashCan"),4560,470,5,190,1,"Storm debris"); put(A("Props/SM_TrashCan"),7000,-520,5,40,1,"Storm debris")
put(A("Props/SM_CoveredCar"),4050+520,FR+260,10,0,1,"Yard"); put(A("Props/SM_CoveredCar"),1750-430,FR-640,10,4,1,"Yard"); put(A("Props/SM_CoveredCar"),7200-520,-FR-240,10,180,1,"Yard")
put(A("Props/SM_LawnChair"),2500+215,-(FR-120+70),5+64,150,1,"Yard","Shrimp neighbor's chair"); put(A("Props/SM_PottedPlant"),2500-160,-(FR-120+40),69,0,1.6,"Yard"); put(A("Props/SM_LawnChair"),6350-200,FR-120+80,69,-20,1,"Yard"); put(A("Props/SM_LawnChair"),2150,900,6,120,1,"Storm debris",roll=92)
put(A("Town/SM_Roof_Tarp"),1750+230,FR+190,5+275+.36*190+18,0,1,"Storm debris",roll=-19.8)
for x,y,z,yaw in((4050-420,FR-6,5+16+72+62,0),(4050-296,FR-6,5+16+72+62,0),(9450-250,-(FR-120+250-6),5+78+60+72,180)): put(A("Town/SM_Plywood"),x,y,z,yaw,(.92,1,.9),"Storm debris")
g=put(unreal.load_asset("/Game/StormCrew/Props/SM_Grass_A"),0,0,-500,0,1,"Ground","Grass")
sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); L=unreal.SubobjectDataBlueprintFunctionLibrary; n=0
for k in "ABC":
    pr=unreal.AddNewSubobjectParams(); pr.set_editor_property("parent_handle",sds.k2_gather_subobject_data_for_instance(g)[0]); pr.set_editor_property("new_class",unreal.HierarchicalInstancedStaticMeshComponent); h,_=sds.add_new_subobject(pr); c=L.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
    c.set_static_mesh(A("Props/SM_Grass_"+k)); c.set_editor_property("cast_shadow",False); c.set_editor_property("affect_distance_field_lighting",False); c.set_editor_property("instance_start_cull_distance",2200); c.set_editor_property("instance_end_cull_distance",3600); ts=[]
    while len(ts)<2200:
        x=rnd.uniform(-1800,6000) if rnd.random()<.7 else rnd.uniform(6000,12500); s=rnd.choice((-1,1)); y=s*(335+abs(rnd.gauss(0,420)))
        if abs(y)>1100 or (x>250 and x<430 and s>0 and y<540): continue
        if any(((t=="Ranch" and abs(x-(hx-355*hs))<275) or (t=="Block" and abs(x-(hx+520*hs))<205) or (t=="Cracker" and abs(x-hx)<75)) and hs==s for hx,hs,t,_c in plan): continue
        z=rnd.uniform(.35,.75); ts.append(unreal.Transform(V(x,y,4),Rt(0,rnd.uniform(0,360)),V(z,z,z*rnd.uniform(.7,1.2))))
    c.add_instances(ts,False,True); n+=len(ts)
# ---- air, light and lens
put(A("Blueprints/BP_Storm"),0,0,0,0,1,"Light and weather","Storm")
fog=EAS.spawn_actor_from_class(unreal.ExponentialHeightFog,V(0,0,0)); fog.set_folder_path("Light and weather"); fc=fog.component
for k,v in dict(fog_density=.028,fog_height_falloff=.12,fog_max_opacity=1.0,start_distance=0.0,enable_volumetric_fog=True,volumetric_fog_scattering_distribution=.55,volumetric_fog_extinction_scale=1.3,volumetric_fog_distance=7000.0,fog_inscattering_luminance=unreal.LinearColor(.012,.016,.024,1)).items():
    try: fc.set_editor_property(k,v)
    except Exception as e: print("fog",k,str(e)[:120])
sk=EAS.spawn_actor_from_class(unreal.SkyLight,V(0,0,500)); sk.set_folder_path("Light and weather"); sl=sk.light_component
for k,v in dict(mobility=unreal.ComponentMobility.MOVABLE,source_type=unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP,cubemap=unreal.load_asset("/Engine/EngineResources/GrayLightTextureCube"),intensity=5.0,light_color=unreal.Color(255,186,140,255),volumetric_scattering_intensity=.4).items(): sl.set_editor_property(k,v)
mn=EAS.spawn_actor_from_class(unreal.DirectionalLight,V(0,0,800),Rt(-32,-140)); mn.set_folder_path("Light and weather"); mn.set_actor_label("Moon behind cloud")
for k,v in dict(mobility=unreal.ComponentMobility.MOVABLE,intensity=.35,light_color=unreal.Color(255,200,160,255),volumetric_scattering_intensity=.6,light_source_angle=6.0).items(): mn.light_component.set_editor_property(k,v)
pp=EAS.spawn_actor_from_class(unreal.PostProcessVolume,V(0,0,0)); pp.set_folder_path("Light and weather"); pp.set_actor_label("Camera look"); pp.set_editor_property("unbound",True); st=pp.get_editor_property("settings")
for k,v in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_MANUAL,auto_exposure_bias=7.0,bloom_intensity=.75,bloom_threshold=-1.0,vignette_intensity=.45,film_grain_intensity=.18,scene_fringe_intensity=.25,white_temp=6700.0,color_contrast=unreal.Vector4(1.04,1.04,1.04,1),motion_blur_amount=.25,lumen_scene_lighting_quality=1.0,lumen_reflection_quality=1.0,reflection_method=unreal.ReflectionMethod.LUMEN,dynamic_global_illumination_method=unreal.DynamicGlobalIlluminationMethod.LUMEN).items():
    try: st.set_editor_property("override_"+k,True); st.set_editor_property(k,v)
    except Exception as e: print("pp",k,str(e)[:120])
pp.set_editor_property("settings",st)
ps=EAS.spawn_actor_from_class(unreal.PlayerStart,V(-1350,205,110),Rt(0,4.2)); ps.set_folder_path("")
unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings().set_editor_property("default_game_mode",A("Blueprints/BP_StormCrewGameMode").generated_class())
assert LES.save_current_level(),"The level did not save. Lock it first: git lfs lock Content/StormCrew/Maps/L_FirstStreet.umap"
f"actors {len(EAS.get_all_level_actors())} order {len(order)} grass {n}"
