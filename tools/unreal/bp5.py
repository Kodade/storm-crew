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
    t.set_editor_property("text",unreal.Text(first)); fo=t.get_editor_property("font"); fo.set_editor_property("size",size); ol=fo.get_editor_property("outline_settings"); ol.set_editor_property("outline_size",2); ol.set_editor_property("outline_color",unreal.LinearColor(0,0,0,.75)); fo.set_editor_property("outline_settings",ol); t.set_editor_property("font",fo); t.set_editor_property("shadow_offset",unreal.Vector2D(1,1)); t.set_editor_property("shadow_color_and_opacity",unreal.LinearColor(0,0,0,.8))
    await call_tool(W+"ToggleWidgetAsVariable",widgetBlueprint=wb,widget=t,bIsVariable=True)  # so BP_Lineman can change the words
    if wrap: t.set_editor_property("wrap_text_at",wrap); t.set_editor_property("justification",unreal.TextJustify.CENTER); t.set_editor_property("color_and_opacity",unreal.SlateColor(specified_color=unreal.LinearColor(1,.93,.78,1)))
    s=t.get_editor_property("slot"); s.set_anchors(unreal.Anchors(minimum=unreal.Vector2D(.5,y),maximum=unreal.Vector2D(.5,y))); s.set_alignment(unreal.Vector2D(.5,.5)); s.set_auto_size(True); s.set_position(unreal.Vector2D(0,0))
    await call_tool(W+"CompileWidgetBlueprint",widgetBlueprint=wb); EAL.save_loaded_asset(wb)
await words("WBP_Prompt","PromptText","",20,.72,1200); await words("WBP_Speech","SpeechText","",18,.87,900)
# a thin bar that fills while you hold the key
wb=unreal.load_asset("/Game/StormCrew/UI/WBP_Prompt"); inf=await call_tool(W+"GetWidgets",widgetBlueprint=wb)
if "WorkBar" not in [x["widgetName"] for x in inf["widgets"]]:
    await call_tool(W+"CreateAndAddWidget",widgetBlueprint=wb,widgetClass=unreal.ProgressBar,widgetDisplayName="WorkBar",parentWidget=unreal.load_object(None,inf["widgets"][0]["widget"]["refPath"]),childIndex=1); inf=await call_tool(W+"GetWidgets",widgetBlueprint=wb)
t=unreal.load_object(None,[x for x in inf["widgets"] if x["widgetName"]=="WorkBar"][0]["widget"]["refPath"]); await call_tool(W+"ToggleWidgetAsVariable",widgetBlueprint=wb,widget=t,bIsVariable=True)
t.set_editor_property("percent",0.0); t.set_editor_property("fill_color_and_opacity",unreal.LinearColor(1,.62,.12,1)); t.set_editor_property("render_opacity",0.0)
s=t.get_editor_property("slot"); s.set_anchors(unreal.Anchors(minimum=unreal.Vector2D(.5,.72),maximum=unreal.Vector2D(.5,.72))); s.set_alignment(unreal.Vector2D(.5,.5)); s.set_auto_size(False); s.set_size(unreal.Vector2D(280,7)); s.set_position(unreal.Vector2D(0,0))
await call_tool(W+"CompileWidgetBlueprint",widgetBlueprint=wb); assert EAL.save_loaded_asset(wb)
# ---------------- the player
b=await BP(call_tool,"BP_Lineman").create(unreal.StormCrewCharacter)
b.comp("Camera",unreal.CameraComponent,relative_location=V(0,0,72),use_pawn_control_rotation=True,field_of_view=86.0)
b.comp("Wrist",unreal.SpringArmComponent,"Camera",target_arm_length=0.0,do_collision_test=False,enable_camera_rotation_lag=True,camera_rotation_lag_speed=11.0,relative_location=V(18,16,-22))
b.comp("Flashlight",unreal.SpotLightComponent,"Wrist",intensity_units=unreal.LightUnits.UNITLESS,use_inverse_squared_falloff=False,light_falloff_exponent=2.2,intensity=42.0,attenuation_radius=3000.0,inner_cone_angle=7.0,outer_cone_angle=24.0,source_radius=2.0,use_temperature=True,temperature=5600.0,cast_shadows=True,volumetric_scattering_intensity=1.2)
b.comp("Rain",unreal.StaticMeshComponent,"Camera",static_mesh=A("Town/SM_Rain"),cast_shadow=False,affect_distance_field_lighting=False).set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
# the tool in your hands. It hangs off its own arm so it trails a little when you turn. PoseTool in C++ moves it.
b.comp("Shoulder",unreal.SpringArmComponent,"Camera",target_arm_length=0.0,do_collision_test=False,enable_camera_rotation_lag=True,camera_rotation_lag_speed=22.0)
def held(n,parent,mesh=None):
    c=b.comp(n,unreal.StaticMeshComponent,parent,static_mesh=mesh,cast_shadow=False,affect_distance_field_lighting=False,affect_dynamic_indirect_lighting=False); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); return c
