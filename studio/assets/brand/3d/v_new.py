"""New logo ideas: GT with an arrow for a T, a compass with the ticker's up and down signs as its needle, and the old ticker machine with the world under its glass."""
import sys; sys.path.insert(0,"/home/claude/r3d")
from alt import *
FT="/home/claude/art/fonts/Bricolage-ExtraBold.ttf"
import alt as _alt, kit3d as _k
_g0=_k.globe
def globe(*a,**k): return _g0(*a,**{**k,**dict(coat=.22,searough=.24,glow=.20)})
_alt.globe=globe
def solid(name,au=AU,rough=.17): m=gold(name,rough=rough); goldlin(m,au); return m
def rounded(P,r,k=10):
    P=np.array(P,float); n=len(P); r=np.broadcast_to(r,n); o=[]
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n]; u=nrm(a-b); v=nrm(c-b); h=math.acos(np.clip(u@v,-1,1))/2; d=min(r[i]/math.tan(h),.49*np.linalg.norm(a-b),.49*np.linalg.norm(c-b)); R=d*math.tan(h); m=b+nrm(u+v)*R/math.sin(h); p0=b+u*d-m; p1=b+v*d-m; t0=math.atan2(p0[1],p0[0]); t1=math.atan2(p1[1],p1[0]); dt=(t1-t0+math.pi)%(2*math.pi)-math.pi
        for t in np.linspace(0,1,k): o.append(m+R*np.array([math.cos(t0+dt*t),math.sin(t0+dt*t)]))
    return np.array(o)
def slab(name,P,z,ext,bev,mats,off=0.,x=0.,y=0.,rot=0.,sc=1.):
    """A flat shape with thickness and rounded edges. P is a list of points, or one letter."""
    if isinstance(P,str): cu=bpy.data.curves.new(name,"FONT"); cu.body=P; cu.font=bpy.data.fonts.load(FT,check_existing=True); cu.size=sc; cu.align_x="LEFT"
    else:
        cu=bpy.data.curves.new(name,"CURVE"); cu.dimensions="2D"
        for Q in (P if isinstance(P,list) else [P]): Q=np.array(Q,float); s=cu.splines.new("POLY"); s.points.add(len(Q)-1); s.points.foreach_set("co",np.concatenate([Q*sc,np.zeros((len(Q),1)),np.ones((len(Q),1))],1).ravel()); s.use_cyclic_u=True
    cu.fill_mode="BOTH"; cu.extrude=ext; cu.bevel_depth=bev; cu.bevel_resolution=7; cu.offset=off; cu.resolution_u=32; [cu.materials.append(m) for m in (mats if isinstance(mats,(list,tuple)) else [mats])]; o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o); o.rotation_euler=(math.pi/2,-math.radians(rot),0); o.location=B((x,y,z)); return o
def lathe(name,P,m,n=220,c=(0,0,0)):
    P=np.array(P,float); a=np.linspace(0,2*math.pi,n+1)[:-1]; V=np.stack([P[:,0][:,None]*np.sin(a),np.repeat(P[:,1][:,None],n,1),P[:,0][:,None]*np.cos(a)],-1)+np.array(c); return obj(name,V,grid(len(P),n,True)[:,::-1],None,(m,))
def smooth(P,k=6):
    """Rounds a lathe outline a little so every step catches the light."""
    P=np.array(P,float); 
    for _ in range(k): P=np.concatenate([P[:1],np.stack([P[:-1]*.75+P[1:]*.25,P[:-1]*.25+P[1:]*.75],1).reshape(-1,2),P[-1:]]) if len(P)<400 else P
    return P
def studio(lobes="a",front=(1.30,1.24,1.16),base=(.50,.46,.44),key=430,fill=120): ringlight(LOBES[lobes] if isinstance(lobes,str) else lobes,front=front,base=base); lamp((-2.4,3.6,7.6),(0,0,0),2.2,key,(1,.97,.92)); lamp((4.5,1.8,3),(0,0,0),2.2,fill,(1,.86,.95))
def facet(name,P,zf,z0,m,x0=0.,y0=0.,bev=.012):
    """One sloping face of a chiselled shape, with walls down to z0."""
    P=np.array(P,float); n=len(P); T=np.column_stack([P[:,0]+x0,P[:,1]+y0,zf(P[:,0])]); Q=np.column_stack([P[:,0]+x0,P[:,1]+y0,np.full(n,z0)]); V=B(np.concatenate([T,Q])); ar=.5*np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]); I=list(range(n)) if ar>0 else list(range(n))[::-1]
    F=[I]+[[I[k],I[k]+n,I[(k+1)%n]+n,I[(k+1)%n]] for k in range(n)]; me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],F); me.materials.append(m); me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=3; b.limit_method="ANGLE"; return o
