import sys; sys.path.insert(0,"/home/claude/r3d")
from gee2 import *
AU=(1.,.61,.09)
def rot(S,ti,ro): ti,ro=math.radians(ti),math.radians(ro); y=S[...,1]*math.cos(ti)-S[...,2]*math.sin(ti); z=S[...,1]*math.sin(ti)+S[...,2]*math.cos(ti); x=S[...,0]; return np.stack([x*math.cos(ro)-y*math.sin(ro),x*math.sin(ro)+y*math.cos(ro),z],-1)
def ring(sea="#1E46FF",land="#FFFAEC",w=.29,R=1.1,rr=1.36,tilt=20,roll=-14,lon=-55,lat=10,off=.35):
    start(); globe(R,(0,0,0),lon=lon,lat=lat,roll=-8,sea=sea,land=land,n=1400,lift=.026,relief=.05,searough=.14); n=1000; a=np.linspace(math.radians(150),math.radians(150+400),n); t=np.linspace(0,1,n); r=rr+.10*sm(t,.8,1)+.05*(1-sm(t,0,.2)); y=.16*(1-2*t)*np.where(True,1,1); C=np.stack([r*np.cos(a),y,r*np.sin(a)],-1); m=20; v=np.linspace(-1,1,m); fl=.10   # leans out at the top like a cuff
    S=C[:,None]+np.stack([np.cos(a)[:,None]*v*fl*w,np.tile(v*w,(n,1)),np.sin(a)[:,None]*v*fl*w],-1); S=rot(S,tilt,roll); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))])/(2*w)
    g=gold("tape","money",PER["money"],flip=True,off=off,rough=.17,emboss=-.4); goldlin(g,AU); b=gold("back",rough=.17); goldlin(b,AU); e=gold("edge",rough=.09); goldlin(e,AU); U=np.repeat(s[:,None],m,1); V=np.tile((v+1)/2,(n,1)); tape("ring",S[::-1],U[::-1],V[::-1],.05,(g,b,e))
    light([(-.95,.35,.75,17,46,12,3.6,3.45,3.2),(.55,.30,1,8,44,8,2.3,2.2,2.05),(1,.2,.05,12,50,8,2.4,2.1,2.3),(-.05,.4,1,16,50,12,1.5,1.42,1.32),(0,1,.2,60,24,12,2.6,2.5,2.4)],sky=((-1,.50,.40,.36),(-.2,.62,.52,.46),(.3,.82,.74,.66),(1,1.2,1.15,1.1))); lamp((-2.6,3.8,7.4),(0,0,0),2.0,430,(1,.97,.92)); lamp((4.5,1.8,3),(0,0,0),2.2,120,(1,.86,.95))
def line(sea="#1E46FF",land="#FFFAEC",w=.235,R=1.18,lon=-55,lat=10):
    start(); globe(R,(0,0,-.35),lon=lon,lat=lat,sea=sea,land=land,n=1400,lift=.026,relief=.05,searough=.14); P=np.array([(-1.42,-.78),(-.62,.20),(.02,-.42),(1.16,1.02)]); e=gold("edge",rough=.09); goldlin(e,AU); lean=(.16,-.20,.13)
    for i in range(3):
        a,b=P[i],P[i+1]; d=nrm(b-a); q=np.array([-d[1],d[0]]); m=14; v=np.linspace(-1,1,m)*w; L=np.linalg.norm(b-a); k0=np.zeros(m); k1=np.zeros(m)
        for j,k in ((i-1,0),(i+1,1)):
            if 0<=j<3: o=nrm(P[j+1]-P[j]); c=nrm(d+o); z=v*(c@d)/(c@q); (k0 if k==0 else k1).__setitem__(slice(None),z)
        T=np.linspace(0,1,160); S=np.stack([np.stack([a[0]+d[0]*(k0+(L+k1-k0)*t)+q[0]*v,a[1]+d[1]*(k0+(L+k1-k0)*t)+q[1]*v,np.full(m,1.02+.06*i)+lean[i]*v+.05*math.sin(math.pi*t)],-1) for t in T]); U=np.stack([(k0+(L+k1-k0)*t)/(2*w) for t in T]); g=gold(f"t{i}","plain",PER["plain"],rough=.17,emboss=-.4); goldlin(g,AU)
        if i==2: wd=barprint("▲",size=.62,gap=.1,lead=.42); g=gold("tip","bar",wd,flip=True,off=(L)/(2*w),rough=.17,emboss=-.4); goldlin(g,AU)
        tape(f"z{i}",S,U,np.tile((v/w+1)/2,(160,1)),.05,(g,g,e))
    ringlight([[118,30,3.0],[-58,24,2.4],[10,14,1.4],[232,20,.6,1,.8,.6]],front=(1.0,.95,.88),base=(.46,.38,.34),frontw=16.); lamp((-2.4,3.6,7.6),(0,0,0),2.2,430,(1,.97,.92)); lamp((4.5,1.8,3),(0,0,0),2.2,120,(1,.86,.95))
if __name__=="__main__": q,f,size,spp,sp=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]); kw=json.loads(sys.argv[6]) if len(sys.argv)>6 else {}; globals()[q](**kw); shoot(D+f,size,spp,sp)