b.comp("Tool",unreal.SceneComponent,"Shoulder",visible=False); held("InHands","Tool"); held("Pole","Tool",A("Tools/SM_Stick_Pole")); held("Tip","Tool").set_editor_property("relative_scale3d",V(1.6,1.6,1.6)); held("Sawdust","Tool",A("Town/SM_Sparks")).set_material(0,A("Materials/M_Sawdust")); b.comp("Sawdust",None,relative_location=V(46,-3,0))
b.comp("TesterLight",unreal.PointLightComponent,"Tip",intensity=0.0,intensity_units=unreal.LightUnits.LUMENS,attenuation_radius=260.0,cast_shadows=False,relative_location=V(-12,0,8))
b.comp("ToolSound",unreal.AudioComponent,"Camera",auto_activate=False,volume_multiplier=.8)
cdo=unreal.get_default_object(b.bp.generated_class()); mvc=cdo.get_editor_property("character_movement"); mvc.set_editor_property("max_walk_speed",330.0); mvc.set_editor_property("max_acceleration",1100.0); mvc.set_editor_property("braking_deceleration_walking",1300.0)
await b.var("Stride","Float",0.0,cat="Walking"); await b.var("StrideLength","Float",150.0,True,"Centimetres walked between footsteps.","Walking")
await b.var("StepSounds","Array of SoundBase Object Reference",[A(f"Audio/S_Step_Wet_{k}") for k in(1,2,3,4)],True,"One of these plays at random for each step.","Walking")
U="/Game/StormCrew/UI/"; await b.var("PromptWidget",U+"WBP_Prompt Object Reference"); await b.var("SpeechWidget",U+"WBP_Speech Object Reference")
await b.var("WalkSpeed","Float",330.0,True,"Centimetres per second.","Walking"); await b.var("JogSpeed","Float",600.0,True,"Centimetres per second, holding Shift.","Walking")
def look(hands,tip,out,work,at,turn=(0,0,0),shake=.1,dust=False):
    t=unreal.ToolLook()
    for k,v in dict(hands=A("Tools/"+hands),on_stick=A("Tools/"+tip) if tip else None,out_sound=A("Audio/"+out) if out else None,work_sound=A("Audio/"+work) if work else None,hold_at=V(*at),turned=R(*turn),shake=shake,throws_sawdust=dust).items(): t.set_editor_property(k,v)
    return t
CT=unreal.CrewTool; ST=(44,17,-25)
tools={CT.TESTER:look("SM_Hands_Stick","SM_Tip_Tester","S_Stick_Out",None,ST),CT.GROUNDS:look("SM_Hands_Stick","SM_Tip_Clamp","S_Stick_Out",None,ST),CT.FUSE_STICK:look("SM_Hands_Stick","SM_Tip_Fuse","S_Stick_Out",None,ST,shake=.25),CT.HOOK:look("SM_Hands_Stick","SM_Tip_Hook","S_Stick_Out",None,ST,shake=.6),
 CT.SAW:look("SM_Hands_Saw",None,"S_Saw_Start","S_Saw_Loop",(58,33,-33),(3,-27,-14),.35,True),CT.SPLICER:look("SM_Hands_Splicer",None,None,"S_Crimp_Loop",(44,4,-27),(-4,-2,0),.12)}
W_=lambda **k:{a:unreal.Text(v) for a,v in k.items()}
b.defaults={**b.defaults,"tools":tools,**W_(controls_at_start="W A S D  Walk      Shift  Jog      F  Flashlight",test_prompt="T   Test it",ground_prompt="G   Ground it",tested_live="LIVE",tested_dead="DEAD",
 says_at_first_problem="Dispatch: That's one of them. It's hot until you prove it's dead. Test it.",says_at_first_dead="Dispatch: It's dead right now. Ground it and it stays dead.",
 says_at_first_grounded_fix="Dispatch: Take your grounds with you. If they're on when you throw the switch, it won't hold.",
 says_when_live="Dispatch: That's live. Open the switch before you touch it.",says_when_live_from_generator="Dispatch: Live, with the switch open? Somebody's running a generator. Listen for it."),"shock_sound":A("Audio/S_Shock"),"says_at_start":unreal.Text("Dispatch: You're the only crew I've got tonight. Walk the street and see what's down before you throw that switch."),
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
(event `self.TakeOut` (params (InHands) (OnStick) (OutSound) (WorkSound) (bSawdust))
  (`StaticMeshComponent.SetStaticMesh` (`self.InHands`) InHands)
  (`StaticMeshComponent.SetStaticMesh` (`self.Tip`) OnStick)
  (`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.Tip`) 0 0.0)
  (`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.Sawdust`) 0 (select `bool` bSawdust :`false` 0.0 :`true` 1.0))
  (`GameplayStatics.PlaySound2D` OutSound :`VolumeMultiplier` 0.6)
  (if (`KismetSystemLibrary.IsValid` WorkSound)
    (`AudioComponent.SetSound` (`self.ToolSound`) WorkSound)
    (`AudioComponent.FadeIn` :`self` (`self.ToolSound`) :`FadeInDuration` 0.25 :`FadeVolumeLevel` 1.0)))