def gt(face="#FFF3DA",arrow=None,gx=-1.70,gy=-1.02,ax=.82,ay=-1.27,hr=.30):
    start(); O=json.load(open(D+"gt.json")); au=solid("au"); fc=flat("face",face,rough=.28,coat=.5,spec=.5); ar=flat("arrow",arrow,rough=.28,coat=.5) if arrow else solid("au2",rough=.13)
    slab("G",O["G"],0.,.17,.05,au,x=gx,y=gy); slab("Gf",O["Gf"],.215,.03,.02,fc,x=gx,y=gy); slab("T",O["A"],.42,.15,.05,au,x=ax,y=ay)
    for n,sg in (("AL",-1),("AR",1)): facet(n,O[n][0],lambda x: .64+hr*(1-np.abs(x)/.80),.55,ar,ax,ay)
    studio(key=520,front=(1.05,1.0,.93))
def compass(tilt=34.,sea="#1E46FF",land="#FFFAEC",down="#D41A00",rim=1.30,w=.205):
    start(); globe(1.30,(0,0,-.80),lon=-55,lat=12,sea=sea,land=land,n=1400,lift=.03,relief=.05,searough=.14); n=900; a=np.linspace(math.pi/2,math.pi/2-2*math.pi,n); m=40; v=np.linspace(-1,1,m); per=PER["money"]; L=per*max(1,round(2*math.pi*rim/(2*w)/per))
    S=np.stack([(rim+v*w)[None,:]*np.cos(a)[:,None],(rim+v*w)[None,:]*np.sin(a)[:,None],np.tile(.13*(1-v**2)-.05,(n,1))],-1); U=np.repeat(np.linspace(0,L,n)[:,None],m,1); V=np.tile((v+1)/2,(n,1)); g=gold("tape","money",per,rough=.17,emboss=-.4); goldlin(g,AU); tape("rim",S,U,V,.09,(g,solid("b"),solid("e",rough=.09))); lathe_=[(rim-w-.02,-.16),(rim-w-.02,.02)]
    q=math.radians(tilt); R=lambda P: np.stack([P[...,0]*math.cos(q)+P[...,1]*math.sin(q),-P[...,0]*math.sin(q)+P[...,1]*math.cos(q),P[...,2]],-1); k=.40; l=1.02; z=.66; dz=.17; gold_=solid("up",rough=.12); red=flat("down",down,rough=.5,coat=.0,spec=.12); cr=flat("plate","#FFF6E3",rough=.35,coat=.4)
    D_=rounded([(0,l+.13),(k+.075,0),(0,-l-.13),(-k-.075,0)],[.05,.07,.05,.07]); slab("plate",R(np.concatenate([D_,np.zeros((len(D_),1))],1))[:,:2],z-.06,.045,.02,cr)
    for sg,mt in ((1,gold_),(-1,red)):
        T=np.array([[0,sg*l,z],[k,0,z],[0,0,z+dz],[-k,0,z],[0,sg*l,z+.03]]); T=R(T); F=np.array([[1,2,4],[2,3,4]] if sg>0 else [[2,1,4],[3,2,4]]); o=obj("n%d"%sg,T,F,None,(mt,)); o.data.polygons.foreach_set("use_smooth",np.zeros(len(F),bool)); s_=o.modifiers.new("b","BEVEL"); s_.width=.012; s_.segments=3
    P=[(.0,.0),(.0,.0)]; an=np.linspace(0,math.pi/2,14); V=np.stack([np.stack([.155*np.cos(t)*np.cos(np.linspace(0,2*math.pi,60,endpoint=False)),.155*np.cos(t)*np.sin(np.linspace(0,2*math.pi,60,endpoint=False)),np.full(60,z+.12+.11*math.sin(t))],-1) for t in an]); obj("pin",V,grid(len(an),60,True),None,(solid("pin",rough=.1),)); studio(front=(1.2,1.14,1.06))
