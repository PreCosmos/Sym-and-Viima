"""A TRELLIS body takes the place of a model of the game: stood upright, the same size, the same spot, simpler, one painting.
   fit.py -- BODY.glb OLD.glb OUT.glb PAINT.png faces pitch yaw axis      (axis: the measure that has to agree, x y z or 'box')"""
import bpy,sys,math,json,struct
import numpy as np
from mathutils import Matrix
body,old,out,pic,faces,pitch,yaw,axis,*more=sys.argv[sys.argv.index("--")+1:]
more=[float(x) for x in more] or [1,1,1]      # stretched on purpose: x y z
def box(objs): P=np.array([o.matrix_world@v.co for o in objs for v in o.data.vertices]); return P.min(0),P.max(0)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=old); olds=[o for o in bpy.data.objects if o.type=="MESH"]; lo,hi=box(olds)
for o in olds: bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=body); o=[x for x in bpy.data.objects if x.type=="MESH"][0]; me=o.data
M=Matrix.Rotation(math.radians(float(pitch)),4,"X")@o.matrix_world
if yaw=="pca":
    q=np.array([M@v.co for v in me.vertices]); w,v_=np.linalg.eigh(np.cov((q-q.mean(0))[:,:2].T)); M=Matrix.Rotation(-math.atan2(v_[1,1],v_[0,1]),4,"Z")@M
    q=np.array([M@v.co for v in me.vertices]); w,v_=np.linalg.eigh(np.cov((q-q.mean(0)).T)); e=v_[:,2]*np.sign(v_[0,2]); M=Matrix.Rotation(math.atan2(e[2],e[0]),4,"Y")@M
else: M=Matrix.Rotation(math.radians(float(yaw)),4,"Z")@M
o.parent=None; o.matrix_world=Matrix(); me.transform(M)
# loose crumbs of a painted shadow
import bmesh
b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); seen=set(); parts=[]
for v in b.verts:
    if v in seen: continue
    st=[v]; seen.add(v); g=[]
    while st:
        x=st.pop(); g.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y)
    parts.append(g)
big=max(map(len,parts)); bmesh.ops.delete(b,geom=[v for g in parts if len(g)<big*.012 for v in g],context="VERTS"); b.to_mesh(me); b.free()
high=o; low=o.copy(); low.data=me.copy(); bpy.context.collection.objects.link(low); me=low.data
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=2e-4); b.to_mesh(me); b.free()
def simpler(o,n):
    d=o.modifiers.new("d","DECIMATE"); d.ratio=min(1,n/max(1,len(o.data.polygons))); d.use_collapse_triangulate=True
    m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=m; return m
r=low.modifiers.new("r","REMESH"); r.mode="VOXEL"; r.voxel_size=max(low.dimensions)/230; r.use_smooth_shade=True
bpy.context.view_layer.update(); m=bpy.data.meshes.new_from_object(low.evaluated_get(bpy.context.evaluated_depsgraph_get())); low.modifiers.clear(); low.data=m
b=bmesh.new(); b.from_mesh(m); seen=set(); parts=[]           # hollows inside and crumbs go
for v in b.verts:
    if v in seen: continue
    st=[v]; seen.add(v); g=[]
    while st:
        x=st.pop(); g.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y)
    parts.append(g)
big=max(map(len,parts)); vol=lambda g:sum((f.calc_center_median().dot(f.normal)*f.calc_area()) for f in {f for v in g for f in v.link_faces})
bmesh.ops.delete(b,geom=[v for g in parts if len(g)<big*.004 or (len(g)<big and vol(g)<0) for v in g],context="VERTS"); b.to_mesh(m); b.free(); print("VOX",len(m.polygons),len(parts))
me=simpler(low,float(faces)); me.shade_smooth()
bpy.ops.object.select_all(action="DESELECT"); low.select_set(True); bpy.context.view_layer.objects.active=low
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.004); bpy.ops.object.mode_set(mode="OBJECT")
# the painting is carried over from the full body
img=next(nd.image for m in high.data.materials for nd in m.node_tree.nodes if nd.type=="TEX_IMAGE" and any(l.to_socket.name=="Base Color" for l in nd.outputs[0].links))
def plain(name,im,out):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); x=t.nodes.new("ShaderNodeTexImage"); x.image=im; u=t.nodes.new("ShaderNodeOutputMaterial")
    if out: e=t.nodes.new("ShaderNodeEmission"); t.links.new(x.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],u.inputs[0])
    t.nodes.active=x; return m
