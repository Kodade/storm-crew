LEVEL=1.0
# Light or darken the street in the editor, without playing. LEVEL is set by the caller.
E=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); n=0
for a in E.get_all_level_actors():
    if "BP_" in a.get_class().get_name() and any(k in a.get_class().get_name() for k in("House","StreetLight","Flamingo")):
        a.set_editor_property("PreviewPower",LEVEL); a.rerun_construction_scripts() if hasattr(a,"rerun_construction_scripts") else a.set_actor_location(a.get_actor_location(),False,False)
        for b in a.get_components_by_class(unreal.StaticMeshComponent): b.set_custom_primitive_data_float(0,LEVEL)
        n+=1
n
