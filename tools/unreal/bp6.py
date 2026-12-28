import unreal; TOOLS=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+"tools/unreal"
import sys, importlib
sys.path.insert(0,TOOLS)
import bplib
importlib.reload(bplib)
from bplib import BP,V,R,A,F
o=[]; SND=lambda n: f'"/Game/StormCrew/Audio/{n}.{n}"'; ATT=':`AttenuationSettings` "/Game/StormCrew/Audio/SA_Street.SA_Street"'; HERE="(`Actor.K2_GetActorLocation`)"
K=unreal.GridKind; T=unreal.Text
def quiet(c): c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
def area(b,ext,loc):
    u=b.comp("UseArea",None if "UseArea" in b.comps() else unreal.BoxComponent,box_extent=V(*ext),relative_location=V(*loc),hidden_in_game=True); u.set_collision_profile_name("Custom"); u.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY); u.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE); u.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY,unreal.CollisionResponseType.ECR_BLOCK)
# ---- anything on the line that can spark
async def item(name,parent,new=True):
    b=await BP(call_tool,name).create(parent)
    b.comp("Body",unreal.StaticMeshComponent if new else None)
    b.comp("ArcLight",unreal.PointLightComponent if new else None,intensity=0.0,intensity_units=unreal.LightUnits.LUMENS,light_color=unreal.Color(255,190,140,255),attenuation_radius=5000.0,source_radius=20.0,cast_shadows=False,volumetric_scattering_intensity=4.0)
    quiet(b.comp("Sparks",unreal.StaticMeshComponent if new else None,"ArcLight" if new else None,static_mesh=A("Town/SM_Sparks"),cast_shadow=False,affect_distance_field_lighting=False)); area(b,(80,80,80),(0,0,0)); return b
SPARK='''
(fn `SetSpark` (params (Brightness :type Float) (Age :type Float))
  (`LightComponent.SetIntensity` (`self.ArcLight`) (* Brightness (`self.SparkBrightness`)))
  (`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.Sparks`) 0 Age))
(fn `UserConstructionScript` (`self.SetSpark` 0.0 9.0))
'''
SPARKE=f'''
(event `self.Spark`
  (`GameplayStatics.PlaySoundAtLocation` (`self.SparkSound`) (`SceneComponent.K2_GetComponentLocation` (`self.ArcLight`)) {ATT})
  (bind (_sd _bright _age) (`Timeline|Arc` :!via `PlayFromStart`
    (tracks :length 1.6 (float `Bright` (0.0 1.0) (0.04 0.35) (0.07 0.9) (0.13 0.2) (0.17 0.7) (0.24 0.1) (0.30 0.45) (0.42 0.05) (1.6 0.0)) (float `Age` (0.0 0.01) (1.6 1.6)))
    (:`Update` (`self.SetSpark` _bright _age))
    (:`Finished` (`self.SetSpark` 0.0 9.0)))))
'''
async def sparks(b):
    await b.var("SparkSound","SoundBase Object Reference",A("Audio/S_Line_Boom"),True,"Played when electricity goes where it should not.","Spark"); await b.var("SparkBrightness","Float",900000.0,True,"Brightness of the flash, in lumens.","Spark")
    await b.func("SetSpark"); await b.timeline("Arc"); await b.compile(); await b.dsl(SPARK); await b.compile()
