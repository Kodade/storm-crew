import unreal; TOOLS=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+"tools/unreal"
import sys, importlib, json
sys.path.insert(0,TOOLS)
import bplib
importlib.reload(bplib)
from bplib import BP,V,R,A,F
o=[]; info=json.load(open(TOOLS+"/house_info.json")); base=unreal.load_asset(F+"/BP_Powered").generated_class()
near=A("Audio/SA_Near")
for n,wl in(("Ranch","A"),("Cracker","B"),("Block","C")):
    i=info["SM_House_"+n]; b=await BP(call_tool,"BP_House_"+n).create(base); r=i["room"]
    b.comp("Body",None,static_mesh=A("Town/SM_House_"+n)); b.comp("Lamp",None,relative_location=V(*i["porch"])); b.comp("Spill",None,relative_location=V(r[0],-20 if n!="Cracker" else 230,r[2]+20),relative_rotation=R(-28,-90),outer_cone_angle=78.0)
    b.comp("Hum",None,sound=A("Audio/S_AC_Loop"),attenuation_settings=near,volume_multiplier=.55,relative_location=V({"Ranch":725,"Cracker":510,"Block":-700}[n],600,60))
    b.defaults={"OnSound":A("Audio/S_House_On"),"LampBrightness":1500.0,"SpillBrightness":4200.0}; await b.compile(); o.append(b.finish())
b=await BP(call_tool,"BP_StreetLight").create(base)
b.comp("Arm",unreal.StaticMeshComponent,static_mesh=A("Town/SM_Lamp_Arm"),cast_shadow=False)
b.comp("Body",None,static_mesh=A("Props/SM_SecurityLight"),relative_location=V(0,-238,58),relative_scale3d=V(1.5,1.5,1.5),cast_shadow=False); b.comp("Lamp",None,relative_location=V(0,-238,10),attenuation_radius=500.0)
b.comp("Spill",None,relative_location=V(0,-238,0),relative_rotation=R(-90,0),inner_cone_angle=25.0,outer_cone_angle=68.0,attenuation_radius=2600.0,cast_shadows=True,temperature=2700.0,volumetric_scattering_intensity=3.0)
b.comp("Rain",unreal.StaticMeshComponent,static_mesh=A("Town/SM_Rain_Lamp"),relative_location=V(0,-238,-440),cast_shadow=False,affect_distance_field_lighting=False)
b.comp("Hum",None,sound=A("Audio/S_Hum_Loop"),attenuation_settings=near,volume_multiplier=.18,relative_location=V(0,-238,-200))
b.defaults={"OnSound":A("Audio/S_Lamp_Strike"),"bStreetLight":True,"LampBrightness":150.0,"SpillBrightness":15000.0}; await b.compile(); o.append(b.finish())
b=await BP(call_tool,"BP_YardFlamingo").create(base)
b.comp("Body",None,static_mesh=A("Town/SM_Flamingo")); b.comp("Lamp",None,relative_location=V(10,0,120),light_color=unreal.Color(120,70,255,255),use_temperature=False,attenuation_radius=700.0); b.comp("Hum",None,sound=A("Audio/S_AC_Loop"),pitch_multiplier=1.7,attenuation_settings=near,volume_multiplier=.35)
b.defaults={"OnSound":A("Audio/S_House_On"),"LampBrightness":900.0,"SpillBrightness":0.0}
await b.timeline("Inflate"); await b.compile()
await b.dsl('''
(fn `UserConstructionScript` (`parent.UserConstructionScript`) (`SceneComponent.SetRelativeScale3D` :`self` (`self.Body`) :`NewScale3D` (`KismetMathLibrary.MakeVector` 1.25 1.2 (`KismetMathLibrary.Lerp` 0.09 1.0 (`self.PreviewPower`)))))
(event `self.PowerOn` (`parent.PowerOn`)
  (bind (_dir _air) (`Timeline|Inflate`
    (tracks :length 5.0 (float `Air` (0.0 0.09) (0.7 0.10) (1.6 0.28) (2.1 0.22) (3.1 0.80) (3.6 1.13) (4.0 0.94) (4.4 1.03) (5.0 1.0)))
    (:`Update` (`SceneComponent.SetRelativeScale3D` :`self` (`self.Body`) :`NewScale3D` (`KismetMathLibrary.MakeVector` (`KismetMathLibrary.Lerp` 1.25 1.0 _air) (`KismetMathLibrary.Lerp` 1.2 1.0 _air) _air))))))
(event `self.PowerOff` (`parent.PowerOff`) (`TimelineComponent.Reverse` (`self.Inflate`)))
'''); await b.compile(); o.append(b.finish())
"\n".join(o)
