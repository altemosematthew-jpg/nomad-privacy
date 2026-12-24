"""Small kit for the 3D mark. Picture coordinates everywhere: x right, y up, z towards the viewer."""
import bpy, math, time, sys, numpy as np
D="/home/claude/r3d/"
def B(P): P=np.asarray(P,np.float64); return np.stack([P[...,0],-P[...,2],P[...,1]],-1)
def nrm(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def sm(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def lin(h): h=h.lstrip("#"); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return tuple(q/12.92 if q<=.04045 else ((q+.055)/1.055)**2.4 for q in c)
def start(): bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene
def obj(name,V,F,uv=None,mats=(),mi=None):
    me=bpy.data.meshes.new(name); V=B(V).reshape(-1,3); F=np.asarray(F,np.int32); k=F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set("co",V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index",F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start",np.arange(0,F.size,k,dtype=np.int32))
    if mi is not None: me.polygons.foreach_set("material_index",np.asarray(mi,np.int32))
    if uv is not None: u=me.uv_layers.new(name="UV"); u.data.foreach_set("uv",np.asarray(uv,np.float32)[F].ravel())
    me.polygons.foreach_set("use_smooth",np.ones(len(F),bool)); me.update(calc_edges=True); me.validate(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); [me.materials.append(m) for m in mats]; return o
def grid(n,m,wrap=False):
    i,j=np.meshgrid(np.arange(n-1),np.arange(m if wrap else m-1),indexing="ij"); j2=(j+1)%m; return np.stack([i*m+j,(i+1)*m+j,(i+1)*m+j2,i*m+j2],-1).reshape(-1,4)
def tape(name,S,U,V,t,mats,capmat=None,k=6):
    """A strip with thickness. S: n×m×3 middle surface, U,V: print coordinates n×m. mats: front, back, edge."""
    n,m=S.shape[:2]; Tu=np.gradient(S,axis=0); Tv=np.gradient(S,axis=1); N=nrm(np.cross(Tu,Tv)); r=t/2; W=nrm(Tv)
    th=np.linspace(0,math.pi,k+2)[1:-1]
    front=S+N*r; back=S-N*r; e1=[S[:,-1]+W[:,-1]*r*math.sin(a)+N[:,-1]*r*math.cos(a) for a in th]; e0=[S[:,0]-W[:,0]*r*math.sin(a)-N[:,0]*r*math.cos(a) for a in th]
    G=np.concatenate([front,np.stack(e1,1),back[:,::-1],np.stack(e0,1)],1); M=G.shape[1]; Vv=np.concatenate([V,np.repeat(V[:,-1:],k,1),V[:,::-1],np.repeat(V[:,:1],k,1)],1); Uu=np.concatenate([U,np.repeat(U[:,-1:],k,1),U[:,::-1],np.repeat(U[:,:1],k,1)],1)
    F=grid(n,M,True); j=np.tile(np.arange(M),n-1); mi=np.where(j<m-1,0,np.where((j>=m+k)&(j<2*m+k-1),1,2)); o=obj(name,G,F[:,::-1],np.stack([Uu,Vv],-1).reshape(-1,2),mats,mi)
    for a,s in ((0,1),(n-1,-1)):   # closed ends
        P=G[a]; c=P.mean(0,keepdims=True); q=np.arange(M); T=np.stack([np.full(M,M),q if s>0 else (q+1)%M,(q+1)%M if s>0 else q],-1); obj(name+"cap%d"%a,np.concatenate([P,c]),T,None,(mats[2],))
    return o
# ---------------------------------------------------------------- materials
def mat(name): m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; return m,nt,nt.nodes["Principled BSDF"]
def img(nt,f,data=False,ext="REPEAT",interp="Cubic"): n=nt.nodes.new("ShaderNodeTexImage"); n.image=bpy.data.images.load(D+f if "/" not in f else f,check_existing=True); n.image.colorspace_settings.name="Non-Color" if data else "sRGB"; n.extension=ext; n.interpolation=interp; return n
def gold(name,pr=None,per=1.,base="#F7B733",rough=.20,ink="#2B1200",off=0.,flip=False,brush=.0,inkrough=.45,emboss=.0,hue=None):
    m,nt,b=mat(name); L=nt.links; b.inputs["Metallic"].default_value=1; b.inputs["Base Color"].default_value=(*lin(base),1); b.inputs["Roughness"].default_value=rough; b.inputs["Specular Tint"].default_value=(1,.95,.8,1)
    if pr:
        uv=nt.nodes.new("ShaderNodeUVMap"); uv.uv_map="UV"; mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=((-1 if flip else 1)/per,1,1); mp.inputs["Location"].default_value=(off/per,0,0); L.new(uv.outputs[0],mp.inputs[0]); t=img(nt,f"print_{pr}.png",True); L.new(mp.outputs[0],t.inputs[0])
        for s,a,z in (("Base Color",lin(base),lin(ink)),): x=nt.nodes.new("ShaderNodeMix"); x.data_type="RGBA"; x.inputs[6].default_value=(*a,1); x.inputs[7].default_value=(*z,1); L.new(t.outputs[0],x.inputs[0]); L.new(x.outputs[2],b.inputs[s])
        iv=nt.nodes.new("ShaderNodeMath"); iv.operation="SUBTRACT"; iv.inputs[0].default_value=1; L.new(t.outputs[0],iv.inputs[1]); L.new(iv.outputs[0],b.inputs["Metallic"]); rr=nt.nodes.new("ShaderNodeMapRange"); rr.inputs[3].default_value=rough; rr.inputs[4].default_value=inkrough; L.new(t.outputs[0],rr.inputs[0]); L.new(rr.outputs[0],b.inputs["Roughness"])
        if emboss: bu=nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=abs(emboss); bu.inputs["Distance"].default_value=.02; bu.invert=emboss<0; L.new(t.outputs[0],bu.inputs["Height"]); L.new(bu.outputs[0],b.inputs["Normal"])
    return m
def flat(name,base,rough=.35,coat=0.,metal=0.,spec=.5,coatr=.05): m,nt,b=mat(name); b.inputs["Base Color"].default_value=(*lin(base),1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal; b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=coatr; b.inputs["Specular IOR Level"].default_value=spec; return m
# ---------------------------------------------------------------- the world
def globe(R=1.,c=(0,0,0),lon=20.,lat=16.,roll=0.,sea="#1F3FF0",land="#FFF1D2",n=1100,lift=.022,relief=.035,searough=.16,landrough=.55,coat=.6,landmetal=0.,glow=.07):
    L=np.load(D+"land.npy"); H=np.load(D+"hgt.npy"); m=n//2; la=np.linspace(-90,90,m+1); lo=np.linspace(-180,180,n+1); X=((lo+180)/360*(L.shape[1]-1)); Y=((90-la)/180*(L.shape[0]-1)); xi=X.astype(int); yi=Y.astype(int); l=L[np.ix_(yi,xi)]; h=H[np.ix_(yi,xi)]; l=np.clip((l-.25)/.5,0,1); r=R*(1+lift*l*l*(3-2*l)+relief*h*l)
    A,O=np.meshgrid(np.radians(la),np.radians(lo-lon),indexing="ij"); P=np.stack([np.cos(A)*np.sin(O),np.sin(A),np.cos(A)*np.cos(O)],-1)*r[...,None]; a=math.radians(lat); y=P[...,1]*math.cos(a)-P[...,2]*math.sin(a); z=P[...,1]*math.sin(a)+P[...,2]*math.cos(a); x=P[...,0]; q=math.radians(roll); P=np.stack([x*math.cos(q)-y*math.sin(q),x*math.sin(q)+y*math.cos(q),z],-1)+np.array(c)
    M,nt,b=mat("world"); k=nt.links; uv=nt.nodes.new("ShaderNodeUVMap"); uv.uv_map="UV"; f=D+"landmask.png"
    import os
    if not os.path.exists(f):
        import cv2; cv2.imwrite(f,(np.clip((L-.42)/.16,0,1)*255).astype(np.uint8))
    t=img(nt,"landmask.png",True); k.new(uv.outputs[0],t.inputs[0]); x=nt.nodes.new("ShaderNodeMix"); x.data_type="RGBA"; x.inputs[6].default_value=(*lin(sea),1); x.inputs[7].default_value=(*lin(land),1); k.new(t.outputs[0],x.inputs[0]); k.new(x.outputs[2],b.inputs["Base Color"]); k.new(x.outputs[2],b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=glow
    rr=nt.nodes.new("ShaderNodeMapRange"); rr.inputs[3].default_value=searough; rr.inputs[4].default_value=landrough; k.new(t.outputs[0],rr.inputs[0]); k.new(rr.outputs[0],b.inputs["Roughness"]); co=nt.nodes.new("ShaderNodeMapRange"); co.inputs[3].default_value=coat; co.inputs[4].default_value=0; k.new(t.outputs[0],co.inputs[0]); k.new(co.outputs[0],b.inputs["Coat Weight"]); b.inputs["Coat Roughness"].default_value=.04
    if landmetal: mm=nt.nodes.new("ShaderNodeMapRange"); mm.inputs[4].default_value=landmetal; k.new(t.outputs[0],mm.inputs[0]); k.new(mm.outputs[0],b.inputs["Metallic"])
    U=np.stack(np.meshgrid((la+90)/180,(lo+180)/360,indexing="ij")[::-1],-1).reshape(-1,2); return obj("globe",P,grid(m+1,n+1)[:,::-1],U,(M,))
# ---------------------------------------------------------------- light and camera
def light(boxes,sky=((-1,.05,.04,.10),(-.1,.16,.13,.20),(.35,.75,.70,.66),(1,1.5,1.45,1.35)),strength=1.,w=1024):
    """boxes: (x,y,z direction, half width, half height in degrees, softness, r,g,b)."""
    h=w//2; v,u=np.mgrid[0:h,0:w]; la=((v+.5)/h-.5)*math.pi; lo=((u+.5)/w-.5)*2*math.pi; X=np.cos(la)*np.cos(lo); Yb=-np.cos(la)*np.sin(lo); Z=np.sin(la); d=np.stack([X,Z,-Yb],-1)   # back to picture axes
    s=np.array(sky); I=np.stack([np.interp(d[...,1],s[:,0],s[:,i]) for i in (1,2,3)],-1)
    for x,y,z,a,b,so,*col in boxes:
        c=nrm(np.array([x,y,z],float)); r=nrm(np.cross([0,1,.001],c)); q=np.cross(c,r); f=d@c; ax=np.degrees(np.arctan2(d@r,f)); ay=np.degrees(np.arctan2(d@q,np.hypot(f,d@r))); k=np.clip((a-np.abs(ax))/so+.5,0,1)*np.clip((b-np.abs(ay))/so+.5,0,1)*(f>0); I=I*(1-k[...,None])+np.array(col)*k[...,None]
    im=bpy.data.images.new("env",w,h,float_buffer=True,alpha=False); im.colorspace_settings.name="Linear Rec.709"; im.pixels.foreach_set(np.concatenate([I,np.ones((h,w,1))],-1).astype(np.float32).ravel()); im.update()
    W=bpy.data.worlds.new("w"); bpy.context.scene.world=W; W.use_nodes=True; nt=W.node_tree; t=nt.nodes.new("ShaderNodeTexEnvironment"); t.image=im; bg=nt.nodes["Background"]; bg.inputs[1].default_value=strength; nt.links.new(t.outputs[0],bg.inputs[0]); W.cycles.sampling_method="MANUAL"; W.cycles.sample_map_resolution=1024
def lamp(p,to,size,energy,col=(1,1,1),spec=1.):
    L=bpy.data.lights.new("l","AREA"); L.shape="DISK"; L.energy=energy; L.size=size; L.color=col; L.specular_factor=spec; o=bpy.data.objects.new("l",L); bpy.context.scene.collection.objects.link(o); from mathutils import Vector; a=Vector(B(p)); o.location=a; o.rotation_euler=(Vector(B(to))-a).to_track_quat("-Z","Y").to_euler(); return o
def shoot(f,size=400,spp=48,span=3.2,c=(0,0),dist=11.,view="Khronos PBR Neutral",expo=0.,look=None):
    s=bpy.context.scene; s.render.engine="CYCLES"; s.cycles.device="CPU"; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.denoiser="OPENIMAGEDENOISE"; s.cycles.max_bounces=6; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.015; s.cycles.sample_clamp_indirect=8; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False
    k=bpy.data.cameras.new("c"); k.type="PERSP"; k.sensor_width=36; k.lens=36*dist/span; o=bpy.data.objects.new("c",k); s.collection.objects.link(o); o.location=B((c[0],c[1],dist)); o.rotation_euler=(math.pi/2,0,0); s.camera=o
    s.view_settings.view_transform=view; s.view_settings.exposure=expo; s.render.film_transparent=True; s.render.resolution_x=s.render.resolution_y=size; s.render.image_settings.file_format="PNG"; s.render.image_settings.color_mode="RGBA"; s.render.image_settings.color_depth="16"; s.render.filepath=f; t=time.time(); bpy.ops.render.render(write_still=True); print("rendered",f,round(time.time()-t,1),"s",flush=True)
