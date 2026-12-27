import unreal; TOOLS=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+"tools/unreal"
import sys, importlib
sys.path.insert(0,TOOLS)
import bplib
importlib.reload(bplib)
from bplib import BP,V,R,A,F
SND=lambda n: f'"/Game/StormCrew/Audio/{n}.{n}"'
o=[]; EAL=unreal.EditorAssetLibrary; W="UMGEditor.WidgetBlueprintEditorSubsystem."
b=await BP(call_tool,"BP_PowerSwitch").create(unreal.GridSwitch); u=b.comp("UseArea",unreal.BoxComponent,box_extent=V(95,70,95),relative_location=V(20,-20,95),hidden_in_game=True); u.set_collision_profile_name("Custom"); u.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY); u.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE); u.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY,unreal.CollisionResponseType.ECR_BLOCK)
w=b.comp("StopsYou",unreal.BoxComponent,box_extent=V(70,50,100),relative_location=V(80,-30,100),hidden_in_game=True); w.set_collision_profile_name("Custom"); w.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS); w.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE); w.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN,unreal.CollisionResponseType.ECR_BLOCK)  # so you walk up to the lever, not through it
await b.compile(); EAL.save_loaded_asset(b.bp)
# the two lines of text on screen
async def words(name,widget,first,size,y,wrap=None):
    p="/Game/StormCrew/UI/"+name
    if not EAL.does_asset_exist(p):
        await call_tool(W+"CreateWidgetBlueprint",folderPath="/Game/StormCrew/UI",assetName=name,parentClass=unreal.UserWidget); wb=unreal.load_asset(p)
        await call_tool(W+"CreateAndAddWidget",widgetBlueprint=wb,widgetClass=unreal.CanvasPanel,widgetDisplayName="Root",parentWidget=None,childIndex=0)
    wb=unreal.load_asset(p); inf=await call_tool(W+"GetWidgets",widgetBlueprint=wb); names=[x["widgetName"] for x in inf["widgets"]]
    if widget not in names:
        root=unreal.load_object(None,inf["widgets"][0]["widget"]["refPath"])
        await call_tool(W+"CreateAndAddWidget",widgetBlueprint=wb,widgetClass=unreal.TextBlock,widgetDisplayName=widget,parentWidget=root,childIndex=0); inf=await call_tool(W+"GetWidgets",widgetBlueprint=wb)
    t=unreal.load_object(None,[x for x in inf["widgets"] if x["widgetName"]==widget][0]["widget"]["refPath"])
    t.set_editor_property("text",unreal.Text(first)); fo=t.get_editor_property("font"); fo.set_editor_property("size",size); t.set_editor_property("font",fo); t.set_editor_property("shadow_offset",unreal.Vector2D(1,1)); t.set_editor_property("shadow_color_and_opacity",unreal.LinearColor(0,0,0,.8))
    await call_tool(W+"ToggleWidgetAsVariable",widgetBlueprint=wb,widget=t,bIsVariable=True)  # so BP_Lineman can change the words
    if wrap: t.set_editor_property("wrap_text_at",wrap); t.set_editor_property("justification",unreal.TextJustify.CENTER); t.set_editor_property("color_and_opacity",unreal.SlateColor(specified_color=unreal.LinearColor(1,.93,.78,1)))
    s=t.get_editor_property("slot"); s.set_anchors(unreal.Anchors(minimum=unreal.Vector2D(.5,y),maximum=unreal.Vector2D(.5,y))); s.set_alignment(unreal.Vector2D(.5,.5)); s.set_auto_size(True); s.set_position(unreal.Vector2D(0,0))
    await call_tool(W+"CompileWidgetBlueprint",widgetBlueprint=wb); EAL.save_loaded_asset(wb)
await words("WBP_Prompt","PromptText","",20,.74); await words("WBP_Speech","SpeechText","",18,.87,900)
# ---------------- the player
b=await BP(call_tool,"BP_Lineman").create(unreal.StormCrewCharacter)
b.comp("Camera",unreal.CameraComponent,relative_location=V(0,0,72),use_pawn_control_rotation=True,field_of_view=86.0)
b.comp("Wrist",unreal.SpringArmComponent,"Camera",target_arm_length=0.0,do_collision_test=False,enable_camera_rotation_lag=True,camera_rotation_lag_speed=11.0,relative_location=V(18,16,-22))
b.comp("Flashlight",unreal.SpotLightComponent,"Wrist",intensity_units=unreal.LightUnits.UNITLESS,use_inverse_squared_falloff=False,light_falloff_exponent=2.2,intensity=42.0,attenuation_radius=3000.0,inner_cone_angle=7.0,outer_cone_angle=24.0,source_radius=2.0,use_temperature=True,temperature=5600.0,cast_shadows=True,volumetric_scattering_intensity=1.2)
b.comp("Rain",unreal.StaticMeshComponent,"Camera",static_mesh=A("Town/SM_Rain"),cast_shadow=False,affect_distance_field_lighting=False).set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
cdo=unreal.get_default_object(b.bp.generated_class()); mvc=cdo.get_editor_property("character_movement"); mvc.set_editor_property("max_walk_speed",330.0); mvc.set_editor_property("max_acceleration",1100.0); mvc.set_editor_property("braking_deceleration_walking",1300.0)
await b.var("Stride","Float",0.0,cat="Walking"); await b.var("StrideLength","Float",150.0,True,"Centimetres walked between footsteps.","Walking")
await b.var("StepSounds","Array of SoundBase Object Reference",[A(f"Audio/S_Step_Wet_{k}") for k in(1,2,3,4)],True,"One of these plays at random for each step.","Walking")
U="/Game/StormCrew/UI/"; await b.var("PromptWidget",U+"WBP_Prompt Object Reference"); await b.var("SpeechWidget",U+"WBP_Speech Object Reference")
await b.var("WalkSpeed","Float",330.0,True,"Centimetres per second.","Walking"); await b.var("JogSpeed","Float",600.0,True,"Centimetres per second, holding Shift.","Walking")
b.defaults={**b.defaults,"shock_sound":A("Audio/S_Shock"),"says_at_start":unreal.Text("Dispatch: You're the only crew I've got tonight. Walk the street and see what's down before you throw that switch."),
 "says_after_shock":unreal.Text("Dispatch: You still with me? That street is switched on. Open the switch before you touch anything."),
 "says_after_generator_shock":unreal.Text("Dispatch: You still with me? If the switch is open and it bit you, somebody on that street is running a generator.")}
