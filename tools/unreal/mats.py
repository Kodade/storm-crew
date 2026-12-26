import asyncio
M=unreal.MaterialEditingLibrary; EAL=unreal.EditorAssetLibrary; AT=unreal.AssetToolsHelpers.get_asset_tools()
D="/Game/StormCrew/Materials"; TX="/Game/StormCrew/Textures/"
P=unreal.MaterialProperty
def T(n): return unreal.load_asset(TX+n)
def E(n): return getattr(unreal,"MaterialExpression"+n)
class G:
    """Tiny wrapper that makes the graph code below readable."""
    def __init__(s,name):
        p=D+"/"+name; s.m=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(name,D,unreal.Material,unreal.MaterialFactoryNew())
        M.delete_all_material_expressions(s.m); s.y=0
    def n(s,cls,x=-600,**k):
        e=M.create_material_expression(s.m,E(cls),x,s.y); s.y+=140
        for a,b in k.items(): e.set_editor_property(a,b)
        return e
    def link(s,a,b,pin):
        o=""
        if isinstance(a,tuple): a,o=a
        assert M.connect_material_expressions(a,o,b,pin),(a,o,b,pin)
    def op(s,cls,a,b,x=-350):
        e=s.n(cls,x); s.link(a,e,"A"); s.link(b,e,"B") if not isinstance(b,(int,float)) else e.set_editor_property("const_b",b); return e
    def mul(s,a,b): return s.op("Multiply",a,b)
    def add(s,a,b): return s.op("Add",a,b)
    def lerp(s,a,b,t):
        e=s.n("LinearInterpolate",-350)
        for v,p,c in((a,"A","const_a"),(b,"B","const_b"),(t,"Alpha","const_alpha")):
            if isinstance(v,(int,float)): e.set_editor_property(c,v)
            else: s.link(v,e,p)
        return e
    def sc(s,n,v,prim=None):
        e=s.n("ScalarParameter",-900,parameter_name=n,default_value=v)
        if prim is not None: e.set_editor_property("use_custom_primitive_data",True); e.set_editor_property("primitive_data_index",prim)
        return e
    def vec(s,n,v): return s.n("VectorParameter",-900,parameter_name=n,default_value=unreal.LinearColor(*v))
    def tex(s,n,t,uv,kind):
        e=s.n("TextureSampleParameter2D",-900,parameter_name=n,texture=T(t),sampler_type=getattr(unreal.MaterialSamplerType,"SAMPLERTYPE_"+kind)); 
        if uv: s.link(uv,e,"UVs")
        return e
    def mpc(s,n): return s.n("CollectionParameter",-900,collection=MPC,parameter_name=n)
    def custom(s,code,out,**inp):
        e=s.n("Custom",-500,code=code,output_type=getattr(unreal.CustomMaterialOutputType,"CMOT_FLOAT"+str(out)))
        ins=[]
        for k in inp: c=unreal.CustomInput(); c.set_editor_property("input_name",k); ins.append(c)
        e.set_editor_property("inputs",ins)
        for k,v in inp.items(): s.link(v,e,k)
        return e
    def out(s,a,prop):
        o=""
        if isinstance(a,tuple): a,o=a
        assert M.connect_material_property(a,o,getattr(P,prop)),prop
    def wpos(s): 
        w=s.n("WorldPosition",-1100); t=s.n("TruncateLWC",-1000); s.link(w,t,""); return t
    def done(s,**k):
        for a,b in k.items(): s.m.set_editor_property(a,b)
        M.layout_material_expressions(s.m); M.recompile_material(s.m); er=M.get_material_error_expressions(s.m)
        EAL.save_loaded_asset(s.m); return f"{s.m.get_name()} errors:{len(er)}"
