"""Download CC0 Poly Haven models (glTF, 2K) and textures (2K jpg/png) into ~/storm-crew-src."""
import json,os,sys,urllib.request,hashlib
from concurrent.futures import ThreadPoolExecutor
R=os.path.expanduser("~/storm-crew-src"); UA={"User-Agent":"asset-fetch/1.0"}
MODELS={"modular_electricity_poles":"2k","security_light":"2k","utility_box_02":"2k","covered_car":"2k","grass_bermuda_01":"1k","shrub_02":"1k","dry_branches_medium_01":"1k","plastic_monobloc_chair_01":"1k","portable_generator":"1k","metal_trash_can":"1k","trashbag":"1k","potted_plant_04":"1k"}
TEX={"asphalt_02":"2k","brushed_concrete":"2k","leafy_grass":"2k","white_planks_clean":"2k","white_stucco":"2k","grey_roof_01":"2k","palm_bark":"1k","wood_planks_grey":"1k"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120).read()
jobs=[]
def add(u,p,md5): jobs.append((u,p,md5))
for n,r in MODELS.items():
    g=json.loads(get("https://api.polyhaven.com/files/"+n))["gltf"][r]["gltf"]
    add(g["url"],f"{R}/models/{n}/{n}.gltf",g["md5"])
    for k,v in g["include"].items():
        assert ".." not in k and not k.startswith("/")
        add(v["url"],f"{R}/models/{n}/{k}",v["md5"])
for n,r in TEX.items():
    f=json.loads(get("https://api.polyhaven.com/files/"+n))
    for m,s in (("Diffuse","color"),("nor_dx","normal"),("Rough","rough"),("AO","ao"),("Displacement","height")):
        if m in f:
            fm=f[m][r]; e="png" if m=="nor_dx" and "png" in fm else ("jpg" if "jpg" in fm else "png"); add(fm[e]["url"],f"{R}/textures/{n}/{n}_{s}.{e}",fm[e]["md5"])
def run(j):
    u,p,m=j
    if os.path.exists(p) and hashlib.md5(open(p,"rb").read()).hexdigest()==m: return 0
    os.makedirs(os.path.dirname(p),exist_ok=True); b=get(u)
    if hashlib.md5(b).hexdigest()!=m: return print("BAD",p)
    open(p,"wb").write(b); return len(b)
with ThreadPoolExecutor(10) as ex: t=sum(x or 0 for x in ex.map(run,jobs))
print("files",len(jobs),"MB",t/1e6)