def dome(sea="#1E46FF",land="#FFFAEC",night="#2B1378",band="#FF4B1F",R=1.20,cy=.22,yb=-.98,gr=.90,gy=.20):
    start(); au=solid("au",rough=.15); globe(gr,(0,gy,0),lon=-55,lat=12,sea=sea,land=land,n=1200,lift=.03,relief=.05); b0=R+.12
    lathe("base",smooth([(0,yb-.62),(b0+.16,yb-.62),(b0+.22,yb-.56),(b0+.22,yb-.47),(b0+.14,yb-.41),(b0+.02,yb-.39),(b0,yb-.33)],4),au); lathe("band",[(b0,yb-.34),(b0,yb-.10)],flat("band",band,rough=.3,coat=.4)); lathe("top",smooth([(b0,yb-.11),(b0+.07,yb-.09),(b0+.07,yb),(R+.04,yb+.04),(.60,yb+.06),(0,yb+.06)],4),au)
    lathe("stem",smooth([(.36,yb+.05),(.32,yb+.12),(.12,yb+.16),(.09,yb+.20),(.16,yb+.24),(.26,yb+.27)],3),au); t=np.linspace(0,math.pi/2,40); G=np.concatenate([[(R-.01,yb+.02),(R,cy-.1)],np.stack([R*np.cos(t),cy+R*np.sin(t)],1)]); m,nt,b=mat("glass"); N=nt.nodes; L=nt.links; tr=N.new("ShaderNodeBsdfTransparent"); gl=N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value=.03; lw=N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.30; mr=N.new("ShaderNodeMapRange"); mr.inputs[3].default_value=.045; mr.inputs[4].default_value=.85; L.new(lw.outputs["Fresnel"],mr.inputs[0]); mx=N.new("ShaderNodeMixShader"); L.new(mr.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(gl.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],N["Material Output"].inputs[0]); lathe("glass",G,m,260)
    th=np.linspace(0,math.pi,60); q=R-.02; C=np.concatenate([[(q,yb+.02)],np.stack([q*np.cos(th),cy+q*np.sin(th)],1),[(-q,yb+.02)]]); bk,nt,b=mat("night"); b.inputs["Base Color"].default_value=(*lin(night),1); b.inputs["Emission Color"].default_value=(*lin(night),1); b.inputs["Emission Strength"].default_value=.55; b.inputs["Roughness"].default_value=.9; b.inputs["Specular IOR Level"].default_value=0.; slab("back",C,-.70,.01,0.,bk)
    ty=cy+R; lathe("cap",smooth([(0,ty+.075),(.13,ty+.06),(.15,ty+.03),(.22,ty-.01),(.34,ty-.06)][::-1],3),au); a=np.linspace(-math.pi/2,math.pi/2,24); lathe("ball",np.stack([.105*np.cos(a),ty+.155+.105*np.sin(a)],1),au,80)
    K=np.array([(-1.30,yb-.02,.10),(-1.52,yb-.05,.75),(-1.02,yb-.14,1.45),(-.20,yb-.21,1.70),(.66,yb-.17,1.62),(1.36,yb-.05,1.30),(1.74,yb+.08,.86),(1.70,yb+.13,.44),(1.40,yb+.11,.36)]); u=np.linspace(0,1,len(K)); q=np.linspace(0,1,700); C=np.stack([cspline(u,K[:,i],q) for i in range(3)],-1); w=.225; s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))])/(2*w); v=np.linspace(-1,1,16); S=C[:,None]+np.array([0,1.,0])[None,None]*(v*w)[None,:,None]; g=gold("tape","money",PER["money"],off=.2,rough=.17,emboss=-.4); goldlin(g,AU); tape("tape",S,np.repeat(s[:,None],16,1),np.tile((v+1)/2,(700,1)),.045,(g,solid("bb"),solid("ee",rough=.09))); studio()
def cspline(x,y,q):
    n=len(x); h=np.diff(x); A=np.zeros((n,n)); r=np.zeros(n); A[0,0]=A[-1,-1]=1
    for i in range(1,n-1): A[i,i-1]=h[i-1]; A[i,i]=2*(h[i-1]+h[i]); A[i,i+1]=h[i]; r[i]=3*((y[i+1]-y[i])/h[i]-(y[i]-y[i-1])/h[i-1])
    c=np.linalg.solve(A,r); b=np.diff(y)/h-h*(2*c[:-1]+c[1:])/3; d=np.diff(c)/(3*h); i=np.clip(np.searchsorted(x,q,side="right")-1,0,n-2); t=q-x[i]; return y[i]+b[i]*t+c[i]*t*t+d[i]*t**3
if __name__=="__main__": q,f,size,spp,sp=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]); kw=json.loads(sys.argv[6]) if len(sys.argv)>6 else {}; c=kw.pop("c",(0,0)); globals()[q](**kw); shoot(D+f,size,spp,sp,c=tuple(c))
