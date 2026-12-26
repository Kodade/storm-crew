import unreal; TOOLS=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+"tools/unreal"
import sys, importlib
sys.path.insert(0,TOOLS)
import bplib
importlib.reload(bplib)
from bplib import BP,V,R,A,F
SND=lambda n: f'"/Game/StormCrew/Audio/{n}.{n}"'
o=[]; EAL=unreal.EditorAssetLibrary; SW=F+"/BP_PowerSwitch"; W="UMGEditor.WidgetBlueprintEditorSubsystem."
b=await BP(call_tool,"BP_PowerSwitch").create(unreal.Actor); u=b.comp("UseArea",unreal.BoxComponent,box_extent=V(95,70,95),relative_location=V(20,-20,95),hidden_in_game=True); u.set_collision_profile_name("Custom"); u.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY); u.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE); u.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY,unreal.CollisionResponseType.ECR_BLOCK)
w=b.comp("StopsYou",unreal.BoxComponent,box_extent=V(70,50,100),relative_location=V(80,-30,100),hidden_in_game=True); w.set_collision_profile_name("Custom"); w.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS); w.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE); w.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN,unreal.CollisionResponseType.ECR_BLOCK)  # so you walk up to the lever, not through it
await b.compile(); EAL.save_loaded_asset(b.bp)
# prompt widget
wb=unreal.load_asset("/Game/StormCrew/UI/WBP_Prompt"); inf=await call_tool(W+"GetWidgets",widgetBlueprint=wb); names=[x["widgetName"] for x in inf["widgets"]]
if "PromptText" not in names:
    root=unreal.load_object(None,inf["widgets"][0]["widget"]["refPath"])
    await call_tool(W+"CreateAndAddWidget",widgetBlueprint=wb,widgetClass=unreal.TextBlock,widgetDisplayName="PromptText",parentWidget=root,childIndex=0); inf=await call_tool(W+"GetWidgets",widgetBlueprint=wb)
