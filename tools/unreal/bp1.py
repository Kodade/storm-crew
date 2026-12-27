import unreal; TOOLS=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+"tools/unreal"
import sys, importlib
sys.path.insert(0,TOOLS)
import bplib
importlib.reload(bplib)
from bplib import BP,V,R,A,F
o=[]
AT=unreal.AssetToolsHelpers.get_asset_tools()
def atten(n,inner,fall):
    p="/Game/StormCrew/Audio/"+n; a=unreal.load_asset(p) if unreal.EditorAssetLibrary.does_asset_exist(p) else AT.create_asset(n,"/Game/StormCrew/Audio",unreal.SoundAttenuation,unreal.SoundAttenuationFactory())
    st=a.get_editor_property("attenuation"); st.set_editor_property("attenuation_shape_extents",V(inner,0,0)); st.set_editor_property("falloff_distance",fall); st.set_editor_property("distance_algorithm",unreal.AttenuationDistanceModel.NATURAL_SOUND); a.set_editor_property("attenuation",st); unreal.EditorAssetLibrary.save_loaded_asset(a)
atten("SA_Street",400,9000); atten("SA_Near",120,1800)
b=await BP(call_tool,"BP_Powered").create(unreal.GridPart)
b.comp("Body",unreal.StaticMeshComponent,static_mesh=None,relative_location=V(0,0,0),relative_scale3d=V(1,1,1),cast_shadow=True)
b.comp("Lamp",unreal.PointLightComponent,relative_location=V(0,0,0),light_color=unreal.Color(255,255,255,255),intensity=0.0,intensity_units=unreal.LightUnits.LUMENS,attenuation_radius=900.0,source_radius=6.0,cast_shadows=False,use_temperature=True,temperature=2900.0)
b.comp("Spill",unreal.SpotLightComponent,relative_location=V(0,0,0),relative_rotation=R(0,0),volumetric_scattering_intensity=1.0,intensity=0.0,intensity_units=unreal.LightUnits.LUMENS,attenuation_radius=1600.0,inner_cone_angle=20.0,outer_cone_angle=70.0,source_radius=20.0,cast_shadows=False,use_temperature=True,temperature=3000.0)
b.comp("Hum",unreal.AudioComponent,auto_activate=False,sound=None,relative_location=V(0,0,0),volume_multiplier=1.0,pitch_multiplier=1.0)
await b.var("PowerLevel","Float",0.0,tip="How much power is reaching this right now. 0 is dark, 1 is fully lit.",cat="Power")
await b.var("bPowered","Boolean",False,cat="Power")
await b.var("bStreetLight","Boolean",False,True,"Street lights strike and warm up slowly. Houses pop on.","Power")
await b.var("LampBrightness","Float",900.0,True,"Brightness of the porch or street bulb, in lumens.","Power")
await b.var("SpillBrightness","Float",1500.0,True,"Brightness of the light falling on the ground, in lumens.","Power")
await b.var("PreviewPower","Float",0.0,True,"Only for the editor: set to 1 to see it lit without playing.","Power")
await b.var("OnSound","SoundBase Object Reference",None,True,"Played when the power comes back.","Power")
b.defaults={**b.defaults,"kind":unreal.GridKind.LOAD}
await b.func("SetPowerLevel"); await b.timeline("Flicker"); await b.timeline("Blink")
await b.compile()
await b.dsl('''
(fn `SetPowerLevel` (params (Level :type Float))
  (set `self.PowerLevel` Level)
  (`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.Body`) 0 Level)
  (`LightComponent.SetIntensity` (`self.Lamp`) (* Level (`self.LampBrightness`)))
  (`LightComponent.SetIntensity` (`self.Spill`) (* Level (`self.SpillBrightness`))))
(fn `UserConstructionScript` (`self.SetPowerLevel` (`self.PreviewPower`)))
(event `self.ReceiveBeginPlay` (`self.SetPowerLevel` 0.0))
(event `self.PowerOn`
  (if (not (`self.bPowered`))
    (set `self.bPowered` true)
    (`GameplayStatics.PlaySoundAtLocation` (`self.OnSound`) (`SceneComponent.K2_GetComponentLocation` (`self.Lamp`)) :`AttenuationSettings` "/Game/StormCrew/Audio/SA_Street.SA_Street")
    (`AudioComponent.FadeIn` :`self` (`self.Hum`) :`FadeInDuration` 1.5 :`FadeVolumeLevel` 1.0)
    (bind (_direction _house _street) (`Timeline|Flicker` :!via `PlayFromStart`
      (tracks :length 2.6
        (float `House` (0.0 0.0) (0.04 0.9) (0.10 0.12) (0.24 0.06) (0.29 1.2) (0.40 0.75) (0.55 1.0) (2.6 1.0))
        (float `Street` (0.0 0.0) (0.03 0.55) (0.08 0.0) (0.19 0.0) (0.22 0.75) (0.29 0.04) (0.40 0.06) (0.45 0.42) (1.0 0.5) (2.6 1.0)))
      (:`Update` (`self.SetPowerLevel` (select `bool` (`self.bStreetLight`) :`false` _house :`true` _street)))))))
(event `self.FlashOnce`
  (if (not (`self.bPowered`))
    (bind (_bd _blink) (`Timeline|Blink` :!via `PlayFromStart`
      (tracks :length 0.6 (float `Level` (0.0 0.0) (0.03 1.1) (0.08 0.3) (0.14 0.9) (0.30 0.8) (0.36 1.5) (0.42 0.15) (0.6 0.0)))
      (:`Update` (`self.SetPowerLevel` _blink))))))
(event `self.PowerOff`
  (if (`self.bPowered`)
    (set `self.bPowered` false)
    (`TimelineComponent.Stop` (`self.Flicker`))
    (`AudioComponent.FadeOut` :`self` (`self.Hum`) :`FadeOutDuration` 0.25 :`FadeVolumeLevel` 0.0)
    (`self.SetPowerLevel` 0.0)))
''')
await b.compile(); o.append(b.finish())
"\n".join(o)
