"""Lays a painting over a model of the game without touching its shape.
  views IN.glb SHEET.png        four sides on one sheet (front, left / back, right)
  lay   IN.glb OUT.glb PAINT    every triangle takes its place on the sheet from the side that sees it best (TEXCOORD_0; u<0 = nobody sees it).
                                Where a painting ends in the middle of a surface, the surface gets cut. That is too heavy for the
                                distance, so the mesh <name>_far holds the same thing uncut. tools/toon_import.gd makes one of both."""
import bpy,sys,os,json,struct,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
KEEP=("leaves","window","lamp","glow","pane","crystal","pool","stream","invi")
UP=math.radians(22)
def load(f):
    b=open(f,"rb").read(); n=struct.unpack("<I",b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
    T={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8}; W={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}
    def acc(i):
        a=j["accessors"][i]; v=j["bufferViews"][a["bufferView"]]; w=W[a["type"]]; t=T[a["componentType"]]; o=v.get("byteOffset",0)+a.get("byteOffset",0); s=v.get("byteStride",0); z=np.dtype(t).itemsize*w
        if s and s!=z: r=np.frombuffer(B,np.uint8,s*(a["count"]-1)+z,o); r=np.lib.stride_tricks.as_strided(r,(a["count"],z),(s,1)).copy().view(t)
        else: r=np.frombuffer(B,t,a["count"]*w,o)
        r=r.reshape(-1,w); return r.astype(np.float32)/np.iinfo(t).max if a.get("normalized") else r
    out=[]
    for m in j["meshes"]:
        for p in m["primitives"]: out.append((j["materials"][p["material"]]["name"],{k:acc(i).copy() for k,i in p["attributes"].items()},acc(p["indices"]).reshape(-1,3).astype(np.int64)))
    return j,out
def save(f,j,prims):
    B=bytearray(); ac=[]; bv=[]
    def put(a,kind,target):
        while len(B)%4: B.append(0)
        bv.append({"buffer":0,"byteOffset":len(B),"byteLength":a.nbytes,"target":target}); d={"bufferView":len(bv)-1,"componentType":5125 if a.dtype==np.uint32 else 5126,"count":len(a),"type":kind}
        if kind=="VEC3": d["min"]=a.min(0).tolist(); d["max"]=a.max(0).tolist()
        B.extend(a.tobytes()); ac.append(d); return len(ac)-1
    k=0
    for m in j["meshes"]:
        for p in m["primitives"]:
            _,at,ix=prims[k]; k+=1; p["attributes"]={n:put(a.astype(np.float32),"VEC%d"%a.shape[1],34962) for n,a in at.items()}; p["indices"]=put(ix.astype(np.uint32).ravel(),"SCALAR",34963)
    j["accessors"]=ac; j["bufferViews"]=bv; j["buffers"]=[{"byteLength":len(B)}]; J=json.dumps(j,separators=(",",":")).encode(); J+=b" "*(-len(J)%4); B+=b"\0"*(-len(B)%4)
    open(f,"wb").write(struct.pack("<III",0x46546C67,2,28+len(J)+len(B))+struct.pack("<II",len(J),0x4E4F534A)+J+struct.pack("<II",len(B),0x004E4942)+bytes(B))
def finer(at,ix,most):
    """splits edges longer than `most`; decided by the edge alone, so no cracks"""
    while True:
        P=at["POSITION"]; e=np.linalg.norm(P[ix]-P[np.roll(ix,-1,1)],axis=2); far=e>most; far&=e>=e.max(1,keepdims=True)-1e-5
        hit=far.any(1)
        if not hit.any(): return at,ix
        # the longest edge in two, on both sides of it at once because its neighbour measures the same edge
        t=ix[hit]; k=far[hit].argmax(1); r=np.arange(len(t)); a,b,c=t[r,k],t[r,(k+1)%3],t[r,(k+2)%3]; u,w=np.unique(np.sort(np.stack([a,b],1),1),axis=0,return_inverse=True); n0=len(P); w=w.ravel()+n0
        for n,v in at.items():
            m=(v[u[:,0]]+v[u[:,1]])/2
            if n=="NORMAL": m/=np.maximum(np.linalg.norm(m,axis=1,keepdims=True),1e-6)
            at[n]=np.vstack([v,m.astype(np.float32)])
        ix=np.vstack([ix[~hit],np.stack([a,w,c],1),np.stack([w,b,c],1)])
def cams(P):
    lo,hi=P.min(0),P.max(0); c=(lo+hi)/2; out=[]
    for a in (0,90,180,270):
        a=math.radians(a); d=np.array([math.sin(a)*math.cos(UP),math.sin(UP),math.cos(a)*math.cos(UP)]); r=np.array([math.cos(a),0,-math.sin(a)]); u=np.cross(d,r); out.append((d,r,u))
    half=max(max(abs((P-c)@r).max(),abs((P-c)@u).max()) for d,r,u in out)*1.04
    return c,half,out
CELL=((0,1),(1,1),(0,0),(1,0))      # bottom-left counted cells of front,left,back,right
import os
CELLPX=int(os.environ.get("CELL","1024"))
mode,f,o=sys.argv[sys.argv.index("--")+1:][:3]; j,pr=load(f)
if mode=="lay" and j["asset"].get("extras",{}).get("painted"): sys.exit("LAID already "+f)
for _p in pr: _p[1].pop("TEXCOORD_1",None)
if "square" in f: KEEP+=("toon_plain",)       # the notes on the board
keep=lambda n:n.startswith(KEEP); solid=[p for p in pr if not keep(p[0])]
P=np.vstack([p[1]["POSITION"] for p in solid]); c,half,cs=cams(P); Z=lambda v:np.stack([v[:,0],-v[:,2],v[:,1]],1)
if mode=="views":
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    for n,at,ix in pr:
        if n.startswith("leaves"): continue
        me=bpy.data.meshes.new(n); me.from_pydata(Z(at["POSITION"]).tolist(),[],ix.tolist()); a=me.color_attributes.new("c","FLOAT_COLOR","POINT"); col=at["COLOR_0"]; ao=col[:,3:4] if col.shape[1]>3 else 1; col=np.hstack([col[:,:3]**2.2*(.45+.55*ao),np.ones((len(col),1))]) if col.shape[1]>3 else np.hstack([col**2.2,np.ones((len(col),1))])
        a.data.foreach_set("color",col.astype(np.float32).ravel()); me.normals_split_custom_set_from_vertices(Z(at["NORMAL"]).tolist()); s.collection.objects.link(bpy.data.objects.new(n,me))
    s.render.engine="BLENDER_WORKBENCH"; h=s.display.shading; h.light="STUDIO"; h.color_type="VERTEX"; h.show_cavity=True; h.show_shadows=False; h.show_specular_highlight=False
    s.render.film_transparent=True; s.view_settings.view_transform="Standard"; s.render.resolution_x=s.render.resolution_y=CELLPX; s.display.render_aa="16"
    cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera=cam; cam.data.type="ORTHO"; cam.data.ortho_scale=half*2; cam.data.clip_end=half*20
    sheet=np.zeros((CELLPX*2,CELLPX*2,4),np.float32)
    for (d,r,u),(x,y) in zip(cs,CELL):
        v=Vector(Z(d[None])[0]); cam.location=Vector(Z(c[None])[0])+v*half*8; cam.rotation_euler=(-v).to_track_quat("-Z","Y").to_euler(); s.render.filepath=o+"_one.png"; bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(o+"_one.png",check_existing=False); px=np.empty(CELLPX*CELLPX*4,np.float32); im.pixels.foreach_get(px); sheet[y*CELLPX:(y+1)*CELLPX,x*CELLPX:(x+1)*CELLPX]=px.reshape(CELLPX,CELLPX,4); bpy.data.images.remove(im)
    im=bpy.data.images.new("s",CELLPX*2,CELLPX*2,alpha=True); im.pixels.foreach_set(sheet.ravel()); im.filepath_raw=o; im.file_format="PNG"; im.save()
else:
    pr0=[(n,None,ix) for n,at,ix in pr]
    whole=[(n,{k:v.copy() for k,v in at.items()},ix.copy()) for n,at,ix in pr if not keep(n)]
    pr=[(n,*(finer(at,ix,.9) if not keep(n) else (at,ix))) for n,at,ix in pr]
    V=[];F=[];k=0
    for n,at,ix in pr:
        if n.startswith("leaves"): continue
        V.append(at["POSITION"]); F.append(ix+k); k+=len(at["POSITION"])
    tree=BVHTree.FromPolygons(np.vstack(V).tolist(),np.vstack(F).tolist()); new=[]; A=[0,0]
    for far,n,at,ix in [(False,*p) for p in pr]+[(True,*p) for p in whole]:
        if keep(n): new.append((n,at,ix)); continue
        # where something stands in front, the surface is cut finer and finer until every piece is either seen or not
        done=[];todo=ix; big=np.linalg.norm(at["POSITION"][ix]-at["POSITION"][np.roll(ix,-1,1)],axis=2).max(1)>.45
        for level in range(7):
            p=at["POSITION"][todo]; fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); area=np.linalg.norm(fn,axis=1); fn/=np.maximum(area[:,None],1e-12); size=np.linalg.norm(p-np.roll(p,-1,1),axis=2).max(1)
            score=np.stack([fn@d for d,_,_ in cs],1); order=np.argsort(-score,1); best=np.full(len(todo),-1); split=np.zeros(len(todo),bool)
            pts=np.concatenate([p.mean(1)[:,None],p.mean(1)[:,None]*.1+p*.9],1)+fn[:,None]*.004
            for t in range(len(todo)):
                for q in order[t]:
                    if score[t,q]<.06: break
                    d=Vector(cs[q][0]); free=sum(tree.ray_cast(Vector(x)+d*.006,d)[0] is None for x in pts[t].tolist())
                    if free==4 or far and free>1: best[t]=q; break
                    if far: continue
                    if free and big[t] and size[t]>(.07 if n=="wall" else .1) and level<6: split[t]=True; break
                    if free>=3: best[t]=q; break
            k=~split; done.append((todo[k],best[k],area[k])); 
            if not split.any(): break
            a,b,c3=todo[split].T; n0=len(at["POSITION"]); m=len(a)
            for nn,v in at.items(): at[nn]=np.vstack([v,(v[a]+v[b])/2,(v[b]+v[c3])/2,(v[c3]+v[a])/2]).astype(np.float32)
            ab=np.arange(m)+n0; bc=ab+m; ca=bc+m; big=np.ones(4*m,bool); todo=np.vstack([np.stack(x,1) for x in ((a,ab,ca),(ab,b,bc),(ca,bc,c3),(ab,bc,ca))])
        ix=np.vstack([x[0] for x in done]); best=np.concatenate([x[1] for x in done]); area=np.concatenate([x[2] for x in done])
        if not far: A[0]+=area[best>=0].sum(); A[1]+=area.sum()
        # one copy of a corner for every side that paints it
        key=ix.ravel()*5+np.repeat(best+1,3); u,inv=np.unique(key,return_inverse=True); vi,si=u//5,u%5-1; at={m:a[vi].copy() for m,a in at.items()}; uv=np.full((len(u),2),-1.0,np.float32)
        for q,((d,r,up),(x,y)) in enumerate(zip(cs,CELL)):
            m=si==q; w=at["POSITION"][m]-c; uv[m,0]=(x+.5+(w@r)/(2*half))/2; uv[m,1]=1-(y+.5+(w@up)/(2*half))/2
        at["TEXCOORD_0"]=uv; new.append((n,at,inv.reshape(-1,3)))
    # what no brush reached takes the tone that its colour got elsewhere
    im=bpy.data.images.load(sys.argv[-1]); w,h=im.size; px=np.empty(w*h*4,np.float32); im.pixels.foreach_get(px); px=px.reshape(h,w,4)[:,:,:3]
    from mathutils.kdtree import KDTree
    old=[];now=[]
    for n,at,ix in new:
        if keep(n): continue
        uv=at["TEXCOORD_0"]; m=uv[:,0]>=0; old.append(at["COLOR_0"][m][:,:3]); now.append(px[np.clip(((1-uv[m,1])*h).astype(int),0,h-1),np.clip((uv[m,0]*w).astype(int),0,w-1)])
    old=np.vstack(old);now=np.vstack(now); g=np.unique((old*24).round().astype(int),axis=0,return_inverse=True); cnt=np.bincount(g[1].ravel()); mo=np.stack([np.bincount(g[1].ravel(),old[:,k])/cnt for k in range(3)],1); mn=np.stack([np.bincount(g[1].ravel(),now[:,k])/cnt for k in range(3)],1); kd=KDTree(len(mo))
    for i,x in enumerate(mo): kd.insert(x,i)
    kd.balance()
    for n,at,ix in new:
        if keep(n): continue
        m=np.where(at["TEXCOORD_0"][:,0]<0)[0]; q,inv=np.unique((at["COLOR_0"][m][:,:3]*48).round()/48,axis=0,return_inverse=True)
        if not len(m): continue
        to=np.empty_like(q)
        for i,x in enumerate(q):
            nb=kd.find_n(x,6); ww=np.array([cnt[a[1]]**.5/(a[2]+.02) for a in nb]); r=sum(k*(mn[a[1]]+.03)/(mo[a[1]]+.03) for k,a in zip(ww,nb))/ww.sum(); to[i]=np.clip(x*np.clip(r,.5,2.2),0,1)
        at["COLOR_0"][m,:3]=to[inv.ravel()]
        if at["COLOR_0"].shape[1]>3: at["COLOR_0"][m,3]=at["COLOR_0"][m,3]*.6+.4
    j["asset"].setdefault("extras",{})["painted"]=True
    import glb; new=[[n,*glb.weld(at,ix)] for n,at,ix in new]; near=sum(len(x[2]) for x in new[:len(pr)])
    if near>1.25*sum(len(x[2]) for x in pr0) and near>2500:
        prims=[p for m in j["meshes"] for p in m["primitives"] if not keep(j["materials"][p["material"]]["name"])]
        j["meshes"].append({"name":"far","primitives":[{"material":p["material"],"attributes":{},"indices":0} for p in prims]})
        j["nodes"].append({"name":"painted_far","mesh":len(j["meshes"])-1}); j["scenes"][j.get("scene",0)]["nodes"].append(len(j["nodes"])-1)
    else: new=new[:len(pr)]
    glb.save(o,j,b"",new); print("LAID",f.split("/")[-1],"painted %.0f%%"%(100*A[0]/A[1]),"triangles",sum(len(x[2]) for x in new))
