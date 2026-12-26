import os, asyncio
R=os.path.expanduser("~")+"/storm-crew-src/models/"; D="/Game/StormCrew/Props"
p=unreal.InterchangeGenericAssetsPipeline()
m=p.mesh_pipeline
m.set_editor_property("combine_static_meshes_behavior",unreal.InterchangeCombineStaticMeshesBehavior.ALL); m.set_editor_property("import_skeletal_meshes",False)
m.set_editor_property("build_nanite",False); m.set_editor_property("generate_lightmap_u_vs",False)
p.material_pipeline.set_editor_property("import_materials",False)
p.material_pipeline.texture_pipeline.set_editor_property("import_textures",False)
out=[]
mgr=unreal.InterchangeManager.get_interchange_manager_scripted()
for d in sorted(os.listdir(R)):
    for f in sorted(os.listdir(R+d)):
        if f.startswith("SM_") and f.endswith(".gltf") and f!="SM_Tree.gltf":
            n=f[:-5]
            if unreal.EditorAssetLibrary.does_asset_exist(D+"/"+n): continue
            a=unreal.ImportAssetParameters(); a.set_editor_property("is_automated",True); a.set_editor_property("destination_name",n)
            a.set_editor_property("override_pipelines",[unreal.SoftObjectPath(p.get_path_name())])
            ok=mgr.import_asset(D,unreal.InterchangeManager.create_source_data(R+d+"/"+f),a)
            out.append(f"{n} {ok}"); await asyncio.sleep(0)
for x in unreal.EditorAssetLibrary.list_assets(D): 
    s=unreal.load_asset(x)
    if isinstance(s,unreal.StaticMesh):
        b=s.get_bounding_box(); out.append(f"{x} tris {s.get_num_triangles(0)} min {[round(v) for v in b.min.to_tuple()]} max {[round(v) for v in b.max.to_tuple()]} slots {[str(k.material_slot_name) for k in s.static_materials]}")
    else: out.append(x+" "+type(s).__name__)
"\n".join(out)
