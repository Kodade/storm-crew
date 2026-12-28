import unreal; TOOLS=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+"tools/unreal"
import sys, importlib
sys.path.insert(0,TOOLS)
import bplib
importlib.reload(bplib)
from bplib import BP,V,R,A,F
o=[]; AT=unreal.AssetToolsHelpers.get_asset_tools(); EAL=unreal.EditorAssetLibrary; I="/Game/StormCrew/Input"; SW=F+"/BP_PowerSwitch"
SND=lambda n: f'"/Game/StormCrew/Audio/{n}.{n}"'
def ia(n,t):
    p=I+"/"+n; a=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n,I,unreal.InputAction,unreal.InputAction_Factory()); a.set_editor_property("value_type",t); EAL.save_loaded_asset(a); return a
VT=unreal.InputActionValueType; mv=ia("IA_Move",VT.AXIS2D); lk=ia("IA_Look",VT.AXIS2D); us=ia("IA_Use",VT.BOOLEAN); fl=ia("IA_Flashlight",VT.BOOLEAN); jg=ia("IA_Jog",VT.BOOLEAN); ts=ia("IA_Test",VT.BOOLEAN); gr=ia("IA_Ground",VT.BOOLEAN)
p=I+"/IMC_Lineman"
c=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset("IMC_Lineman",I,unreal.InputMappingContext,unreal.InputMappingContext_Factory())
if True:
    c.unmap_all()
    def key(k): x=unreal.Key(); x.set_editor_property("key_name",k); return x
    neg=lambda **k:(lambda m:([m.set_editor_property(a,b) for a,b in k.items()],m)[1])(unreal.new_object(unreal.InputModifierNegate,c)); swz=lambda: unreal.new_object(unreal.InputModifierSwizzleAxis,c)
    for a,k,md in((mv,"D",[]),(mv,"A",[neg()]),(mv,"W",[swz()]),(mv,"S",[swz(),neg()]),(mv,"Gamepad_Left2D",[]),(lk,"Mouse2D",[neg(x=False,y=True,z=False)]),(lk,"Gamepad_Right2D",[]),(us,"E",[]),(us,"LeftMouseButton",[]),(us,"Gamepad_FaceButton_Bottom",[]),(ts,"T",[]),(ts,"Gamepad_FaceButton_Left",[]),(gr,"G",[]),(gr,"Gamepad_FaceButton_Right",[]),(jg,"LeftShift",[]),(jg,"Gamepad_LeftThumbstick",[]),(fl,"F",[]),(fl,"Gamepad_FaceButton_Top",[])):
        c.map_key(a,key(k))
        ms=c.get_editor_property("default_key_mappings"); l=ms.get_editor_property("mappings"); e=l[len(l)-1].copy(); e.set_editor_property("modifiers",md); l[len(l)-1]=e; ms.set_editor_property("mappings",l); c.set_editor_property("default_key_mappings",ms)
    EAL.save_loaded_asset(c)
c=unreal.load_asset(p); o.append("mappings "+str([(m.action.get_name(),str(m.key.get_editor_property("key_name")),len(m.modifiers)) for m in c.get_editor_property("default_key_mappings").get_editor_property("mappings")]))
# ---- on-screen prompt
W="UMGEditor.WidgetBlueprintEditorSubsystem."; wp="/Game/StormCrew/UI/WBP_Prompt"
if not EAL.does_asset_exist(wp):
    await call_tool(W+"CreateWidgetBlueprint",folderPath="/Game/StormCrew/UI",assetName="WBP_Prompt",parentClass=unreal.UserWidget); wb=unreal.load_asset(wp)
    await call_tool(W+"CreateAndAddWidget",widgetBlueprint=wb,widgetClass=unreal.CanvasPanel,widgetDisplayName="Root",parentWidget=None,childIndex=0)
wb=unreal.load_asset(wp)
info=await call_tool(W+"GetWidgets",widgetBlueprint=wb); o.append(str(info)[:600])
"\n".join(o)