t=unreal.load_object(None,[x for x in inf["widgets"] if x["widgetName"]=="PromptText"][0]["widget"]["refPath"])
t.set_editor_property("text",unreal.Text("E   Throw the switch")); fo=t.get_editor_property("font"); fo.set_editor_property("size",20); t.set_editor_property("font",fo); t.set_editor_property("shadow_offset",unreal.Vector2D(1,1)); t.set_editor_property("shadow_color_and_opacity",unreal.LinearColor(0,0,0,.8))
s=t.get_editor_property("slot"); s.set_anchors(unreal.Anchors(minimum=unreal.Vector2D(.5,.80),maximum=unreal.Vector2D(.5,.80))); s.set_alignment(unreal.Vector2D(.5,.5)); s.set_auto_size(True); s.set_position(unreal.Vector2D(0,0))
await call_tool(W+"CompileWidgetBlueprint",widgetBlueprint=wb); EAL.save_loaded_asset(wb)
# ---------------- the player
b=await BP(call_tool,"BP_Lineman").create(unreal.Character)
b.comp("Camera",unreal.CameraComponent,relative_location=V(0,0,72),use_pawn_control_rotation=True,field_of_view=86.0)
b.comp("Wrist",unreal.SpringArmComponent,"Camera",target_arm_length=0.0,do_collision_test=False,enable_camera_rotation_lag=True,camera_rotation_lag_speed=11.0,relative_location=V(18,16,-22))
b.comp("Flashlight",unreal.SpotLightComponent,"Wrist",intensity_units=unreal.LightUnits.UNITLESS,use_inverse_squared_falloff=False,light_falloff_exponent=2.2,intensity=42.0,attenuation_radius=3000.0,inner_cone_angle=7.0,outer_cone_angle=24.0,source_radius=2.0,use_temperature=True,temperature=5600.0,cast_shadows=True,volumetric_scattering_intensity=1.2)
b.comp("Rain",unreal.StaticMeshComponent,"Camera",static_mesh=A("Town/SM_Rain"),cast_shadow=False,affect_distance_field_lighting=False).set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
cdo=unreal.get_default_object(b.bp.generated_class()); mvc=cdo.get_editor_property("character_movement"); mvc.set_editor_property("max_walk_speed",330.0); mvc.set_editor_property("max_acceleration",1100.0); mvc.set_editor_property("braking_deceleration_walking",1300.0)
await b.var("Stride","Float",0.0,cat="Walking"); await b.var("StrideLength","Float",150.0,True,"Centimetres walked between footsteps.","Walking")
await b.var("StepSounds","Array of SoundBase Object Reference",[A(f"Audio/S_Step_Wet_{k}") for k in(1,2,3,4)],True,"One of these plays at random for each step.","Walking")
await b.var("Prompt","UserWidget Object Reference"); await b.var("LookedAt",f"{SW} Object Reference",tip="The switch in front of the player, if there is one in reach.")
await b.func("LookForSwitch"); await b.compile()
await b.dsl(f'''
(fn `LookForSwitch`
  (bind _from (`SceneComponent.K2_GetComponentLocation` (`self.Camera`)))
  (bind (_hit _ok) (`KismetSystemLibrary.LineTraceSingle` :`Start` _from :`End` (+ _from (* (`SceneComponent.GetForwardVector` (`self.Camera`)) 280.0)) :`bIgnoreSelf` true))
  (bind (_h1 _h2 _h3 _h4 _h5 _h6 _h7 _h8 _h9 _actor) (`GameplayStatics.BreakHitResult` _hit))
  (bind (_switch _found) (cast `{SW}` _actor :!pure true))
  (set `self.LookedAt` _switch)
  (if (`KismetSystemLibrary.IsValid` (`self.LookedAt`))
    (`Widget.SetVisibility` (`self.Prompt`) (select `bool` (`{SW}.bBusy` (`self.LookedAt`)) :`false` (enumliteral `ESlateVisibility` "HitTestInvisible") :`true` (enumliteral `ESlateVisibility` "Hidden")))
   (else (`Widget.SetVisibility` (`self.Prompt`) "Hidden"))))
''')
await b.dsl(f'''
(event `self.ReceiveBeginPlay`
  (bind _pc (cast `PlayerController` (`self.GetController`)))
  (`EnhancedInputSubsystemInterface.AddMappingContext` :`self` (pcsubsystem `EnhancedInputLocalPlayerSubsystem` _pc) :`MappingContext` "/Game/StormCrew/Input/IMC_Lineman.IMC_Lineman" :`Priority` 0)
  (set `self.Prompt` (`|CreateWidget` :`Class` "/Game/StormCrew/UI/WBP_Prompt.WBP_Prompt_C" :`OwningPlayer` _pc))
  (`UserWidget.AddToViewport` :`self` (`self.Prompt`)))
(event `self.ReceiveTick` (params (DeltaSeconds))
  (set `self.Stride` (+ (`self.Stride`) (* (`KismetMathLibrary.VSizeXY` (`self.GetVelocity`)) DeltaSeconds)))
  (`SceneComponent.K2_SetRelativeLocation` :`self` (`self.Camera`) :`NewLocation` (`KismetMathLibrary.MakeVector` 0.0 0.0 (+ 72.0 (* 2.4 (`KismetMathLibrary.Sin` (* 3.14159 (/ (`self.Stride`) (`self.StrideLength`))))))))
  (if (> (`self.Stride`) (`self.StrideLength`))
    (set `self.Stride` 0.0)
    (`GameplayStatics.PlaySound2D` (`KismetArrayLibrary.Array_Get` (`self.StepSounds`) (`KismetMathLibrary.RandomIntegerInRange` 0 3)) :`VolumeMultiplier` 0.35 :`PitchMultiplier` (`KismetMathLibrary.RandomFloatInRange` 0.9 1.1)))
  (if (`KismetSystemLibrary.IsValid` (`self.Prompt`)) (`self.LookForSwitch`)))
(event `EnhancedInput|/Game/StormCrew/Input/IA_Move`
  (:`Triggered` (bind (_x _y) (`KismetMathLibrary.BreakVector2D` ActionValue))
    (`Pawn.AddMovementInput` :`WorldDirection` (`Actor.GetActorForwardVector`) :`ScaleValue` _y)
    (`Pawn.AddMovementInput` :`WorldDirection` (`Actor.GetActorRightVector`) :`ScaleValue` _x)))
(event `EnhancedInput|/Game/StormCrew/Input/IA_Look`
  (:`Triggered` (bind (_x _y) (`KismetMathLibrary.BreakVector2D` ActionValue)) (`Pawn.AddControllerYawInput` :`Val` _x) (`Pawn.AddControllerPitchInput` :`Val` _y)))
(event `EnhancedInput|/Game/StormCrew/Input/IA_Use`
  (:`Started` (if (`KismetSystemLibrary.IsValid` (`self.LookedAt`)) (`{SW}.Interact` (`self.LookedAt`)))))
(event `EnhancedInput|/Game/StormCrew/Input/IA_Flashlight`
  (:`Started` (`SceneComponent.ToggleVisibility` :`self` (`self.Flashlight`))))
'''); await b.compile(); o.append(b.finish())
g=await BP(call_tool,"BP_StormCrewGameMode").create(unreal.GameModeBase); g.defaults={"default_pawn_class":b.bp.generated_class()}; await g.compile(); o.append(g.finish())
"\n".join(o)
