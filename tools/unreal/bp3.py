import unreal; TOOLS=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+"tools/unreal"
import sys, importlib
sys.path.insert(0,TOOLS)
import bplib
importlib.reload(bplib)
from bplib import BP,V,R,A,F
o=[]; AT=unreal.AssetToolsHelpers.get_asset_tools(); EAL=unreal.EditorAssetLibrary
SND=lambda n: f'"/Game/StormCrew/Audio/{n}.{n}"'
ATT=':`AttenuationSettings` "/Game/StormCrew/Audio/SA_Street.SA_Street"'
# ---------------- the switch
b=await BP(call_tool,"BP_PowerSwitch").create(unreal.GridSwitch)
b.comp("Cabinet",unreal.StaticMeshComponent,static_mesh=A("Props/SM_SwitchCabinet"),relative_scale3d=V(1.15,1.15,1.15))
b.comp("Plate",unreal.StaticMeshComponent,static_mesh=A("Town/SM_Switch_Plate"),relative_location=V(78,-10,112))
b.comp("Post",unreal.StaticMeshComponent,static_mesh=unreal.load_asset("/Engine/BasicShapes/Cube"),relative_location=V(78,-1,72),relative_scale3d=V(.1,.1,1.44)).set_material(0,A("Materials/MI_Steel"))
b.comp("Lever",unreal.StaticMeshComponent,static_mesh=A("Town/SM_Switch_Lever"),relative_location=V(78,-20,112),relative_rotation=R(-150,0),relative_scale3d=V(1.15,1.15,1.15))
b.comp("ArcLight",unreal.PointLightComponent,relative_location=V(60,-40,125),intensity=0.0,light_color=unreal.Color(255,190,150,255),attenuation_radius=1500.0,cast_shadows=False)
b.comp("Hum",unreal.AudioComponent,relative_location=V(0,0,80),sound=A("Audio/S_Hum_Loop"),attenuation_settings=A("Audio/SA_Near"),auto_activate=False,volume_multiplier=.5)
b.comp("Tag",unreal.PointLightComponent,relative_location=V(78,-70,150),intensity=0.0)
await b.var("FirstWait","Float",0.75,True,"Seconds between the first two things coming on.","Power")
await b.var("SpeedUp","Float",0.90,True,"Each wait is this much of the one before. Lower builds faster.","Power")
await b.var("ShortestWait","Float",0.24,True,"The waits never get shorter than this.","Power")
await b.var("bClosed","Boolean",False,cat="Power"); await b.var("bHeld","Boolean",False,tip="False if the switch tripped straight back open.",cat="Power"); await b.var("NextIndex","Integer",0,cat="Power"); await b.var("Wait","Float",0.0,cat="Power")
await b.var("Coming","Array of /Script/StormCrew.GridPart Object Reference",None,tip="What has power this time, in order.",cat="Power")
b.defaults={**b.defaults,"prompt":unreal.Text("E   Throw the switch"),"prompt_when_closed":unreal.Text("E   Open the switch")}
await b.func("SetLever"); await b.timeline("CloseSwitch"); await b.timeline("OpenSwitch"); await b.compile()
await b.dsl('(fn `SetLever` (params (Amount :type Float)) (`SceneComponent.K2_SetRelativeRotation` :`self` (`self.Lever`) :`NewRotation` (`KismetMathLibrary.MakeRotator` :`Pitch` (`KismetMathLibrary.Lerp` -150.0 0.0 Amount))))\n(event `RestoreNext` (`KismetSystemLibrary.PrintString` "x"))\n(event `DropLever` (`KismetSystemLibrary.PrintString` "x"))'); await b.compile()
await b.dsl(f'''
(event `self.Use`
  (if (not (`self.bBusy`))
    (set `self.bBusy` true)
    (`GameplayStatics.PlaySoundAtLocation` {SND("S_Lever_Ratchet")} (`SceneComponent.K2_GetComponentLocation` (`self.Lever`)) {ATT})
    (if (`self.bClosed`)
      (`self.DropLever`)
     (else
      (bind (_d2 _a2 _arc) (`Timeline|CloseSwitch` :!via `PlayFromStart`
        (tracks :length 1.3 (float `Angle` (0.0 0.0) (0.55 0.26) (0.72 0.30) (0.86 1.0) (0.92 0.965) (1.0 1.0) (1.3 1.0)) (float `Arc` (0.0 0.0) (0.83 0.0) (0.85 1.0) (0.90 0.1) (0.94 0.9) (1.0 0.0) (1.06 0.5) (1.12 0.0) (1.3 0.0)) (event `Slam` 0.85))
        (:`Update` (`self.SetLever` _a2) (`LightComponent.SetIntensity` (`self.ArcLight`) (* _arc 9000.0)))
        (:`Slam`
          (set `self.bClosed` true)
          (`GameplayStatics.PlaySoundAtLocation` {SND("S_Lever_Slam")} (`SceneComponent.K2_GetComponentLocation` (`self.Lever`)) {ATT})
          (`GameplayStatics.PlaySoundAtLocation` {SND("S_Arc")} (`SceneComponent.K2_GetComponentLocation` (`self.Lever`)) :`VolumeMultiplier` 0.8 {ATT})
          (`GameplayStatics.PlaySound2D` {SND("S_Power_Surge")} :`VolumeMultiplier` 0.75)
          (`AudioComponent.FadeIn` :`self` (`self.Hum`) :`FadeInDuration` 2.0 :`FadeVolumeLevel` 1.0)
          (set `self.NextIndex` 0)
          (set `self.Wait` (`self.FirstWait`))
          (set `self.bHeld` (`GridSwitch.SendPower`))
          (set `self.Coming` (`GridSwitch.WhatComesOn`)))
        (:`Finished` (if (`self.bHeld`) (`self.RestoreNext`) (else (`self.DropLever`))))))))))
(event `DropLever`
  (bind (_d1 _a1) (`Timeline|OpenSwitch` :!via `PlayFromStart`
    (tracks :length 0.9 (float `Angle` (0.0 1.0) (0.35 0.93) (0.62 0.10) (0.72 0.05) (0.9 0.0)) (event `Drop` 0.40))
    (:`Update` (`self.SetLever` _a1))
    (:`Drop`
      (set `self.bClosed` false)
      (`GameplayStatics.PlaySoundAtLocation` {SND("S_Lever_Slam")} (`SceneComponent.K2_GetComponentLocation` (`self.Lever`)) :`VolumeMultiplier` 0.8 :`PitchMultiplier` 0.85 {ATT})
      (`GameplayStatics.PlaySound2D` {SND("S_Power_Down")} :`VolumeMultiplier` 0.7)
      (`AudioComponent.FadeOut` :`self` (`self.Hum`) :`FadeOutDuration` 0.3 :`FadeVolumeLevel` 0.0)
      (`GridSwitch.CutPower`))
    (:`Finished` (set `self.bBusy` false)))))
(event `RestoreNext`
  (if (< (`self.NextIndex`) (`KismetArrayLibrary.Array_Length` (`self.Coming`)))
    (`GridPart.PowerOn` (`KismetArrayLibrary.Array_Get` (`self.Coming`) (`self.NextIndex`)))
    (set `self.NextIndex` (+ (`self.NextIndex`) 1))
    (set `self.Wait` (`KismetMathLibrary.FMax` (* (`self.Wait`) (`self.SpeedUp`)) (`self.ShortestWait`)))
    (`KismetSystemLibrary.Delay` (`self.Wait`))
    (`self.RestoreNext`)
   (else (set `self.bBusy` false) (`GridSwitch.FinishedLighting`))))
'''); await b.compile(); o.append(b.finish())
# ---------------- the storm
b=await BP(call_tool,"BP_Storm").create(unreal.Actor)
b.comp("Bolt",unreal.DirectionalLightComponent,forward_shading_priority=1,intensity=0.0,light_color=unreal.Color(255,214,190,255),relative_rotation=R(-38,-158),cast_shadows=True,volumetric_scattering_intensity=.3,atmosphere_sun_light=False)
b.comp("Sky",unreal.StaticMeshComponent,static_mesh=unreal.load_asset("/Engine/BasicShapes/Sphere"),relative_scale3d=V(900,900,900),cast_shadow=False,affect_distance_field_lighting=False,affect_dynamic_indirect_lighting=False).set_material(0,A("Materials/M_Storm_Sky"))
b.comp("Sky",None).set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
await b.var("ShortestGap","Float",9.0,True,"Fewest seconds between lightning flashes.","Storm"); await b.var("LongestGap","Float",20.0,True,"Most seconds between lightning flashes.","Storm"); await b.var("BoltBrightness","Float",11.0,True,"How hard the lightning lights the street, in lux.","Storm")
await b.func("SetFlash"); await b.timeline("Flash"); await b.compile()
MPC='"/Game/StormCrew/Materials/MPC_Storm.MPC_Storm"'
await b.dsl(f'(fn `SetFlash` (params (Amount :type Float)) (`LightComponent.SetIntensity` (`self.Bolt`) (* Amount (`self.BoltBrightness`))) (`KismetMaterialLibrary.SetScalarParameterValue` {MPC} "Lightning" Amount))\n(event `Strike` (`KismetSystemLibrary.PrintString` "x"))'); await b.compile()
await b.dsl(f'''
(event `self.ReceiveBeginPlay` (`self.SetFlash` 0.0)
  (`GameplayStatics.PlaySound2D` {SND("S_Rain_Loop")} :`VolumeMultiplier` 0.55) (`GameplayStatics.PlaySound2D` {SND("S_Wind_Loop")} :`VolumeMultiplier` 0.45)
  (`KismetSystemLibrary.Delay` 4.0) (`self.Strike`))
(event `Strike`
  (bind (_fd _flash) (`Timeline|Flash` :!via `PlayFromStart`
    (tracks :length 1.1 (float `Amount` (0.0 0.0) (0.03 1.0) (0.09 0.15) (0.14 0.05) (0.19 0.8) (0.26 0.3) (0.33 0.55) (1.1 0.0)))
    (:`Update` (`self.SetFlash` _flash))
    (:`Finished`
      (`KismetSystemLibrary.Delay` (`KismetMathLibrary.RandomFloatInRange` 0.6 2.8))
      (`GameplayStatics.PlaySound2D` {SND("S_Thunder_Far")} :`VolumeMultiplier` (`KismetMathLibrary.RandomFloatInRange` 0.45 0.9) :`PitchMultiplier` (`KismetMathLibrary.RandomFloatInRange` 0.8 1.1))
      (`KismetSystemLibrary.Delay` (`KismetMathLibrary.RandomFloatInRange` (`self.ShortestGap`) (`self.LongestGap`)))
      (`self.Strike`)))))
'''); await b.compile(); o.append(b.finish())
"\n".join(o)