b=await item("BP_GridItem",unreal.GridPart); await sparks(b); await b.dsl(SPARKE); await b.compile(); o.append(b.finish()); base=b.bp.generated_class()
# ---- the fuse: the tube hangs down when it is blown
b=await item("BP_Fuse",base,False); b.comp("Body",None,static_mesh=A("Town/SM_Fuse_Body")); quiet(b.comp("Tube",unreal.StaticMeshComponent,"Body",static_mesh=A("Town/SM_Fuse_Tube"),relative_location=V(14,0,-26))); b.comp("ArcLight",None,relative_location=V(20,0,20)); area(b,(42,48,52),(8,0,-10))
b.defaults={"kind":K.FUSE,"reach":1150.0,"prompt":T("E   Hold to put in a new fuse"),"fixed_with":unreal.CrewTool.FUSE_STICK,"work_seconds":1.3,"SparkSound":A("Audio/S_Fuse_Pop"),"SparkBrightness":350000.0}
await b.func("SetTube"); await b.timeline("TubeSwing"); await b.compile()
await b.dsl('''
(fn `SetTube` (params (Closed :type Float))
  (`SceneComponent.K2_SetRelativeRotation` :`self` (`self.Tube`) :`NewRotation` (`KismetMathLibrary.MakeRotator` :`Pitch` (`KismetMathLibrary.Lerp` -158.0 0.0 Closed)))
  (`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.Tube`) 0 (- 1.0 Closed)))
(fn `UserConstructionScript` (`parent.UserConstructionScript`) (`self.SetTube` (select `bool` (`self.bStartsOpen`) :`false` 1.0 :`true` 0.0)))'''); await b.compile()
await b.dsl(f'''
(event `self.ReceiveBeginPlay` (`self.SetTube` (select `bool` (`self.bStartsOpen`) :`false` 1.0 :`true` 0.0)))
(event `self.Blow` (`self.Spark`)
  (bind (_td _tube) (`Timeline|TubeSwing` :!via `PlayFromStart`
    (tracks :length 1.1 (float `Closed` (0.0 1.0) (0.12 0.96) (0.45 -0.06) (0.62 0.08) (0.8 -0.02) (1.1 0.0)))
    (:`Update` (`self.SetTube` _tube)))))
(event `self.Use`
  (if (`GridPart.TryToFix`)
    (`GameplayStatics.PlaySoundAtLocation` {SND("S_Fuse_In")} {HERE} :`VolumeMultiplier` 1.4 {ATT})
    (`KismetSystemLibrary.Delay` 0.28)
    (`self.SetTube` 1.0)))
'''); await b.compile(); o.append(b.finish())
# ---- a tree or a trampoline: it is on the line until you deal with it, then it comes down
b=await item("BP_OnTheLine",base,False); b.defaults={"kind":K.LINE,"starts_with":unreal.GridFault.SHORTED}
await b.var("LandsAt","Transform",None,True,"Where it ends up.","Falling"); await b.var("StartedAt","Transform",cat="Falling"); await b.var("bBounces","Boolean",False,True,"On for a trampoline. Off for a tree.","Falling"); await b.var("FallSound","SoundBase Object Reference",A("Audio/S_Palm_Fall"),True,None,"Falling")
await b.timeline("Fall"); await b.compile()
await b.dsl(f'''
(event `self.ReceiveBeginPlay` (set `self.StartedAt` (`Actor.GetTransform`)))
(event `self.Use`
  (if (`GridPart.TryToFix`)
    (set `self.bBusy` true)
    (`GameplayStatics.PlaySoundAtLocation` (`self.FallSound`) {HERE} :`VolumeMultiplier` 1.3 {ATT})
    (bind (_fd _tree _bounce) (`Timeline|Fall` :!via `PlayFromStart`
      (tracks :length 3.4
        (float `Tree` (0.0 0.0) (0.15 0.0) (0.5 0.02) (0.9 0.10) (1.25 0.32) (1.5 0.68) (1.65 1.0) (1.78 0.965) (1.9 1.0) (3.4 1.0))
        (float `Bounce` (0.0 0.0) (0.25 0.02) (0.5 0.12) (0.75 0.45) (0.98 1.0) (1.22 0.80) (1.46 0.73) (1.72 0.81) (1.95 1.0) (2.1 0.93) (2.25 0.91) (2.4 0.94) (2.55 1.0) (2.72 0.975) (2.9 1.0) (3.4 1.0)))
      (:`Update` (`GridPart.Swing` (`self.StartedAt`) (`self.LandsAt`) (select `bool` (`self.bBounces`) :`false` _tree :`true` _bounce)))
      (:`Finished` (set `self.bBusy` false))))))
'''); await b.compile(); o.append(b.finish())
# ---- a wire on the ground
b=await item("BP_BrokenWire",base,False); quiet(b.comp("Mended",unreal.StaticMeshComponent,visible=False)); area(b,(150,110,45),(0,0,20)); b.defaults={"kind":K.LINE,"starts_with":unreal.GridFault.BROKEN,"prompt":T("E   Hold to splice the wire"),"fixed_with":unreal.CrewTool.SPLICER,"work_seconds":2.2,"SparkSound":A("Audio/S_Arc"),"SparkBrightness":160000.0}
await b.compile(); await b.dsl('(event `SpitWhenLive` (`KismetSystemLibrary.PrintString` "x"))'); await b.compile(); await b.dsl(f'''
(event `self.ReceiveBeginPlay` (`self.SpitWhenLive`))
(event `SpitWhenLive` (`KismetSystemLibrary.Delay` (`KismetMathLibrary.RandomFloatInRange` 1.2 3.5)) (if (and (`GridPart.CanUse`) (`GridPart.IsLive`)) (`self.Spark`)) (`self.SpitWhenLive`))
(event `self.Use`
  (if (`GridPart.TryToFix`)
    (`GameplayStatics.PlaySoundAtLocation` {SND("S_Splice")} {HERE} :`VolumeMultiplier` 1.2 {ATT})
    (`SceneComponent.SetVisibility` :`self` (`self.Body`) :`bNewVisibility` false)
    (`SceneComponent.SetVisibility` :`self` (`self.Mended`) :`bNewVisibility` true)))
'''); await b.compile(); o.append(b.finish())
# ---- a home generator
b=await item("BP_Generator",unreal.GridGenerator); b.comp("Body",None,static_mesh=A("Props/SM_Generator")); b.comp("Engine",unreal.AudioComponent,sound=A("Audio/S_Generator_Loop"),attenuation_settings=A("Audio/SA_Street"),auto_activate=False,volume_multiplier=.8,relative_location=V(0,0,40)); area(b,(60,48,45),(0,0,40))
b.defaults={"prompt":T("E   Shut off the generator")}; await sparks(b); b.defaults["SparkBrightness"]=250000.0
await b.dsl(SPARKE+f'''
(event `self.PowerOn`
  (if (`KismetSystemLibrary.IsValid` (`self.StartsAfterWorkOn`))
    (`GameplayStatics.PlaySoundAtLocation` {SND("S_Generator_Start")} {HERE} :`VolumeMultiplier` 1.6 {ATT})
    (`AudioComponent.FadeIn` :`self` (`self.Engine`) :`FadeInDuration` 3.0 :`FadeVolumeLevel` 1.0)
   (else (`AudioComponent.FadeIn` :`self` (`self.Engine`) :`FadeInDuration` 0.3 :`FadeVolumeLevel` 1.0))))
(event `self.Stall` (`GameplayStatics.PlaySoundAtLocation` {SND("S_Generator_Stall")} {HERE} :`VolumeMultiplier` 1.6 {ATT}))
(event `self.PowerOff` (`AudioComponent.FadeOut` :`self` (`self.Engine`) :`FadeOutDuration` 0.08 :`FadeVolumeLevel` 0.0) (`GameplayStatics.PlaySoundAtLocation` {SND("S_Generator_Stop")} {HERE} {ATT}))
(event `self.Use` (`self.PowerOff`) (`GridGenerator.Stop`))
(event `self.Blow` (`self.PowerOff`) (`self.Spark`))
'''); await b.compile(); o.append(b.finish())
# ---- your grounds
b=await BP(call_tool,"BP_Grounds").create(unreal.GridGrounds); quiet(b.comp("Body",unreal.StaticMeshComponent,cast_shadow=False,affect_distance_field_lighting=False)); area(b,(45,45,85),(15,-32,90))
b.defaults={"prompt":T("G   Take your grounds back"),"reach":420.0,"says_when_it_trips":T("Dispatch: It tripped. Your grounds are still on the line, aren't they?")}
await b.compile(); await b.dsl(f'''
(event `self.Hang` (params (Look))
  (`StaticMeshComponent.SetStaticMesh` (`self.Body`) Look)
  (`GameplayStatics.PlaySoundAtLocation` {SND("S_Ground_On")} {HERE} :`VolumeMultiplier` 1.2 {ATT}))
(event `self.ComeDown`
  (`GameplayStatics.PlaySoundAtLocation` {SND("S_Ground_Off")} {HERE} :`VolumeMultiplier` 1.1 {ATT}))
'''); await b.compile(); o.append(b.finish())
"\n".join(o)
