import unreal, builtins
EAL=unreal.EditorAssetLibrary; F="/Game/StormCrew/Blueprints"
BT="BlueprintToolsets.BlueprintToolset."; DT="BlueprintToolsets.BlueprintDslToolset."
V=unreal.Vector; R=lambda p,y,r=0: unreal.Rotator(r,p,y)
A=lambda p: unreal.load_asset("/Game/StormCrew/"+p)
class BP:
    def __init__(s,call,name): s.call=call; s.name=name; s.path=F+"/"+name; s.log=[name]
    async def create(s,parent):
        if EAL.does_asset_exist(s.path): s.bp=unreal.load_asset(s.path); s.new=False
        else: await s.call(BT+"Create",folderPath=F,assetName=s.name,assetType=parent); s.bp=unreal.load_asset(s.path); s.new=True
        s.sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); s.lib=unreal.SubobjectDataBlueprintFunctionLibrary; return s
    def comps(s):
        d={}
        for h in s.sds.k2_gather_subobject_data_for_blueprint(s.bp):
            x=s.sds.k2_find_subobject_data_from_handle(h); d[str(s.lib.get_variable_name(x))]=(h,s.lib.get_object_for_blueprint(x,s.bp) or s.lib.get_associated_object(x))
        return d
    def comp(s,name,cls,parent=None,**props):
        c=s.comps()
        if name not in c:
            p=unreal.AddNewSubobjectParams(); hs=s.sds.k2_gather_subobject_data_for_blueprint(s.bp); p.set_editor_property("parent_handle",c[parent][0] if parent else hs[0]); p.set_editor_property("new_class",cls); p.set_editor_property("blueprint_context",s.bp)
            h,why=s.sds.add_new_subobject(p); assert not str(why),str(why)
            s.sds.rename_subobject(h,unreal.Text(name)); c=s.comps()
        o=c[name][1]
        for k,v in props.items():
            try: o.set_editor_property(k,v)
            except Exception as e: s.log.append(f"  ! {name}.{k}: {str(e)[:160]}")
        return o
    async def var(s,name,typ,default=None,edit=False,tip=None,cat=None):
        have=[str(x) for x in unreal.BlueprintEditorLibrary.list_member_variable_names(s.bp)] if hasattr(unreal.BlueprintEditorLibrary,"list_member_variable_names") else []
        if name not in have:
            try: await s.call(BT+"AddVariable",blueprint=s.bp,variableName=name,typeName=typ)
            except Exception as e:
                if "exist" not in str(e): raise
        if edit: await s.call(BT+"SetVariableInstanceEditable",blueprint=s.bp,variableName=name,bInstanceEditable=True)
        if tip: await s.call(BT+"SetVariableTooltip",blueprint=s.bp,variableName=name,tooltip=tip)
        if cat: await s.call(BT+"SetVariableCategory",blueprint=s.bp,variableName=name,category=cat)
        if default is not None: s.defaults=getattr(s,"defaults",{}); s.defaults[name]=default
    async def graphs(s): return str(await s.call(BT+"ListGraphs",blueprint=s.bp))
    async def func(s,name):
        if name not in await s.graphs(): await s.call(BT+"AddFunctionGraph",blueprint=s.bp,graphName=name)
    async def timeline(s,name):
        if unreal.find_object(None,s.path+"."+s.name+"_C:"+name+"_Template"): return
        g=unreal.BlueprintEditorLibrary.find_event_graph(s.bp)
        try: await s.call(BT+"AddTimeline",blueprint=s.bp,graph=g,name=name)
        except Exception as e:
            if "exist" not in str(e) and "unique" not in str(e) and "already" not in str(e): raise
    async def compile(s): s.log.append(" compile "+str(await s.call(BT+"CompileBlueprint",blueprint=s.bp)))
    async def dsl(s,text): 
        r=await s.call(DT+"Write",assetPath=s.path,dsl=text); w=r.get("warnings",None) if hasattr(r,"get") and "warnings" in r else None
        s.log.append(" dsl ok "+str(w or "")[:500])
    def finish(s):
        cdo=unreal.get_default_object(s.bp.generated_class())
        for k,v in getattr(s,"defaults",{}).items(): cdo.set_editor_property(k,v)
        if getattr(s,"defaults",{}): unreal.BlueprintEditorLibrary.compile_blueprint(s.bp)  # new copies only pick up defaults after a compile
        assert EAL.save_loaded_asset(s.bp),f"{s.name} did not save. Lock it first: git lfs lock Content/StormCrew/Blueprints/{s.name}.uasset"
        return "\n".join(s.log)
