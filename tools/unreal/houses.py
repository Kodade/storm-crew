import unreal; TOOLS=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+"tools/unreal"
import asyncio
import sys, importlib, math, random, json
sys.path.insert(0,TOOLS)
import scmesh
importlib.reload(scmesh)
from scmesh import Mesh
D="/Game/StormCrew/Materials/"; H="/Game/StormCrew/Town/"
M=unreal.MaterialEditingLibrary; EAL=unreal.EditorAssetLibrary; AT=unreal.AssetToolsHelpers.get_asset_tools()
def mi(name,parent,tex={},sc={},vec={}):
    p=D+name; m=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(name,D[:-1],unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    M.set_material_instance_parent(m,unreal.load_asset(D+parent))
    for k,v in tex.items(): M.set_material_instance_texture_parameter_value(m,k,unreal.load_asset("/Game/StormCrew/Textures/"+v))
    for k,v in sc.items(): M.set_material_instance_scalar_parameter_value(m,k,v)
    for k,v in vec.items(): M.set_material_instance_vector_parameter_value(m,k,unreal.LinearColor(*v,1))
    M.update_material_instance(m); EAL.save_loaded_asset(m); return p
def surf(name,t,tile,tint=(1,1,1),**sc): return mi(name,"M_Surface",{"Color":f"T_{t}_C","Normal":f"T_{t}_N","Rough":f"T_{t}_R"},dict(TileMetres=tile,**sc),{"Tint":tint})
SID="white_planks_clean"
walls={"A":surf("MI_Siding_Yellow",SID,1.8,(1.0,.86,.52)),"B":surf("MI_Siding_Mint",SID,1.8,(.62,.92,.80)),"C":surf("MI_Stucco_Coral","white_stucco",2.0,(.95,.60,.46)),"D":surf("MI_Siding_Blue",SID,1.8,(.50,.70,.92)),"E":surf("MI_Stucco_White","white_stucco",2.0,(.90,.88,.82))}
C=dict(trim=mi("MI_Trim","M_Paint",sc={"Roughness":.32},vec={"Color":(.62,.61,.57)}),roof=surf("MI_Roof_Shingle","grey_roof_01",6.0,(.62,.60,.60),Grime=.35),window=D+"M_Window",glow=mi("MI_Porch_Glow","M_Glow",sc={"Glow":220},vec={"Color":(1,.60,.27)}),
 door=mi("MI_Door","M_Paint",sc={"Roughness":.25},vec={"Color":(.20,.035,.03)}),slab=surf("MI_Concrete","brushed_concrete",2.5,(.62,.62,.60)),wood=surf("MI_Deck","wood_planks_grey",1.5),garage=mi("MI_Garage","M_Paint",sc={"Roughness":.35},vec={"Color":(.5,.49,.45)}),metal=mi("MI_Metal","M_Paint",sc={"Roughness":.4,"Metallic":.6},vec={"Color":(.33,.34,.34)}),dark=mi("MI_Dark","M_Paint",sc={"Roughness":.7},vec={"Color":(.02,.02,.02)}))
info={}
class House(Mesh):
    def __init__(s,seed): super().__init__(); s.r=random.Random(seed)
    def gablewall(s,x,y0,y1,z,rz,out): 
        ym=(y0+y1)/2; s.poly("wall",[(x,y0,z),(x,y1,z),(x,ym,rz)],[(z/100,y0/100),(z/100,y1/100),(rz/100,ym/100)],(out,0,0))
    def gablefront(s,y,x0,x1,z,rz,out=-1):
        xm=(x0+x1)/2; s.poly("wall",[(x0,y,z),(x1,y,z),(xm,y,rz)],[(z/100,x0/100),(z/100,x1/100),(rz/100,xm/100)],(0,out,0))
    def win(s,cx,z0,w,h,at,face="y"):
        """A window on a wall. face y = street side, x / X = left and right ends, Y = back."""
        t=7; f=6; e=.5
        def P(u,d,z): return {"y":(cx+u,at-d,z),"Y":(cx-u,at+d,z),"x":(at-d,cx-u,z),"X":(at+d,cx+u,z)}[face]
        o={"y":(0,-1,0),"Y":(0,1,0),"x":(-1,0,0),"X":(1,0,0)}[face]; sd=s.r.random()
        s.poly("window",[P(-w/2,1,z0+h),P(w/2,1,z0+h),P(w/2,1,z0),P(-w/2,1,z0)],[(0,0),(1,0),(1,1),(0,1)],o,[(sd,0,0,1)]*4)
        def bar(u0,u1,za,zb,d): 
            a,b=P(u0,-1,za),P(u1,d,zb); s.box("trim",tuple(map(min,a,b)),tuple(map(max,a,b)))
        bar(-w/2-t,-w/2,z0-t,z0+h+t,f); bar(w/2,w/2+t,z0-t,z0+h+t,f); bar(-w/2,w/2,z0+h,z0+h+t,f); bar(-w/2-t-3,w/2+t+3,z0-t,z0,f+4); bar(-w/2,w/2,z0+h/2-2,z0+h/2+2,3.5)
    def door(s,cx,z0,at):
        s.box("door",(cx-46,at-3,z0),(cx+46,at,z0+205)); 
        for x0,x1 in((-54,-46),(46,54)): s.box("trim",(cx+x0,at-6,z0),(cx+x1,at,z0+213))
        s.box("trim",(cx-54,at-6,z0+205),(cx+54,at,z0+213))
        for zz,hh in((20,70),(105,42)):
            for x in(-20,20): s.box("door",(cx+x-15,at-5,z0+zz),(cx+x+15,at-3,z0+zz+hh))
        s.poly("window",[(cx-34,at-4,z0+192),(cx+34,at-4,z0+192),(cx+34,at-4,z0+158),(cx-34,at-4,z0+158)],[(.1,.2),(.9,.2),(.9,.5),(.1,.5)],(0,-1,0),[(.31,0,0,1)]*4)
        s.tube("metal",[(cx+38,at-3,z0+100),(cx+38,at-9,z0+100)],3)
    def lamp(s,x,y,z): 
        s.box("metal",(x-7,y-12,z+22),(x+7,y,z+27)); s.box("metal",(x-7,y-12,z),(x+7,y,z+3)); s.box("glow",(x-5,y-10,z+3),(x+5,y-2,z+22))
        for a in(-6,6): s.box("metal",(x+a-1,y-12,z),(x+a+1,y-10,z+24))
    def ac(s,x,y):
        s.box("slab",(x-50,y-50,0),(x+50,y+50,8)); s.box("metal",(x-38,y-38,8),(x+38,y+38,85))
        for k in range(9): z=16+k*7; s.box("dark",(x-39,y-32,z),(x+39,y+32,z+3)); s.box("dark",(x-32,y-39,z),(x+32,y+39,z+3))
        s.tube("dark",[(x,y,85),(x,y,86.5)],30,16)
    def meter(s,x,y,sx,top): 
        s.box("metal",(min(x,x+sx*12),y-14,130),(max(x,x+sx*12),y+14,185)); s.tube("metal",[(x+sx*6,y,185),(x+sx*6,y,top)],2.6); s.tube("dark",[(x+sx*6,y,top),(x+sx*14,y,top+8),(x+sx*22,y,top)],4)
    def gutter(s,x0,x1,y,z,out=-1): s.box("trim",(x0,min(y,y+out*11),z-12),(x1,max(y,y+out*11),z))
def body(h,x0,x1,y0,y1,z0,z1,mat="wall"):
    for a,b,o in(((x0,y0),(x1,y0),(0,-1,0)),((x1,y0),(x1,y1),(1,0,0)),((x1,y1),(x0,y1),(0,1,0)),((x0,y1),(x0,y0),(-1,0,0))): h.quad(mat,(*a,z0),(*b,z0),(*b,z1),(*a,z1),o,swap=True)
def ranch(seed):
    h=House(seed); W=650; Dp=800; z0=20; ze=275; sl=.36; rz=ze+sl*Dp/2; ov=55; d=sl*ov
    h.box("slab",(-W-8,-8,0),(W+8,Dp+8,z0)); body(h,-W,W,0,Dp,z0,ze+4); h.gablewall(-W,0,Dp,ze+4,rz,-1); h.gablewall(W,0,Dp,ze+4,rz,1)
    h.slab("roof",[(-W-ov,-ov,ze-d+14),(W+ov,-ov,ze-d+14),(W+ov,Dp/2,rz+14),(-W-ov,Dp/2,rz+14)],14,"trim"); h.slab("roof",[(W+ov,Dp+ov,ze-d+14),(-W-ov,Dp+ov,ze-d+14),(-W-ov,Dp/2,rz+14),(W+ov,Dp/2,rz+14)],14,"trim")
    gx0,gx1,gy=-650,-60,-320; gm=(gx0+gx1)/2; gr=ze+sl*(gx1-gx0)/2
    h.box("slab",(gx0-8,gy-8,0),(gx1+8,0,z0-6)); body(h,gx0,gx1,gy,10,z0-6,ze+4); h.gablefront(gy,gx0,gx1,ze+4,gr)
    h.slab("roof",[(gx0-ov,300,ze-d+14),(gx0-ov,gy-ov,ze-d+14),(gm,gy-ov,gr+14),(gm,300,gr+14)],14,"trim"); h.slab("roof",[(gx1+ov,gy-ov,ze-d+14),(gx1+ov,300,ze-d+14),(gm,300,gr+14),(gm,gy-ov,gr+14)],14,"trim")
    h.box("garage",(gm-244,gy-3,z0-6),(gm+244,gy,z0+210)); 
    for k in range(4):
        for j in range(4): x=gm-244+61+122*j; z=z0+52*k; h.box("garage",(x-50,gy-6,z+6),(x+50,gy-3,z+44))
    for a,b in((gm-256,gm-244),(gm+244,gm+256)): h.box("trim",(a,gy-7,z0-6),(b,gy,z0+222))
    h.box("trim",(gm-256,gy-7,z0+210),(gm+256,gy,z0+222)); h.box("dark",(gm-28,gy-3,gr-75),(gm+28,gy,gr-45))
    h.box("slab",(-52,-210,0),(350,0,z0-4)); h.slab("roof",[(-40,-240,232),(375,-240,232),(375,4,268),(-40,4,268)],10,"trim")
    for x in(135,335): h.box("trim",(x-7,-205,z0-4),(x+7,-191,228))
    h.door(45,z0,0); h.win(210,z0+75,130,130,0); h.win(480,z0+75,170,130,0); h.win(250,z0+80,110,120,W,"X"); h.win(580,z0+80,110,120,W,"X"); h.win(420,z0+80,110,120,-W,"x"); h.lamp(120,-1,z0+165); h.lamp(gm-285,gy-1,z0+165); h.gutter(gx1+ov,W+ov,-ov,ze-d+12); h.ac(W+75,560); h.meter(W,120,1,340)
    return h,{"porch":(120,-40,z0+185),"room":(300,120,170),"drop":(W+28,120,340),"garage":(gm-285,gy-45,z0+185)}
def cracker(seed):
    h=House(seed); W=430; y0,y1=250,1080; z0=78; ze=360; sl=.62; rz=ze+sl*W; ov=45; d=sl*ov
    h.box("wood",(-W,0,z0-14),(W,y0,z0),swap=True); body(h,-W,W,y0,y1,z0-20,ze+4); h.gablefront(y0,-W,W,ze+4,rz); h.gablefront(y1,-W,W,ze+4,rz,1); body(h,-W+12,W-12,y0+10,y1-10,0,z0-18,"dark")
    for x in(-W+10,-W/2,0,W/2,W-10):
        for y in(16,y0,y1-20): h.box("slab",(x-16,y-16,0),(x+16,y+16,z0-14))
    h.slab("roof",[(-W-ov,y1+ov,ze-d+12),(-W-ov,y0-ov,ze-d+12),(0,y0-ov,rz+12),(0,y1+ov,rz+12)],12,"trim"); h.slab("roof",[(W+ov,y0-ov,ze-d+12),(W+ov,y1+ov,ze-d+12),(0,y1+ov,rz+12),(0,y0-ov,rz+12)],12,"trim")
    h.slab("roof",[(-W-35,-38,z0+212),(W+35,-38,z0+212),(W+35,y0+4,z0+276),(-W-35,y0+4,z0+276)],10,"trim")
    xs=[-W+10,-W/2-20,-75,75,W/2+20,W-10]
    for x in xs: h.box("trim",(x-6,4,z0),(x+6,16,z0+222))
    for a,b in((xs[0],xs[1]),(xs[1],xs[2]),(xs[3],xs[4]),(xs[4],xs[5])):
        h.box("trim",(a,6,z0+84),(b,14,z0+91)); h.box("trim",(a,8,z0+10),(b,12,z0+15)); n=int((b-a)/14)
        for k in range(1,n): x=a+(b-a)*k/n; h.box("trim",(x-1.6,8.5,z0+15),(x+1.6,11.5,z0+84),"xXyY")
    for k in range(4): h.box("wood",(-70,-32*(k+1),z0-14-19*(k+1)),(70,-32*k+4,z0-19*(k+1)+(4 if k==0 else 4)))
    h.door(0,z0,y0); h.win(-250,z0+60,120,145,y0); h.win(250,z0+60,120,145,y0); h.win(0,ze+70,75,85,y0)
    for y in(430,680,920): h.win(y,z0+65,105,135,W,"X"); h.win(y,z0+65,105,135,-W,"x")
    h.lamp(82,y0-1,z0+160); h.ac(W+80,800); h.meter(W,330,1,400); return h,{"porch":(82,y0-45,z0+180),"room":(0,y0+130,230),"drop":(W+28,330,400)}
def block(seed):
    h=House(seed); x0,x1,y1=-620,330,760; z0=16; ze=262; sl=.34; ov=60; d=sl*ov; hf=y1/2; rz=ze+sl*hf
    h.box("slab",(x0-6,-6,0),(x1+6,y1+6,z0)); body(h,x0,x1,0,y1,z0,ze+6); e=ze-d+12; r=rz+12
    A,B,CC,DD=(x0-ov,-ov,e),(x1+ov,-ov,e),(x1+ov,y1+ov,e),(x0-ov,y1+ov,e); R0,R1=(x0+hf,hf,r),(x1-hf,hf,r)
    def rf(pts,o,ax):
        zt=r; s_=math.sqrt(1+sl*sl)/sl; h.poly("roof",pts,[((p[0] if ax else p[1])/100,(zt-p[2])*s_/100) for p in pts],o)
    rf([A,B,R1,R0],(0,-1,1),1); rf([CC,DD,R0,R1],(0,1,1),1); rf([B,CC,R1],(1,0,1),0); rf([DD,A,R0],(-1,0,1),0)
    h.quad("trim",A,B,CC,DD,(0,0,-1))
    for a,b,o in((A,B,(0,-1,0)),(B,CC,(1,0,0)),(CC,DD,(0,1,0)),(DD,A,(-1,0,0))): h.quad("trim",a,b,(b[0],b[1],b[2]-14),(a[0],a[1],a[2]-14),o)
    h.box("slab",(x1,-20,0),(x1+380,y1-80,8)); h.box("trim",(x1-20,-40,238),(x1+400,y1-60,254))
    for y in(0,330,y1-110): h.tube("metal",[(x1+365,y,8),(x1+365,y,238)],5)
    h.box("slab",(-40,-150,0),(140,0,z0-3)); h.box("trim",(-60,-170,226),(160,0,236)); 
    for x in(-45,145): h.tube("metal",[(x,-155,z0-3),(x,-155,226)],4)
    h.door(50,z0,0); h.win(-420,z0+72,120,125,0); h.win(-296,z0+72,120,125,0); h.win(-172,z0+72,120,125,0); h.win(240,z0+82,115,115,0)
    for a,b in((-495,-97),(170,310)):
        h.poly("metal",[(a,0,z0+226),(b,0,z0+226),(b,-62,z0+196),(a,-62,z0+196)],[(0,0),(1,0),(1,1),(0,1)],(0,-1,2)); h.poly("metal",[(a,0,z0+225),(b,0,z0+225),(b,-62,z0+195),(a,-62,z0+195)],[(0,0),(1,0),(1,1),(0,1)],(0,1,-2))
    for y in(230,520): h.win(y,z0+80,110,115,x0,"x")
    h.lamp(-22,-1,z0+165); h.ac(x0-80,620); h.meter(x0,90,-1,320); return h,{"porch":(-22,-45,z0+185),"room":(-300,130,160),"drop":(x0-28,90,320)}
out=[]
for n,f,w,s in(("SM_House_Ranch",ranch,"A",3),("SM_House_Cracker",cracker,"B",11),("SM_House_Block",block,"C",23)):
    h,i=f(s); info[n]=i; out.append(h.save(H+n,dict(C,wall=walls[w]),collide=True)); await asyncio.sleep(0)
json.dump(info,open(TOOLS+"/house_info.json","w"))
"\n".join(out)
