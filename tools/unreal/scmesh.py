"""Mesh helpers for Storm Crew: build a mesh from plain quads and triangles, then save it as a static mesh. Centimetres, Z up."""
import math, random, unreal
def sub(a,b): return(a[0]-b[0],a[1]-b[1],a[2]-b[2])
def add(a,b): return(a[0]+b[0],a[1]+b[1],a[2]+b[2])
def mul(a,k): return(a[0]*k,a[1]*k,a[2]*k)
def dot(a,b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def cross(a,b): return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def ln(a): return math.sqrt(dot(a,a))
def nrm(a):
    l=ln(a) or 1; return mul(a,1/l)
class Mesh:
    def __init__(s): s.b={}; s.ntri=0
    def buf(s,m): return s.b.setdefault(m,{"v":[],"n":[],"t":[],"uv":[],"u1":[],"u2":[],"c":[]})
    def poly(s,m,pts,uvs,out=None,cols=None,nrms=None,u1=None,u2=None):
        """Add a convex polygon. `out` is a direction the face should point towards."""
        n=nrm(cross(sub(pts[2],pts[0]),sub(pts[1],pts[0])))
        idx=list(range(len(pts)))
        if out is not None and dot(n,out)<0: n=mul(n,-1); idx=[0]+idx[:0:-1]
        b=s.buf(m); o=len(b["v"])
        for i,p in enumerate(pts):
            b["v"].append(p); b["n"].append(nrms[i] if nrms else n); b["uv"].append(uvs[i]); b["c"].append(cols[i] if cols else(1,1,1,1))
            b["u1"].append(u1[i] if u1 else(0,0)); b["u2"].append(u2[i] if u2 else(0,0))
        for i in range(1,len(pts)-1): b["t"].append((o+idx[0],o+idx[i],o+idx[i+1])); s.ntri+=1
    def quad(s,m,a,b,c,d,out,swap=False):
        """Quad a-b-c-d with its texture laid out in metres along a-b and a-d."""
        w=ln(sub(b,a))/100; h=ln(sub(d,a))/100; o=(a[0]+a[1])/100; uv=[(o,0),(o+w,0),(o+w,h),(o,h)]
        if swap: uv=[(q,p) for p,q in uv]
        s.poly(m,[a,b,c,d],uv,out)
    def box(s,m,lo,hi,faces="xXyYzZ",swap=False):
        x,y,z=lo; X,Y,Z=hi
        F={"y":((x,y,Z),(X,y,Z),(X,y,z),(x,y,z),(0,-1,0)),"Y":((X,Y,Z),(x,Y,Z),(x,Y,z),(X,Y,z),(0,1,0)),"x":((x,Y,Z),(x,y,Z),(x,y,z),(x,Y,z),(-1,0,0)),"X":((X,y,Z),(X,Y,Z),(X,Y,z),(X,y,z),(1,0,0)),"Z":((x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z),(0,0,1)),"z":((x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(0,0,-1))}
        for f in faces: s.quad(m,*F[f],swap=swap)
    def slab(s,m,p,th,side):
        """A roof plane: textured top, trim underneath and around the edge. p = eave left, eave right, ridge right, ridge left."""
        q=[(a[0],a[1],a[2]-th) for a in p]; s.quad(m,p[3],p[2],p[1],p[0],(0,0,1)); s.quad(side,*q,(0,0,-1)); c=mul(add(add(p[0],p[1]),add(p[2],p[3])),.25)
        for i in range(4): a,b=p[i],p[(i+1)%4]; mid=mul(add(a,b),.5); s.quad(side,a,b,q[(i+1)%4],q[i],(mid[0]-c[0],mid[1]-c[1],0))
    def tube(s,m,path,rad,seg=8,cap=True,col=None,vscale=1):
        """A round tube along a path. rad is a number or one radius per point."""
        R=rad if isinstance(rad,(list,tuple)) else[rad]*len(path); rings=[]; L=0; up=(0,0,1)
        for i,p in enumerate(path):
            d=nrm(sub(path[min(i+1,len(path)-1)],path[max(i-1,0)])); a=cross(d,up); a=nrm(a) if ln(a)>.05 else(1,0,0); e=cross(a,d)
            if i: L+=ln(sub(p,path[i-1]))
            rings.append([(add(p,add(mul(a,R[i]*math.cos(t)),mul(e,R[i]*math.sin(t)))),add(mul(a,math.cos(t)),mul(e,math.sin(t))),(k/seg*vscale*max(.2,R[0]*6.28/100),L/100)) for k in range(seg+1) for t in[k/seg*2*math.pi]])
        for i in range(len(rings)-1):
            for k in range(seg):
                q=[rings[i][k],rings[i][k+1],rings[i+1][k+1],rings[i+1][k]]; cc=[col(i),col(i),col(i+1),col(i+1)] if col else None
                s.poly(m,[x[0] for x in q],[x[2] for x in q],q[0][1],cc,[x[1] for x in q])
        if cap:
            for r,sg in((rings[0],-1),(rings[-1],1)): d=nrm(sub(path[-1],path[-2]) if sg>0 else sub(path[0],path[1])); s.poly(m,[x[0] for x in r[:-1]],[(x[1][0],x[1][1]) for x in r[:-1]],d)
    def save(s,path,mats,nanite=False,collide=False,uvsets=1,keep_degenerate=False):
        dm=unreal.new_object(unreal.DynamicMesh); V=unreal.Vector; V2=unreal.Vector2D
        ids=sorted(s.b)
        if uvsets>1: unreal.GeometryScript_UVs.set_num_uv_sets(dm,uvsets)
        for i,m in enumerate(ids):
            b=s.b[m]; g=unreal.GeometryScriptSimpleMeshBuffers()
            g.set_editor_property("vertices",[V(*p) for p in b["v"]]); g.set_editor_property("normals",[V(*p) for p in b["n"]]); g.set_editor_property("uv0",[V2(*p) for p in b["uv"]])
            if uvsets>1: g.set_editor_property("uv1",[V2(*p) for p in b["u1"]])
            if uvsets>2: g.set_editor_property("uv2",[V2(*p) for p in b["u2"]])
            g.set_editor_property("vertex_colors",[unreal.LinearColor(*c) for c in b["c"]]); g.set_editor_property("triangles",[unreal.IntVector(*t) for t in b["t"]])
            unreal.GeometryScript_MeshEdits.append_buffers_to_mesh(dm,g,i)
        E=unreal.EditorAssetLibrary; ml=[]
        for m in ids:
            x=unreal.StaticMaterial(); x.set_editor_property("material_interface",unreal.load_asset(mats[m])); x.set_editor_property("material_slot_name",m); ml.append(x)
        if E.does_asset_exist(path):
            sm=unreal.load_asset(path); o=unreal.GeometryScriptCopyMeshToAssetOptions(); o.set_editor_property("enable_recompute_normals",False); o.set_editor_property("enable_recompute_tangents",True)
            unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm,sm,o,unreal.GeometryScriptMeshWriteLOD())
        else:
            o=unreal.GeometryScriptCreateNewStaticMeshAssetOptions(); o.set_editor_property("enable_recompute_normals",False); o.set_editor_property("enable_recompute_tangents",True); o.set_editor_property("enable_nanite",nanite)
            sm=unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,path,o)[0]
        sm.set_editor_property("static_materials",ml)
        if collide: sm.get_editor_property("body_setup").set_editor_property("collision_trace_flag",unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        assert E.save_loaded_asset(sm),f"{path} did not save. Lock it first with git lfs lock."
        return f"{path.split('/')[-1]} tris {s.ntri} slots {ids}"
