import sys; sys.path.insert(0,"/home/claude/r3d")
from ideas import *
import json
def tone(name,pr,per,base="#FFCB52",ink="#C98A12",rough=.19,inkrough=.36,off=0.,emboss=-.6,flip=False,metalink=True):
    """Gold with the ticker's signs pressed into it, gold on gold, so it stays calm when small."""
    m=gold(name,pr,per,base=base,rough=rough,ink=ink,off=off,flip=flip,inkrough=inkrough,emboss=emboss); nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    if metalink: [nt.links.remove(l) for l in list(b.inputs["Metallic"].links)]; b.inputs["Metallic"].default_value=1
    return m
def studio(top=(7.5,7.2,6.8),side=(5.0,4.4,5.2),low=(1.5,1.15,1.7),sky=((-1,.20,.15,.22),(-.25,.30,.24,.30),(.2,.80,.74,.68),(1,1.7,1.62,1.5)),key=560,fill=170,front=(1.35,1.28,1.2)):
    light([(-.75,.85,.75,28,20,9,*top),(.95,.25,.45,10,44,6,*side),(-.2,-.9,.5,44,10,10,*low),(.1,.12,1,64,8,14,*front)],sky=sky); lamp((-3.4,4.8,6.2),(0,0,-.2),1.3,key,(1,.97,.92)); lamp((4.5,1.8,3),(0,0,0),2.2,fill,(1,.80,.92))
def gee(r=1.,w=.275,a0=46.,yb=-.03,left=.02,rho=.04,cone=24.,R=.82,z=-.86,lon=-55.,lat=12.,sea="#FF2F83",land="#FFE3EE",ring="money",ringtone=True,barprint="arrows",base="#FFCB52",thick=.05,barlift=0.,baroff=.0,termslant=0.,**lt):
    start(); globe(R,(0,0,z),lon=lon,lat=lat,sea=sea,land=land,n=1200,lift=.03,relief=.045); A=np.radians(np.linspace(a0,360,900)); bar=(r-left); st=np.linspace(0,yb+bar+math.pi*rho*0+.0,520)[1:]; m=20; v=np.linspace(1,-1,m)*w
    ph=np.radians(cone)*np.concatenate([1-sm(A,math.radians(292),math.radians(356)),np.zeros(len(st))]); s=np.concatenate([(A-A[0])*r,(A[-1]-A[0])*r+st]); A2=A[:,None]+np.radians(termslant)*(v/w)*(1-sm(A,A[0],A[0]+.5))[:,None]
    X=np.concatenate([r*np.cos(A),np.full(len(st),r)]); Y=np.concatenate([r*np.sin(A),st]); nx=np.concatenate([np.cos(A),np.ones(len(st))]); ny=np.concatenate([np.sin(A),np.zeros(len(st))]); k=np.cos(ph)[:,None]
    S=np.stack([X[:,None]+nx[:,None]*v*k,Y[:,None]+ny[:,None]*v*k,-np.sin(ph)[:,None]*v],-1); sel=np.repeat((np.arange(len(s))>len(A)-190)[:,None],m,1); S=fold(S,(r,yb),(math.sqrt(.5),math.sqrt(.5)),rho,sel)
    if barlift: q=np.clip((r-w-S[...,0])/(r-w-left),0,1)*sel*(S[...,2]>rho); S[...,2]+=barlift*q*q
    U=np.repeat(s[:,None]/(2*w),m,1); V=np.tile((v/w+1)/2,(len(s),1)); end=s[-1]/(2*w)
    g=tone("tape",ring,PER[ring],base=base) if ringtone else gold("tape",ring,PER[ring],base=base); bk=gold("bar",barprint,PER[barprint],flip=True,off=end+baroff,base=base,rough=.20,emboss=-.4); tape("G",S,U,1-V,thick,(g,bk,gold("edge",base=base,rough=.10))); studio(**lt)
if __name__=="__main__":
    f,size,spp,kw=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),json.loads(sys.argv[4]) if len(sys.argv)>4 else {}; sp=kw.pop("span",2.95); ex=kw.pop("expo",0.); vw=kw.pop("view","Khronos PBR Neutral"); gee(**kw); shoot(D+f,size,spp,sp,expo=ex,view=vw)
