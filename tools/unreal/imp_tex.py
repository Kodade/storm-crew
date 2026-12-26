import os, asyncio
SRC=os.path.expanduser("~")+"/storm-crew-src/"
at=unreal.AssetToolsHelpers.get_asset_tools(); EAL=unreal.EditorAssetLibrary
def task(f,d,n):
    t=unreal.AssetImportTask(); t.set_editor_property("filename",f); t.set_editor_property("destination_path",d); t.set_editor_property("destination_name",n)
    t.set_editor_property("automated",True); t.set_editor_property("replace_existing",True); t.set_editor_property("save",False); return t
want=[]
for d in sorted(os.listdir(SRC+"textures")):
    for f in sorted(os.listdir(SRC+"textures/"+d)):
        k=f.rsplit("_",1)[1].split(".")[0]
        if k in("color","normal","rough","height"): want.append((SRC+"textures/"+d+"/"+f,"T_"+d+"_"+{"color":"C","normal":"N","rough":"R","height":"H"}[k],k))
for d in sorted(os.listdir(SRC+"models")):
    if d in("jacaranda_tree",): continue
    for f in sorted(os.listdir(SRC+"models/"+d+"/textures")):
        for s,k,u in(("_diff_","color","C"),("_nor_gl_","normalgl","N"),("_arm_","arm","M")):
            if s in f and "rust" not in f: want.append((SRC+"models/"+d+"/textures/"+f,"T_"+f.split(s)[0]+"_"+u,k))
D="/Game/StormCrew/Textures"; done=0
for i in range(0,len(want),12):
    b=[w for w in want[i:i+12] if not EAL.does_asset_exist(D+"/"+w[1])]
    if b: at.import_asset_tasks([task(w[0],D,w[1]) for w in b]); done+=len(b)
    await asyncio.sleep(0)
miss=[]
for f,n,k in want:
    t=unreal.load_asset(D+"/"+n)
    if not t: miss.append(n); continue
    if k in("normal","normalgl"):
        t.set_editor_property("compression_settings",unreal.TextureCompressionSettings.TC_NORMALMAP); t.set_editor_property("srgb",False); t.set_editor_property("flip_green_channel",k=="normalgl"); t.set_editor_property("lod_group",unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP)
    elif k!="color":
        t.set_editor_property("compression_settings",unreal.TextureCompressionSettings.TC_MASKS); t.set_editor_property("srgb",False)
    else:
        t.set_editor_property("srgb",True)
snd=[f for f in sorted(os.listdir(SRC+"sounds")) if f.endswith(".wav")]
at.import_asset_tasks([task(SRC+"sounds/"+f,"/Game/StormCrew/Audio",f[:-4]) for f in snd])
for f in snd:
    s=unreal.load_asset("/Game/StormCrew/Audio/"+f[:-4]); s.set_editor_property("looping","Loop" in f)
f"textures {len(want)} new {done} missing {miss} sounds {[x for x in EAL.list_assets('/Game/StormCrew/Audio')]}"
