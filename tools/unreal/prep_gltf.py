"""Write small glTF files that each hold one ready-to-use prop, reusing the downloaded buffers."""
import json,os,random,math
R=os.path.expanduser("~/storm-crew-src/models/")
def load(n): return json.load(open(f"{R}{n}/{n}.gltf"))
def save(n,g,out,nodes):
    h={k:v for k,v in g.items() if k not in("scenes","scene","nodes")}; h["nodes"]=nodes; h["scenes"]=[{"nodes":list(range(len(nodes)))}]; h["scene"]=0
    json.dump(h,open(f"{R}{n}/{out}.gltf","w"))
def meshnodes(g): return [x for x in g["nodes"] if "mesh" in x]
def tris(g,x): return sum(g["accessors"][p["indices"]]["count"]//3 for p in g["meshes"][x["mesh"]]["primitives"])
g=load("modular_electricity_poles")
for i in("01","02","03"):
    k=[dict(x) for x in meshnodes(g) if x["name"].startswith("preset_"+i)]
    print(i,len(k),"tris",sum(tris(g,x) for x in k),[ (x["name"][10:],[round(t,2) for t in x.get("translation",[0,0,0])]) for x in k if "bolt" not in x["name"] and "nail" not in x["name"]])
    if k:
        b=next(x for x in k if "pole" in x["name"]).get("translation",[0,0,0])
        for x in k:
            t=x.get("translation",[0,0,0]); x["translation"]=[t[0]-b[0],t[1]-b[1],t[2]-b[2]]
        save("modular_electricity_poles",g,"SM_Pole_"+"ABC"[int(i)-1],k)
g=load("grass_bermuda_01"); random.seed(4)
ms=[x for x in meshnodes(g) if any(s in x["name"] for s in("medium","small","single"))]
for v in "ABC":
    out=[]
    for i in range(70):
        x=random.choice(ms); r=math.sqrt(random.random())*.28; a=random.random()*6.28; y=random.random()*6.28; s=random.uniform(.9,1.7)
        out.append({"mesh":x["mesh"],"name":f"b{i}","translation":[r*math.cos(a),0,r*math.sin(a)],"rotation":[0,math.sin(y/2),0,math.cos(y/2)],"scale":[s,s*random.uniform(1,1.6),s]})
    save("grass_bermuda_01",g,"SM_Grass_"+v,out); print("grass",v,sum(tris(g,x) for x in out))
def single(n,out,want):
    g=load(n); k=[dict(x) for x in meshnodes(g) if want(x["name"])]; save(n,g,out,k); print(out,len(k),sum(tris(g,x) for x in k))
for a in "abc": 
    g=load("dry_branches_medium_01"); k=[dict(x) for x in meshnodes(g) if x["name"].endswith("_"+a)]
    for x in k: x["translation"]=[0,0,0]
    save("dry_branches_medium_01",g,"SM_Branch_"+a.upper(),k)
for a in "abcd":
    g=load("shrub_02"); k=[dict(x) for x in meshnodes(g) if x["name"].endswith("_"+a)]
    for x in k: x["translation"]=[0,0,0]
    save("shrub_02",g,"SM_Shrub_"+a.upper(),k)
single("metal_trash_can","SM_TrashCan",lambda n:"rust" not in n)
for n,o in(("security_light","SM_SecurityLight"),("utility_box_02","SM_SwitchCabinet"),("covered_car","SM_CoveredCar"),("plastic_monobloc_chair_01","SM_LawnChair"),("portable_generator","SM_Generator"),("trashbag","SM_TrashBag"),("potted_plant_04","SM_PottedPlant"),("tree_small_02","SM_Tree")): single(n,o,lambda n:True)
for n in sorted(os.listdir(R)): print(n,sorted(os.listdir(R+n+"/textures"))[:16])