p=D+"/MPC_Storm"
MPC=unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset("MPC_Storm",D,unreal.MaterialParameterCollection,unreal.MaterialParameterCollectionFactoryNew())
sp=[]
for n,v in(("Wetness",1.0),("Wind",1.0),("Rain",1.0),("Lightning",0.0)):
    c=unreal.CollectionScalarParameter(); c.set_editor_property("parameter_name",n); c.set_editor_property("default_value",v); sp.append(c)
if len(MPC.get_editor_property("scalar_parameters"))!=4: MPC.set_editor_property("scalar_parameters",sp)
EAL.save_loaded_asset(MPC)
R=[]
HASH="""struct H{ static float h(float2 p){ p=frac(p*float2(123.34,456.21)); p+=dot(p,p+45.32); return frac(p.x*p.y);} 
static float n(float2 p){ float2 i=floor(p),f=frac(p); f=f*f*(3-2*f); return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1),f.x),f.y);} 
static float fbm(float2 p){ float a=.5,s=0; for(int k=0;k<5;k++){ s+=a*n(p); p=p*2.03+17.1; a*=.5;} return s;} };
"""
WIND="""float3 w=float3(0.25,1,0); float g=.6+.4*sin(Time*.7+WP.x*.0016)+.25*sin(Time*1.9+WP.y*.004); float f=sin(Time*7+WP.x*.03+WP.z*.05)*.35+sin(Time*13+WP.y*.06)*.2; return (w*(g+f*.6)+float3(0,0,f*.35))*Amt*Mask*Wind;"""
def wind(g,mask):
    pp=g.wpos(); wp=g.custom(WIND,3,WP=pp,Time=g.n("Time",-900),Amt=g.sc("WindBend",8.0),Mask=mask,Wind=g.mpc("Wind")); g.out(wp,"MP_WORLD_POSITION_OFFSET")