(event `self.PutAway` (params (bFinished))
  (`AudioComponent.FadeOut` :`self` (`self.ToolSound`) :`FadeOutDuration` 0.12 :`FadeVolumeLevel` 0.0)
  (`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.Sawdust`) 0 0.0)
  (`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.Tip`) 0 0.0)
  (`LightComponent.SetIntensity` (`self.TesterLight`) 0.0)
  (`Widget.SetRenderScale` (`{U}WBP_Prompt.PromptText` (`self.PromptWidget`)) (`KismetMathLibrary.MakeVector2D` 1.0 1.0)))
(event `self.TesterSays` (params (bLive))
  (`PrimitiveComponent.SetCustomPrimitiveDataFloat` (`self.Tip`) 0 (select `bool` bLive :`false` 2.0 :`true` 1.0))
  (`LightComponent.SetLightColor` :`self` (`self.TesterLight`) :`NewLightColor` (`KismetMathLibrary.SelectColor` (`KismetMathLibrary.MakeColor` 1.0 0.03 0.02 1.0) (`KismetMathLibrary.MakeColor` 0.05 1.0 0.25 1.0) bLive))
  (`LightComponent.SetIntensity` (`self.TesterLight`) (* (select `bool` bLive :`false` 500.0 :`true` 1600.0) (`KismetMathLibrary.FClamp` (/ (`self.ToolReach`) 700.0) 0.08 1.0)))
  (`Widget.SetRenderScale` (`{U}WBP_Prompt.PromptText` (`self.PromptWidget`)) (`KismetMathLibrary.MakeVector2D` 1.7 1.7))
  (if bLive (`GameplayStatics.PlaySound2D` {SND("S_Tester_Live")} :`VolumeMultiplier` 0.7) (else (`GameplayStatics.PlaySound2D` {SND("S_Tester_Dead")} :`VolumeMultiplier` 0.7))))
(event `self.ShowPrompt` (params (Text))
  (if (`KismetSystemLibrary.IsValid` (`self.PromptWidget`)) (`TextBlock.SetText` (`{U}WBP_Prompt.PromptText` (`self.PromptWidget`)) Text)))
(event `self.ShowLine` (params (Text))
  (if (`KismetSystemLibrary.IsValid` (`self.SpeechWidget`))
    (`TextBlock.SetText` (`{U}WBP_Speech.SpeechText` (`self.SpeechWidget`)) Text)
    (if (not (`KismetTextLibrary.TextIsEmpty` Text)) (`GameplayStatics.PlaySound2D` {SND("S_Radio")} :`VolumeMultiplier` 0.6))))
(event `self.ReceiveTick` (params (DeltaSeconds))
  (`StormCrewCharacter.PoseTool` (`self.Tool`) (`self.Pole`) (`self.Tip`))
  (if (`KismetSystemLibrary.IsValid` (`self.PromptWidget`))
    (`ProgressBar.SetPercent` (`{U}WBP_Prompt.WorkBar` (`self.PromptWidget`)) (`self.JobDone`))
    (`Widget.SetRenderOpacity` (`{U}WBP_Prompt.WorkBar` (`self.PromptWidget`)) (select `bool` (`self.ShowsProgress`) :`false` 0.0 :`true` 1.0)))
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
  (:`Started` (`self.StartUsing`))
  (:`Completed` (`self.StopUsing`)))
(event `EnhancedInput|/Game/StormCrew/Input/IA_Test`
  (:`Started` (`self.Test`)))
(event `EnhancedInput|/Game/StormCrew/Input/IA_Ground`
  (:`Started` (`self.Ground`)))
(event `EnhancedInput|/Game/StormCrew/Input/IA_Jog`
  (:`Started` (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) (`self.JogSpeed`)))
  (:`Completed` (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) (`self.WalkSpeed`))))
(event `EnhancedInput|/Game/StormCrew/Input/IA_Flashlight`
  (:`Started` (`SceneComponent.ToggleVisibility` :`self` (`self.Flashlight`))))
'''); await b.compile(); o.append(b.finish())
g=await BP(call_tool,"BP_StormCrewGameMode").create(unreal.GameModeBase); g.defaults={"default_pawn_class":b.bp.generated_class()}; await g.compile(); o.append(g.finish())
"\n".join(o)
