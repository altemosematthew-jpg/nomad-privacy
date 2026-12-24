import sys; sys.path.insert(0,"/home/claude/r3d")
from kit3d import *
PER={k:float(open(D+f"print_{k}.txt").read()) for k in ("money","arrows","name","plain")}
BOX=[(-.75,.85,.75,26,20,6,9,8.7,8.2),(.95,.25,.45,9,42,5,5.5,4.6,5.2),(-.2,-.9,.5,40,10,8,1.6,1.0,2.4),(0,.15,1,60,7,10,1.5,1.45,1.4)]
def lit(): light(BOX); lamp((-3.6,4.6,6),(0,0,0),1.6,520,(1,.97,.92)); lamp((4.5,1.5,2.5),(0,0,0),2.2,160,(1,.75,.9))
def world_ring():
    """The world with the tape wound round it."""
    start(); globe(1.,lon=25,lat=14,roll=-8); n=900; a=np.linspace(math.radians(196),math.radians(196+470),n); r=1.27+.16*np.linspace(0,1,n)**2; y=np.linspace(.17,-.12,n); C=np.stack([r*np.cos(a),y,r*np.sin(a)],-1); W=np.tile(np.array([0,1.,0]),(n,1)); w=.235
    v=np.linspace(-1,1,14); S=C[:,None]+W[:,None]*(v*w)[None,:,None]; ti,ro=math.radians(17),math.radians(-15)
    y_,z_=S[...,1]*math.cos(ti)-S[...,2]*math.sin(ti),S[...,1]*math.sin(ti)+S[...,2]*math.cos(ti); x_=S[...,0]; S=np.stack([x_*math.cos(ro)-y_*math.sin(ro),x_*math.sin(ro)+y_*math.cos(ro),z_],-1)
    s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))])/(2*w); U=np.repeat(-s[:,None],14,1); Vv=np.tile((v+1)/2,(n,1)); g=gold("tape","money",PER["money"],off=.9); tape("ring",S[::-1],-U[::-1]*-1,Vv[::-1],.035,(g,gold("back"),gold("edge",rough=.12))); lit()
def fold(P,c,d,rho,sel):
    """Fold every selected point that lies past the line through c with unit normal d, over towards the viewer."""
    q=(P[...,:2]-np.array(c))@np.array(d); L=math.pi*rho; th=np.clip(q/rho,0,math.pi); al=np.where(q<=0,q,np.where(q<L,np.sin(th)*rho,-(q-L))); up=np.where(q<=0,0,np.where(q<L,(1-np.cos(th))*rho,2*rho)); o=P.copy(); o[...,:2]=P[...,:2]+(al-q)[...,None]*np.array(d); o[...,2]=P[...,2]+up; return np.where(sel[...,None],o,P)
def letter(r=1.,w=.27,a0=47.,yb=-.02,bar=1.18,rho=.035,cone=24.,R=.66,pr="plain",sea="#FF3D8B",land="#FFE9F1",lon=15,lat=14):
    """A G folded from one strip of tape, round a small world."""
    start(); globe(R,(0,0,-.12),lon=lon,lat=lat,sea=sea,land=land,n=900); A=np.radians(np.linspace(a0,360,700)); st=np.linspace(0,yb+bar+.02,420)[1:]; m=16; v=np.linspace(1,-1,m)*w
    ph=np.radians(cone)*np.concatenate([1-sm(A,math.radians(300),math.radians(358)),np.zeros(len(st))]); s=np.concatenate([(A-A[0])*r,(A[-1]-A[0])*r+st])
    X=np.concatenate([r*np.cos(A),np.full(len(st),r)]); Y=np.concatenate([r*np.sin(A),st]); nx=np.concatenate([np.cos(A),np.ones(len(st))]); ny=np.concatenate([np.sin(A),np.zeros(len(st))])
    S=np.stack([X[:,None]+nx[:,None]*v*np.cos(ph)[:,None],Y[:,None]+ny[:,None]*v*np.cos(ph)[:,None],-np.sin(ph)[:,None]*v],-1); sel=np.repeat((np.arange(len(s))>len(A)-150)[:,None],m,1); S=fold(S,(r,yb),(math.sqrt(.5),math.sqrt(.5)),rho,sel)
    U=np.repeat(s[:,None]/(2*w),m,1); V=np.tile((v/w+1)/2,(len(s),1)); g=gold("tape",pr,PER[pr]); bk=gold("bar","arrows",PER["arrows"],flip=True,off=-.55); tape("G",S,U,1-V,.04,(g,bk,gold("edge",rough=.12))); lit()
def zig():
    """The tape folded into a price line across the world."""
    start(); globe(1.,lon=25,lat=14,roll=-8,n=900); w=.21; P=np.array([(-1.62,-.62),(-.62,.30),(.10,-.36),(1.50,.98)]); g=gold("tape","plain",PER["plain"]); e=gold("edge",rough=.12)
    for i in range(3):
        a,b=P[i],P[i+1]; d=nrm(b-a); q=np.array([-d[1],d[0]]); v=np.linspace(-1,1,12)*w; s=np.linspace(0,1,120)
        def cut(p,o):   # the crease between this piece and its neighbour
            if o is None: return np.zeros(12)
            c=nrm(d+o); return v*(q@c)/(d@c) if abs(d@c)>1e-3 else np.zeros(12)
        o0=nrm(P[i]-P[i-1]) if i else None; o1=nrm(P[i+2]-P[i+1]) if i<2 else None
        k0=np.zeros(12) if o0 is None else v*((d+o0)@d)/((d+o0)@q+1e-9); k1=np.zeros(12) if o1 is None else v*((d+o1)@d)/((d+o1)@q+1e-9); k0=np.clip(k0,-1,1); k1=np.clip(k1,-1,1); L=np.linalg.norm(b-a)
        z=1.10+.05*(i%2); S=np.stack([np.stack([a[0]+d[0]*(k0+(L+k1-k0)*t)+q[0]*v,a[1]+d[1]*(k0+(L+k1-k0)*t)+q[1]*v,np.full(12,z)+(.10*(t-.5)*(1 if i%2 else -1))],-1) for t in s]); U=np.stack([(k0+(L+k1-k0)*t)/(2*w) for t in s]); tape(f"z{i}",S,U,np.tile((v/w+1)/2,(120,1)),.035,(g,g,e))
    lit()
if __name__=="__main__":
    q=sys.argv[1]; size=int(sys.argv[2]); spp=int(sys.argv[3]); sp={"world_ring":3.5,"letter":2.95,"zig":3.7}[q]; globals()[q](); shoot(D+f"o_{q}.png",size,spp,sp)