high.data.materials.clear(); high.data.materials.append(plain("h",img,True)); base=bpy.data.images.new("bake",1024,1024); me.materials.clear(); me.materials.append(plain("l",base,False))
sc=bpy.context.scene; sc.render.engine="CYCLES"; sc.cycles.device="CPU"; sc.cycles.samples=4; ext=max(low.dimensions)
high.select_set(True); bpy.ops.object.bake(type="EMIT",use_selected_to_active=True,cage_extrusion=ext*.03,max_ray_distance=ext*.08,margin=8)
o=low; base.filepath_raw=pic; base.file_format="PNG"; base.save()
a,c=box([o]); s=(hi-lo)/(c-a); s=s if axis=="box" else np.repeat(s["xyz".index(axis)],3)*np.array(more); mid=(lo+hi)/2-(a+c)/2*s; mid[2]=lo[2]-a[2]*s[2]
me.transform(Matrix.Translation(mid.tolist())@Matrix.Diagonal([*s.tolist(),1])); me.shade_smooth(); me.calc_loop_triangles()
uv=me.uv_layers.active.data; V={}; P=[];N=[];U=[];I=[]
for t in me.loop_triangles:
    for li in t.loops:
        vi=me.loops[li].vertex_index; u=uv[li].uv; k=(vi,round(u.x,5),round(u.y,5))
        if k not in V: V[k]=len(P); q=me.vertices[vi]; P.append((q.co.x,q.co.z,-q.co.y)); N.append((q.normal.x,q.normal.z,-q.normal.y)); U.append((max(u.x,0),1-u.y))
        I.append(V[k])
z=len(P); P+=[P[0]]*3; N+=[N[0]]*3; U+=[(-1,0)]*3; I+=[z,z+1,z+2]                # the mark by which the importer knows a painted model
B=bytearray(); ac=[];bv=[]
for arr,kind,ct in ((np.array(P,np.float32),"VEC3",5126),(np.array(N,np.float32),"VEC3",5126),(np.array(U,np.float32),"VEC2",5126),(np.tile(np.float32([.6,.6,.6,.92]),(len(P),1)),"VEC4",5126),(np.array(I,np.uint32),"SCALAR",5125)):
    bv.append({"buffer":0,"byteOffset":len(B),"byteLength":arr.nbytes}); a={"bufferView":len(bv)-1,"componentType":ct,"count":len(arr),"type":kind}
    if kind=="VEC3": a["min"]=arr.min(0).tolist(); a["max"]=arr.max(0).tolist()
    ac.append(a); B+=arr.tobytes()
j={"asset":{"version":"2.0","generator":"art/blender/fit.py"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"Body"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2,"COLOR_0":3},"indices":4,"material":0}]}],"materials":[{"name":"toon"}],"accessors":ac,"bufferViews":bv,"buffers":[{"byteLength":len(B)}]}
J=json.dumps(j).encode(); J+=b" "*(-len(J)%4); open(out,"wb").write(struct.pack("<III",0x46546C67,2,28+len(J)+len(B))+struct.pack("<II",len(J),0x4E4F534A)+J+struct.pack("<II",len(B),0x004E4942)+bytes(B))
print("FIT",out.split("/")[-1],len(I)//3,"size",np.round(hi-lo,2),"->",np.round(box([o])[1]-box([o])[0],2))
