"""Picture posts: a cover, up to eight slides with one fact each, and a last slide worth saving. 1080 x 1440.
usage: python3 -I cards.py post.json   (writes <id>-1.jpg ... and one sheet)"""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import sys
from story import *
PH=1440; OUT=ROOT+"work/out/"; TY=1010   # the tape leaves one slide and enters the next at this height
def shot(f):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,1080,1920); c=cairo.Context(s); f(c); finish(c); s.flush(); return np.frombuffer(s.get_data(),np.uint8).reshape(1920,s.get_stride()//4,4)[:PH,:1080,:3].copy()
def badge(c,n):
    c.new_path(); c.arc(117,148,60,0,7); c.set_source_rgba(.05,.02,.05,.28); c.fill(); c.arc(112,140,60,0,7); c.set_source_rgb(*CREAM); c.fill(); text(c,str(n),112,171,88 if len(str(n))<2 else 66,"big",DEEP,1,align=.5)
def rows(R,ink,hot,top,limit,w=950,mx=250):
    L=[[(tk.rstrip("*").replace("_"," ").replace("'","’"),0)+((hot,) if tk.endswith("*") else ()) for tk in r.split()] for r in R]; f=1.
    while 1:
        P=block([{"w":o,"width":w*f,"gap":30*f,"mx":mx*f} for o in L],w*f,top=top); b_=max(q[2] for q in P)
        if b_<=limit or f<.4: return P,b_
        f*=.95
def pose(c,name,w,cx,cy,bg,txt,sun_=True,rot=0,i=0,flat=False):
    """An object on its sun, with the tape running behind it and across it."""
    q=Cut(name,w,edge=0 if flat else 11,con=1. if flat else 1.1); hh=q.h-2*q.p; a=(q.w-2*q.p)/2; sun_ and sun(c,cx,cy-10,min(430,max(2*a,hh)*.5+50),*SUNC[bg],1.); y0=cy+.12*hh; lo=name in LOWS or flat
    if lo: tape(c,curve([(-120,TY),(120,TY+20),(420,cy+hh*.42+60),(760,cy+hh*.42+40),(1000,TY+30),(1200,TY)]),58,txt=txt,off=-60*i,t=.5)
    else: tape(c,curve([(-120,TY),(40,TY+10),(max(cx-a*1.06,90),y0+60),(max(cx-a*.96,130),y0-20),(max(cx-a*.66,210),y0-62)]),58,txt=txt,off=-60*i,t=.5)
    put(c,q,cx,cy,rot,1,sh=(24,30,.40))
    if not lo: tape(c,curve([(max(cx-a*.98,130),y0-30),(max(cx-a*.80,210),y0+50),(cx-a*.38,y0+112),(cx+a*.05,y0+126),(cx+a*.48,y0+104),(min(cx+a*.88,1000),y0+40),(1100,TY+6),(1210,TY)]),58,txt=txt,off=-60*i-420,t=.5)
def cover_(c,J):
    z=J["cover"]; bg=z.get("bg","red"); b_,d,ink,hot=PAL[bg]; lay(c,field(b_,d,26,40,lambda x,y: np.clip((y-420)/1300,0,1)**1.1*.62)); P,bt=rows(z["head"],ink,hot,86,560); z.get("cut") and pose(c,z["cut"],z.get("w",SIZE.get(z["cut"],700)*.86),540,z.get("y",(bt+1330)/2+20),bg,J["tape"]+"   THE GILDED TICKER   "); slam(c,9,P,ink); z.get("foot") and label(c,z["foot"],540,1378,36,DEEP,CREAM,pad=(24,18))
def end_(c,J):
    z=J["end"]; bg=z.get("bg","night"); b_,d,ink,hot=PAL[bg]; lay(c,field(b_,d,26,40,lambda x,y: np.clip((y-300)/1300,0,1)*.7)); P,bt=rows(z["head"],ink,hot,86,560); n=z.get("cut","emblem"); pose(c,n,z.get("w",SIZE.get(n,700)*(.80 if n!="emblem" else .86)),540,z.get("y",(bt+1270)/2+20),bg,J["tape"]+"   THE GILDED TICKER   ",i=8,sun_=n!="emblem",flat=n=="emblem"); slam(c,9,P,ink); label(c,z.get("foot","Save this for the next time it is in the news."),540,1330,36,DEEP,CREAM,pad=(24,18)); text(c,z["source"],540,1404,min(24,960/max(1e-6,width(z["source"],1000,"semi",0))*1000),"semi",ink,.85,align=.5)
def slide(c,J,z,i):
    bg=z.get("bg",("violet","blue","green","red","sea","turq","lilac","blush")[i%8]); b_,d,ink,hot=PAL[bg]; txt=J["tape"]+"   THE GILDED TICKER   "
    if "map" in z:
        m=z["map"]; sty=m.get("style",bg if bg in STY else "violet"); k=list(map(float,m["view"])); cy=m.get("cy",905); L=Land(boxof([k],cy),k[2],sty,m.get("fill",[])); cam=Cam(*k); cam.cy=cy; flat(c,L,cam); g=cairo.LinearGradient(0,0,0,640); [g.add_color_stop_rgba(o,*b_,a) for o,a in ((0,1),(.66,1),(1,0))]; c.set_source(g); c.rectangle(0,0,W,640); c.fill(); g=cairo.LinearGradient(0,1090,0,PH); [g.add_color_stop_rgba(o,*b_,a) for o,a in ((0,0),(.55,.92),(1,1))]; c.set_source(g); c.rectangle(0,1090,W,400); c.fill()
        if m.get("route"): tape(c,curve([cam.pt(*q) for q in m["route"]]),m.get("w",50),txt=txt,off=-50*i,t=.5)
        for q in m.get("marks",[]): X,Y=cam.pt(*q["at"]); q.get("look")=="burst" and burst(c,X,Y,.6,38); q.get("dot",True) and q.get("look")!="burst" and (c.new_path(),c.arc(X,Y,12,0,7),c.set_source_rgb(*CREAM),c.fill(),c.arc(X,Y,6.5,0,7),c.set_source_rgb(*VERM),c.fill()); q.get("name") and label(c,q["name"],X+q.get("dx",0),Y+q.get("dy",56),30,DEEP,CREAM)
    else:
        lay(c,field(b_,d,24,40,lambda x,y: np.clip((y-300)/1400,0,1)**1.1*.62))
        if z.get("cut"): pose(c,z["cut"],z.get("w",SIZE.get(z["cut"],700)*.70),z.get("x",540),z.get("y",850),bg,txt,i=i)
        elif z.get("photo"): q=card(z["photo"] if z["photo"].startswith("/") else A+"photos/"+z["photo"],z.get("w",860),crop=z.get("crop")); tape(c,curve([(-120,TY),(200,TY-30),(560,TY+20),(900,TY-20),(1200,TY)]),56,txt=txt,off=-60*i,t=.5); put(c,q,540,850,-.025,1,sh=(22,30,.42)); z.get("note") and label(c,z["note"],540,850+q.h/2-q.p+44,26)
    text(c,z["name"].upper(),196 if z.get("n") else 60,164,fit(z["name"].upper(),790 if z.get("n") else 960,"big",-.015,70),"big",ink,1,track=-.015); z.get("n") and badge(c,z["n"])
    if z.get("big"):
        u=z.get("unit",[]); uw=max([width(q,50,"big",-.01) for q in u]+[0]); s=min(250.,(960-26-uw)/max(1e-6,width(z["big"],1000,"big",-.03))*1000); text(c,z["big"],60,404,s,"big",hot,1,track=-.03); X=60+width(z["big"],s,"big",-.03)+26; [text(c,q,X,404-.70*s+40+58*k,50,"big",ink,1,track=-.01) for k,q in enumerate(u)]; z.get("when") and text(c,z["when"],X,404-.70*s+40+58*len(u)-4,34,"semi",ink,.92)
    F_=z.get("facts",[]); y=1356-76*(len(F_)-1)+(38 if len(F_)>1 else 0)
    for k,l in enumerate(F_): strip(c,9,l,58,y+k*76,min(44,900/max(1e-6,width(l,1000,"semi",0))*1000),DEEP,CREAM if k==0 else GOLDT,0,-.012,face="semi",pad=(20,15))
if __name__=="__main__":
    J=json.load(open(sys.argv[1])); J.setdefault("tape","THE GILDED TICKER"); ims=[shot(lambda c: cover_(c,J))]+[shot(lambda c,z=z,i=i: slide(c,J,z,i)) for i,z in enumerate(J["slides"])]+([shot(lambda c: end_(c,J))] if J.get("end") else [])
    assert len(ims)<=10,"Instagram takes ten pictures at most"
    [cv2.imwrite(f"{OUT}{J['id']}-{i+1}.jpg",m,[1,93]) for i,m in enumerate(ims)]; t=[cv2.resize(m,None,fx=.32,fy=.32,interpolation=cv2.INTER_AREA) for m in ims]; n=min(5,len(t)); t+=[np.zeros_like(t[0])]*(-len(t)%n); cv2.imwrite(f"{OUT}{J['id']} - sheet.jpg",np.vstack([np.hstack(t[k:k+n]) for k in range(0,len(t),n)]),[1,88]); print(len(ims),"pictures:",OUT+J["id"]+"-1.jpg ...")