await b.compile()
await b.dsl(f'''
(event `self.ReceiveBeginPlay`
  (bind _pc (cast `PlayerController` (`self.GetController`)))
  (`EnhancedInputSubsystemInterface.AddMappingContext` :`self` (pcsubsystem `EnhancedInputLocalPlayerSubsystem` _pc) :`MappingContext` "/Game/StormCrew/Input/IMC_Lineman.IMC_Lineman" :`Priority` 0)
  (set `self.PromptWidget` (`|CreateWidget` :`Class` "/Game/StormCrew/UI/WBP_Prompt.WBP_Prompt_C" :`OwningPlayer` _pc))
  (`UserWidget.AddToViewport` :`self` (`self.PromptWidget`))
  (set `self.SpeechWidget` (`|CreateWidget` :`Class` "/Game/StormCrew/UI/WBP_Speech.WBP_Speech_C" :`OwningPlayer` _pc))
  (`UserWidget.AddToViewport` :`self` (`self.SpeechWidget`)))
(event `self.ShowPrompt` (params (Text))
  (if (`KismetSystemLibrary.IsValid` (`self.PromptWidget`)) (`TextBlock.SetText` (`{U}WBP_Prompt.PromptText` (`self.PromptWidget`)) Text)))
(event `self.ShowLine` (params (Text))
  (if (`KismetSystemLibrary.IsValid` (`self.SpeechWidget`))
    (`TextBlock.SetText` (`{U}WBP_Speech.SpeechText` (`self.SpeechWidget`)) Text)
    (if (not (`KismetTextLibrary.TextIsEmpty` Text)) (`GameplayStatics.PlaySound2D` {SND("S_Radio")} :`VolumeMultiplier` 0.6))))
(event `self.ReceiveTick` (params (DeltaSeconds))
  (set `self.Stride` (+ (`self.Stride`) (* (`KismetMathLibrary.VSizeXY` (`self.GetVelocity`)) DeltaSeconds)))
  (`SceneComponent.K2_SetRelativeLocation` :`self` (`self.Camera`) :`NewLocation` (`KismetMathLibrary.MakeVector` 0.0 0.0 (+ 72.0 (* 2.4 (`KismetMathLibrary.Sin` (* 3.14159 (/ (`self.Stride`) (`self.StrideLength`))))))))
  (if (> (`self.Stride`) (`self.StrideLength`))
    (set `self.Stride` 0.0)
    (`GameplayStatics.PlaySound2D` (`KismetArrayLibrary.Array_Get` (`self.StepSounds`) (`KismetMathLibrary.RandomIntegerInRange` 0 3)) :`VolumeMultiplier` 0.35 :`PitchMultiplier` (`KismetMathLibrary.RandomFloatInRange` 0.9 1.1))))
(event `EnhancedInput|/Game/StormCrew/Input/IA_Move`
  (:`Triggered` (bind (_x _y) (`KismetMathLibrary.BreakVector2D` ActionValue))
    (`Pawn.AddMovementInput` :`WorldDirection` (`Actor.GetActorForwardVector`) :`ScaleValue` _y)
    (`Pawn.AddMovementInput` :`WorldDirection` (`Actor.GetActorRightVector`) :`ScaleValue` _x)))
(event `EnhancedInput|/Game/StormCrew/Input/IA_Look`
  (:`Triggered` (bind (_x _y) (`KismetMathLibrary.BreakVector2D` ActionValue)) (`Pawn.AddControllerYawInput` :`Val` _x) (`Pawn.AddControllerPitchInput` :`Val` _y)))
(event `EnhancedInput|/Game/StormCrew/Input/IA_Use`
  (:`Started` (`self.UseWhatIsLookedAt`)))
(event `EnhancedInput|/Game/StormCrew/Input/IA_Jog`
  (:`Started` (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) (`self.JogSpeed`)))
  (:`Completed` (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) (`self.WalkSpeed`))))
(event `EnhancedInput|/Game/StormCrew/Input/IA_Flashlight`
  (:`Started` (`SceneComponent.ToggleVisibility` :`self` (`self.Flashlight`))))
'''); await b.compile(); o.append(b.finish())
g=await BP(call_tool,"BP_StormCrewGameMode").create(unreal.GameModeBase); g.defaults={"default_pawn_class":b.bp.generated_class()}; await g.compile(); o.append(g.finish())
"\n".join(o)