# ---- props: colour, normal, and an occlusion/roughness/metal map, darkened and slicked by rain
g=G("M_Prop"); uv=g.n("TextureCoordinate",-1100)
c=g.tex("Color","T_utility_box_02_C",uv,"COLOR"); n=g.tex("Normal","T_utility_box_02_N",uv,"NORMAL"); a=g.tex("ARM","T_utility_box_02_M",uv,"MASKS"); w=g.mpc("Wetness")
col=g.mul(g.mul((c,"RGB"),g.vec("Tint",(1,1,1,1))),g.lerp(1.0,0.6,w)); g.out(col,"MP_BASE_COLOR"); g.out((n,"RGB"),"MP_NORMAL")
g.out(g.mul((a,"G"),g.lerp(1.0,g.sc("WetRoughness",0.5),w)),"MP_ROUGHNESS"); g.out((a,"B"),"MP_METALLIC"); g.out((a,"R"),"MP_AMBIENT_OCCLUSION")
R.append(g.done())
# ---- leaves and grass, bending in the wind
g=G("M_Foliage"); uv=g.n("TextureCoordinate",-1100); c=g.tex("Color","T_shrub_02_C",uv,"COLOR"); n=g.tex("Normal","T_shrub_02_N",uv,"NORMAL")
cc=g.mul((c,"RGB"),g.vec("Tint",(1,1,1,1))); g.out(cc,"MP_BASE_COLOR"); g.out(g.custom("float3 a=normalize(N+Vn); return normalize(lerp(a,float3(0,0,1),Up));",3,N=(lambda t:(g.link((n,"RGB"),t,""),t)[1])(g.n("Transform",-1000,transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT,transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)),Vn=g.n("VertexNormalWS",-900),Up=g.sc("UpNormal",.0)),"MP_NORMAL"); g.out((c,"A"),"MP_OPACITY_MASK"); g.out(g.sc("Roughness",0.38),"MP_ROUGHNESS"); g.out(g.mul(cc,0.6),"MP_SUBSURFACE_COLOR")
lp=g.n("LocalPosition",-1100); h=g.custom("return saturate(L.z/Height);",1,L=lp,Height=g.sc("BendHeight",120)); wind(g,h)
R.append(g.done(blend_mode=unreal.BlendMode.BLEND_MASKED,shading_model=unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE,two_sided=True,tangent_space_normal=False))
await asyncio.sleep(0)
# ---- palm fronds: plain green strips, vertex colour red = how far out from the trunk
g=G("M_Palm"); v=g.n("VertexColor",-1100); cc=g.lerp(g.vec("Young",(.035,.075,.018,1)),g.vec("Old",(.16,.11,.045,1)),(v,"G")); g.out(cc,"MP_BASE_COLOR"); g.out(g.sc("Roughness",.33),"MP_ROUGHNESS"); g.out(g.mul(cc,.7),"MP_SUBSURFACE_COLOR"); wind(g,(v,"R"))
R.append(g.done(shading_model=unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE,two_sided=True))
# ---- houses, walks and trim: textures sized in metres
g=G("M_Surface"); uv=g.n("TextureCoordinate",-1300); u2=g.op("Divide",uv,g.sc("TileMetres",2.0),-1100)
c=g.tex("Color","T_white_planks_clean_C",u2,"COLOR"); n=g.tex("Normal","T_white_planks_clean_N",u2,"NORMAL"); r=g.tex("Rough","T_white_planks_clean_R",u2,"MASKS"); w=g.mpc("Wetness")
pp=g.wpos(); st=g.custom(HASH+"return lerp(1,.55+.6*H::fbm(float2((WP.x+WP.y)*.012,WP.z*.003+WP.x*.0021)),Grime)*lerp(.72,1,saturate(WP.z/70+.25*H::n(WP.xy*.05)));",1,WP=pp,Grime=g.sc("Grime",.6))
g.out(g.mul(g.mul(g.mul((c,"RGB"),g.vec("Tint",(1,1,1,1))),st),g.lerp(1.0,g.sc("WetDarken",.7),w)),"MP_BASE_COLOR")
fl=g.n("Constant3Vector",-900,constant=unreal.LinearColor(0,0,1,1)); g.out(g.lerp(fl,(n,"RGB"),g.sc("NormalAmount",1.0)),"MP_NORMAL"); g.out(g.mul((r,"R"),g.lerp(1.0,g.sc("WetRoughness",.5),w)),"MP_ROUGHNESS")
R.append(g.done())
# ---- ground: road, lawn and walks with puddles and rain rings
RIP="""struct Q{ static float2 h2(float2 p){ float3 q=frac(p.xyx*float3(.1031,.1030,.0973)); q+=dot(q,q.yzx+33.33); return frac((q.xx+q.yz)*q.zy);} 
static float2 ring(float2 u,float t){ float2 c=floor(u),f=frac(u)-.5; float2 r=h2(c); float ph=frac(t+r.x); float2 r2=h2(c+floor(t+r.x)*7.3); f-=(r2-.5)*.5; float d=length(f)+1e-4; float w=d-ph*.42; return f/d*sin(w*70)*smoothstep(.07,0,abs(w))*(1-ph)*(1-ph);} };
float2 u=WP.xy/26; float2 o=Q::ring(u,Time*1.7)+Q::ring(u*1.37+3.7,Time*2.1+.3)+Q::ring(u*.71+9.1,Time*1.3+.7)+Q::ring(u*1.9+5.2,Time*2.4+.5); return o*Rain*saturate(1-Dist/2600);"""
g=G("M_Ground"); pp=g.wpos(); u2=g.custom("return WP.xy/(Tile*100);",2,WP=pp,Tile=g.sc("TileMetres",3.0))
c=g.tex("Color","T_asphalt_02_C",u2,"COLOR"); n=g.tex("Normal","T_asphalt_02_N",u2,"NORMAL"); r=g.tex("Rough","T_asphalt_02_R",u2,"MASKS"); h=g.tex("Height","T_asphalt_02_H",u2,"MASKS"); w=g.mpc("Wetness")
pud=g.custom(HASH+"float a=H::fbm(WP.xy/Size)+.12*H::n(WP.xy/23)-.35*(Ht-.5)*Rough; float edge=Crown*smoothstep(150,330,abs(WP.y))*.16; return smoothstep(Level,Level-.07,1-a-edge)*Wet;",1,WP=pp,Size=g.sc("PuddleSize",420),Level=g.sc("PuddleLevel",.5),Crown=g.sc("RoadCrown",0),Ht=(h,"R"),Rough=g.sc("PuddleBreakup",.5),Wet=w)
line=g.custom(HASH+"float d=abs(abs(WP.y)-9); float m=smoothstep(5.5,4.5,d)*Amt; return m*saturate(H::fbm(WP.xy/38)*3.2-1.05);",1,WP=pp,Amt=g.sc("LaneLines",0))
base=g.mul((c,"RGB"),g.vec("Tint",(1,1,1,1))); base=g.lerp(base,g.vec("LineColor",(.62,.40,.05,1)),line); base=g.mul(base,g.lerp(1.0,g.sc("WetDarken",.5),w)); base=g.mul(base,g.lerp(1.0,.45,pud)); g.out(base,"MP_BASE_COLOR")
dist=g.custom("return length(WP-Cam);",1,WP=pp,Cam=(lambda t:(g.link(g.n("CameraPositionWS",-1100),t,""),t)[1])(g.n("TruncateLWC",-1000)))
rp=g.custom(RIP,2,WP=pp,Time=g.n("Time",-900),Rain=g.mpc("Rain"),Dist=dist)
nn=g.custom("float3 t=normalize(float3(N.xy*Bump,N.z)); float3 p=normalize(float3(Rp*.55,1)); float3 wet=normalize(float3(t.xy+Rp*.12,t.z)); return normalize(lerp(wet,p,Pud));",3,N=(n,"RGB"),Rp=rp,Pud=pud,Bump=g.sc("Bump",.8)); g.out(nn,"MP_NORMAL")
ro=g.lerp((r,"R"),g.mul((r,"R"),g.sc("WetRoughness",.42)),w); g.out(g.lerp(ro,.03,pud),"MP_ROUGHNESS"); g.out(g.lerp(.5,.35,pud),"MP_SPECULAR")
R.append(g.done())
await asyncio.sleep(0)
# ---- windows: black glass when the power is out, a lit room behind it when the power is on
ROOM=HASH+"""float2 uv=float2(1-UV.x,UV.y); float3 V=normalize(Cam+float3(0,0,1e-4)); float3 d=float3(-V.x,-V.y*W/max(HH,1)*1.0,max(V.z,.05)); d.y=-V.y; float asp=HH/W; float3 ro=float3(uv.x,uv.y*asp,0);
float3 lo=float3(-.9,-.35*asp,0), hi=float3(1.9,1.45*asp,2.6); float3 inv=1/(abs(d)<1e-4?1e-4:d); float3 tt=max((lo-ro)*inv,(hi-ro)*inv); float t=min(tt.x,min(tt.y,tt.z)); float3 p=ro+d*t;
float s=Seed; float3 wall=lerp(float3(.75,.62,.42),float3(.55,.66,.62),H::h(float2(s,2.3))); float3 c;
if(t==tt.z){ c=wall; float2 q=(p.xy-float2(.5+.5*(H::h(float2(s,5))-.5),.3*asp))/float2(.28,.2); c=lerp(c,float3(.18,.10,.06),step(max(abs(q.x),abs(q.y)),1)); c=lerp(c,float3(.5,.45,.3)*H::fbm(q*2+s),step(max(abs(q.x),abs(q.y)),.85)); float cab=step(asp*1.02,p.y); c=lerp(c,float3(.22,.12,.06),cab);}
else if(t==tt.y){ c=d.y>0?float3(.20,.12,.07):float3(.85,.8,.7);} else c=wall*.85;
float3 L=float3(.3+.8*H::h(float2(s,1.7)),-.12*asp,1.3); float dl=length(p-L); c*=.25+1.5/(1+3.2*dl*dl); float b=length(cross(L-ro,d)); c+=float3(1,.8,.5)*smoothstep(.16,.05,b)*2.5;
c*=lerp(float3(1,.56,.22),float3(1,.74,.44),H::h(float2(s,9)));
float tv=step(.72,H::h(float2(s,3.1))); float fl=.55+.45*H::n(float2(Time*5,s))*H::n(float2(Time*1.3,s+4)); c=lerp(c,c*.25+float3(.18,.36,.8)*fl*(.5+1.2/(1+2*dl*dl)),tv);
float cl=.10+.17*H::h(float2(s,4)); float cu=smoothstep(cl+.015,cl-.015,uv.x+.02*sin(uv.y*3))+smoothstep(1-cl-.015,1-cl+.015,uv.x); float fold=.6+.4*sin(uv.x*95+sin(uv.y*4)*.6); c=lerp(c,float3(.80,.50,.27)*fold*.55,saturate(cu)*(1-tv*.6));
float bl=step(.45,H::h(float2(s,6.6)))*step(uv.y,.25+.5*H::h(float2(s,8.8))); c=lerp(c,float3(.9,.66,.40)*(.42+.35*smoothstep(.2,.6,frac(uv.y*15))),bl*.85);
return c;"""
g=G("M_Window"); uv=g.n("TextureCoordinate",-1100); cv=g.n("CameraVectorWS",-1100); tr=g.custom("float3 n=normalize(N); float3 r=normalize(cross(float3(0,0,1),-n)); return float3(dot(C,r),-C.z,dot(C,n));",3,C=cv,N=g.n("VertexNormalWS",-1100))
op=g.n("ObjectPositionWS",-1100); tl=g.n("TruncateLWC",-1000); g.link(op,tl,""); vc=g.n("VertexColor",-1100)
seed=g.custom("return frac(O.x*.00137+O.y*.00311)*7+VC*13.7;",1,O=tl,VC=(vc,"R")); pw=g.sc("Power",0.0,0)
rm=g.custom(ROOM,3,UV=uv,Cam=tr,W=g.sc("WidthCm",120),HH=g.sc("HeightCm",140),Seed=seed,Time=g.n("Time",-900)); g.out(g.mul(g.mul(rm,pw),g.sc("Glow",7.5)),"MP_EMISSIVE_COLOR")
g.out(g.vec("Glass",(.006,.008,.010,1)),"MP_BASE_COLOR"); g.out(g.sc("Roughness",.06),"MP_ROUGHNESS"); g.out(g.sc("Specular",.6),"MP_SPECULAR"); R.append(g.done())
# ---- anything that glows: bulbs and lamp glass
g=G("M_Glow"); pw=g.sc("Power",0.0,0); fr=g.custom("return lerp(1,pow(saturate(dot(normalize(N),normalize(V))),1.3)*.95+.05,Soft);",1,N=g.n("VertexNormalWS",-900),V=g.n("CameraVectorWS",-900),Soft=g.sc("SoftEdge",0)); g.out(g.mul(g.mul(g.mul(g.vec("Color",(1,.62,.28,1)),pw),g.sc("Glow",40)),fr),"MP_EMISSIVE_COLOR"); g.out(g.vec("OffColor",(.35,.34,.30,1)),"MP_BASE_COLOR"); g.out(g.sc("Roughness",.2),"MP_ROUGHNESS"); R.append(g.done())
# ---- plain painted or bare surface
g=G("M_Paint"); w=g.mpc("Wetness"); g.out(g.vec("Color",(.4,.4,.4,1)),"MP_BASE_COLOR"); g.out(g.sc("Roughness",.3),"MP_ROUGHNESS"); g.out(g.sc("Metallic",0),"MP_METALLIC"); R.append(g.done())
"\n".join(R)
