"""Gilded tape: real photos cut out like a collage, satellite pictures, loud colour, and one strip of gold ticker tape through every scene."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import sys
from kit import *
import relief
A=ROOT+"assets/"
for _k,_v in dict(big="Bricolage-ExtraBold",semi="Bricolage-SemiBold",arch="Archivo-Black",frau="Fraunces-Black").items(): F[_k]=Face(_v)
def hx(s): return tuple(int(s[i:i+2],16)/255 for i in (1,3,5))
VERM,SEA,AQUA,BLUSH,CREAM,NIGHT,COBALT,ROSE,GOLDT=[hx(x) for x in ("#FF4B1F","#06343F","#8DE4DC","#FFB9D2","#FFF5E1","#140E10","#2346F0","#FF7FB0","#F6B42C")]
def mixc(a,b_,k): return tuple(x+(y-x)*k for x,y in zip(a,b_))
# ---------- printed dots ----------
def dots(w,h,cell,ang,cover):
    """A printer's screen: dot size follows cover(x,y) from 0 to 1. Returns an alpha surface."""
    y,x=np.mgrid[0:h,0:w].astype(np.float32); g=np.clip(cover(x,y),0,1).astype(np.float32); a=math.radians(ang); u=(x*math.cos(a)+y*math.sin(a))/cell; v=(-x*math.sin(a)+y*math.cos(a))/cell; d=np.hypot(u-np.floor(u)-.5,v-np.floor(v)-.5)*cell; r=cell*.75*np.sqrt(g); m=np.clip(r-d+.5,0,1)*(g>.004)
    return alpha_surface(m)
def alpha_surface(m):
    h,w=m.shape; s=cairo.ImageSurface(cairo.FORMAT_A8,w,h); st=s.get_stride(); b_=np.frombuffer(s.get_data(),np.uint8).reshape(h,st); b_[:,:w]=(np.clip(m,0,1)*255).astype(np.uint8); s.mark_dirty(); return s
def argb(im,al):
    """BGR picture and 0..1 alpha -> premultiplied cairo surface"""
    h,w=al.shape; s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h); b_=np.frombuffer(s.get_data(),np.uint8).reshape(h,s.get_stride()//4,4); b_[:,:w,:3]=(im.astype(np.float32)*al[...,None]+.5).astype(np.uint8); b_[:,:w,3]=(al*255+.5).astype(np.uint8); s.mark_dirty(); return s
def field(base,dot,cell=22,ang=38,cover=None,a=1.):
    """A flat colour with a screen of dots over it, a little larger than the frame so it can drift."""
    w,h=W+80,H+80; cover=cover or (lambda x,y: np.clip((y-500)/1700,0,1)**1.4*.62); s=cairo.ImageSurface(cairo.FORMAT_RGB24,w,h); c=cairo.Context(s); c.set_source_rgb(*base); c.paint(); c.set_source_rgba(*dot,a); c.mask_surface(dots(w,h,cell,ang,cover),0,0); s.flush(); return s
def lay(c,s,dx=0,dy=0): c.set_source_surface(s,-40+dx,-40+dy); c.paint()
_grain=None
def finish(c):
    """Paper grain over everything."""
    global _grain
    if _grain is None:
        r=np.random.default_rng(4); n=cv2.GaussianBlur(r.standard_normal((H,W)).astype(np.float32),(0,0),.8); n/=n.std(); a=np.clip(np.abs(n)*.016,0,.07); im=np.where(n[...,None]>0,255,0).astype(np.uint8).repeat(3,2); _grain=argb(im,a)
    c.set_source_surface(_grain); c.paint()
# ---------- cut-outs ----------
def tone(im,stops,k=1.):
    """Recolour a photo by brightness."""
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); lut=ramp_lut([(p,tuple(int(v*255) for v in c)) for p,c in stops]); o=cv2.LUT(cv2.merge([g]*3),lut[None]); return cv2.addWeighted(o,k,im,1-k,0)
class Cut:
    """A photo cut out with scissors: cream paper edge and a soft shadow."""
    def __init__(s,name,w,edge=9,col=CREAM,fx=None,flip=False,eps=2.6,con=1.12):
        a=cv2.imread(f"{A}cut/{name}.png",-1) if isinstance(name,str) else name; k=w/a.shape[1]; a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
        if flip: a=a[:,::-1].copy()
        p=edge+46; a=cv2.copyMakeBorder(a,p,p,p,p,cv2.BORDER_CONSTANT); im,al=a[...,:3],a[...,3].astype(np.float32)/255; im=cv2.convertScaleAbs(im,alpha=con,beta=-8 if con>1 else 0); im=fx(im) if fx else im; s.w,s.h=al.shape[1],al.shape[0]; s.p=p
        if edge:
            d=cv2.dilate((al>.4).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*edge+1,)*2)); cs,_=cv2.findContours(d,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); m=np.zeros_like(d); [cv2.fillPoly(m,[cv2.approxPolyDP(q,eps,True)],255,cv2.LINE_AA) for q in cs if cv2.contourArea(q)>120]; m=np.maximum(m.astype(np.float32)/255,al)
            base=np.full_like(im,tuple(int(v*255) for v in col[::-1])); im=(im*al[...,None]+base*(1-al[...,None])).astype(np.uint8)
        else: m=al
        s.im=argb(im,m); s.sh=alpha_surface(cv2.GaussianBlur(m,(0,0),13)); s.m=m
def put(c,q,x,y,rot=0.,k=1.,a=1.,ax=.5,ay=.5,sh=(14,24,.34),sy=1.):
    if a<=0 or k<=0: return
    if sh and sh[2]>0: c.save(); c.translate(x+sh[0],y+sh[1]); c.rotate(rot); c.scale(k,k*sy); c.set_source_rgba(.06,.02,.03,sh[2]*a); c.mask_surface(q.sh,-q.w*ax,-q.h*ay); c.restore()
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(k,k*sy); c.set_source_surface(q.im,-q.w*ax,-q.h*ay); c.paint_with_alpha(a); c.restore()
# ---------- type ----------
CAP={"big":.70,"arch":.70,"frau":.70,"semi":.70,"bold":.70}
def fit(tx,w,face="big",track=-.02,mx=400): return min(mx,w/max(1e-6,width(tx,1000,face,track))*1000)
def block(lines,w=930,x=W/2,top=286,gap=26,face="big",track=-.022,mx=330,align=.5):
    """Lines set to one width, like a poster. Each line is a list of (word, time) or a plain string; returns placed words."""
    o=[]; y=top
    for ln in lines:
        opt={}
        if isinstance(ln,dict): opt=ln; ln=ln["w"]
        ws=[(ln,0)] if isinstance(ln,str) else ln; tx=" ".join(q[0] for q in ws); f=opt.get("face",face); sz=opt.get("size") or fit(tx,opt.get("width",w),f,track,opt.get("mx",mx)); y+=CAP.get(f,.7)*sz; tot=width(tx,sz,f,track); X=x-tot*align
        for i,q in enumerate(ws): o.append((q[0],X,y,sz,f,q[2] if len(q)>2 else opt.get("col"),q[1])); X+=width(q[0]+" ",sz,f,track)+(width("n"+" "+"n",sz,f,track)-width("n",sz,f,track)*2-width(" ",sz,f,track) if False else 0)
        y+=opt.get("gap",gap)
    return o
def slam(c,t,placed,col=CREAM,track=-.022,until=None,sh=None,d=.15,first=0,drop=0):
    """Words land as they are spoken: a touch too big, then exact."""
    for i,(tx,x,y,sz,f,co,t0) in enumerate(placed):
        q=1. if i<first else ramp(t,t0,t0+d)
        if q<=0 or (until is not None and t>=until): continue
        k=1+.42*(1-q)**2 if q<1 else 1.; a=min(1,q*2.2); wd=width(tx,sz,f,track); c.save(); c.translate(x+wd/2,y-.35*sz+drop*(1-out(q))); c.scale(k,k)
        if sh: text(c,tx,sh[0],.35*sz+sh[1],sz,f,sh[2],a,track=track,align=.5)
        text(c,tx,0,.35*sz,sz,f,co or col,a,track=track,align=.5); c.restore()
def label(c,tx,x,y,size=30,col=NIGHT,bg=CREAM,a=1.,rot=0.,align=.5,face="semi",pad=(18,12)):
    """A small paper label."""
    if a<=0: return
    w_=width(tx,size,face,.005); c.save(); c.translate(x,y); c.rotate(rot); x0=-w_*align-pad[0]; c.rectangle(x0+4,-size*.74-pad[1]+7,w_+2*pad[0],size*.98+2*pad[1]); c.set_source_rgba(.05,.02,.03,.28*a); c.fill(); c.rectangle(x0,-size*.74-pad[1],w_+2*pad[0],size*.98+2*pad[1]); c.set_source_rgba(*bg,a); c.fill(); text(c,tx,0,0,size,face,col,a,track=.005,align=align); c.restore()
# ---------- the tape ----------
def curve(P,step=7.):
    """Smooth curve through points, evenly sampled."""
    P=np.asarray(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2):
        p0,p1,p2,p3=Q[i-1:i+3]; n=max(4,int(np.hypot(*(p2-p1))/6)); u=np.linspace(0,1,n,endpoint=False)[:,None]; o.append(.5*(2*p1+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u**2+(3*p1-p0-3*p2+p3)*u**3))
    return even(np.vstack(o+[P[-1:]]),step)
def even(P,step=7.):
    P=np.asarray(P,float); d=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(P,axis=0).T))]); s=np.arange(0,d[-1],step); return np.stack([np.interp(s,d,P[:,0]),np.interp(s,d,P[:,1])],1)
def bend(P,r=70,step=7.):
    """Straight runs with rounded corners, for price lines."""
    P=[np.asarray(p,float) for p in P]; o=[P[0]]
    for a_,b_,d_ in zip(P,P[1:],P[2:]):
        u=a_-b_; v=d_-b_; ru=min(r,np.hypot(*u)*.45); rv=min(r,np.hypot(*v)*.45); p=b_+u/np.hypot(*u)*ru; q=b_+v/np.hypot(*v)*rv; o+=[(1-k)**2*p+2*k*(1-k)*b_+k*k*q for k in np.linspace(0,1,12)]
    return even(np.vstack(o+[P[-1]]),step)
TAPE_TXT="BRENT 83.17   93.90 ▲ 10.73   90.65 ▼ 3.25   DEC 23   "
def tape(c,P,w=46,txt=TAPE_TXT,off=0.,t=0.,a=1.,twist=None,shadow=(9,17,.26),taper=None,step=7.):
    """A strip of gold paper that follows a path, with prices printed on it. twist(s) turns it over like a ribbon."""
    P=np.asarray(P,float); n=len(P)
    if n<3 or a<=0: return
    d=np.gradient(P,axis=0); L=np.hypot(d[:,0],d[:,1])+1e-6; T_=d/L[:,None]; N_=np.stack([-T_[:,1],T_[:,0]],1); s=np.arange(n)*step; ph=np.array([twist(x) for x in s]) if twist else np.zeros(n); cs=np.cos(ph); hw=np.maximum(.10,np.abs(cs))*w/2*(np.asarray([taper(x) for x in s]) if taper else 1.); ang=np.arctan2(T_[:,1],T_[:,0]); up=P+N_*hw[:,None]; lo=P-N_*hw[:,None]
    def outline(dx=0,dy=0,g=0): 
        U=P+N_*(hw+g)[:,None]; V=P-N_*(hw+g)[:,None]; c.new_path(); c.move_to(U[0,0]+dx,U[0,1]+dy); [c.line_to(x+dx,y+dy) for x,y in U[1:].tolist()]; [c.line_to(x+dx,y+dy) for x,y in V[::-1].tolist()]; c.close_path()
    if shadow: 
        for g,k in ((6,.35),(0,.65)): outline(shadow[0],shadow[1],g); c.set_source_rgba(.07,.03,.02,shadow[2]*k*a); c.fill()
    outline(); c.set_source_rgba(.70,.43,.06,a); c.fill(); sheen=.5+.5*np.cos(2*(ang-.35)+s*.0065-t*1.3+ph); back_=cs<0; X=T_*.9
    for i in range(n-1):
        k=float(sheen[i]); col=(.74-.10*(1-k),.44+.06*k,.07) if back_[i] else (.90+.10*k,.60+.28*k,.12+.36*k*k); p,q=up[i]-X[i],up[i+1]+X[i]; u,v=lo[i+1]+X[i],lo[i]-X[i]; c.new_path(); c.move_to(*p); c.line_to(*q); c.line_to(*u); c.line_to(*v); c.close_path(); c.set_source_rgba(*col,a); c.fill()
    for g in (.76,-.76):
        c.new_path(); E=P+N_*(hw*g)[:,None]; c.move_to(*E[0]); [c.line_to(x,y) for x,y in E[1:].tolist()]; c.set_line_width(1.3); c.set_source_rgba(1,.96,.74,.62*a); c.stroke()
    if txt:
        sz=w*.60; tot=[]; x=0.
        for ch in txt: adv=sz*.72 if ch in "▲▼" else width(ch,sz,"semi",0)+sz*.05; tot.append((ch,x,adv)); x+=adv
        end=s[-1]; k0=int(math.floor((-off)/x)) if x>0 else 0; base=off+k0*x
        while base>0: base-=x
        while base<end:
            for ch,xx,adv in tot:
                p=base+xx+adv/2
                if ch==" " or p<adv*.6 or p>end-adv*.6: continue
                i=int(p/step)
                if i>=n-1 or cs[i]<.62: continue
                f=p/step-i; q=P[i]+(P[i+1]-P[i])*f; c.save(); c.translate(*q); c.rotate(float(ang[i])); c.scale(1,float(cs[i])*(hw[i]/(max(.1,abs(cs[i]))*w/2)))
                if ch in "▲▼": u=sz*.27; g=-1 if ch=="▲" else 1; c.new_path(); c.move_to(-u,-g*u*.85); c.line_to(u,-g*u*.85); c.line_to(0,g*u*.95); c.close_path(); c.set_source_rgba(.20,.11,.02,.92*a); c.fill()
                else: text(c,ch,0,sz*.34,sz,"semi",(.20,.11,.02),.92*a,align=.5)
                c.restore()
            base+=x
def note(c,x,y,w,rot,flap=0.,a=1.,tag="$1"):
    """A made-up paper dollar, bent by the wind."""
    h=w*.44; n=16; c.save(); c.translate(x,y); c.rotate(rot); f=lambda u: math.sin(u*math.pi*1.6+flap)*h*.16
    def edge(g0): return [(-w/2+w*i/n,g0*h/2+f(i/n)) for i in range(n+1)]
    for dx,dy,col,al in ((9,16,(.06,.02,.03),.28),(0,0,hx("#1E9E6A"),1.)):
        U,V=edge(-1),edge(1)[::-1]; c.new_path(); c.move_to(U[0][0]+dx,U[0][1]+dy); [c.line_to(p+dx,q+dy) for p,q in U[1:]+V]; c.close_path(); c.set_source_rgba(*col,al*a); c.fill()
    for i in range(n):
        s_=math.cos((i+.5)/n*math.pi*1.6+flap); c.new_path(); x0,x1=-w/2+w*i/n,-w/2+w*(i+1)/n+.6; c.move_to(x0,-h/2+f(i/n)); c.line_to(x1,-h/2+f((i+1)/n)); c.line_to(x1,h/2+f((i+1)/n)); c.line_to(x0,h/2+f(i/n)); c.close_path(); c.set_source_rgba(*((1,1,.9) if s_>0 else (0,.12,.08)),abs(s_)*.20*a); c.fill()
    for g in (.86,.76): U,V=edge(-g),edge(g)[::-1]; c.new_path(); [(c.move_to if i==0 else c.line_to)(p*.955,q) for i,(p,q) in enumerate(U+V)]; c.close_path(); c.set_line_width(2.2); c.set_source_rgba(*CREAM,.9*a); c.stroke()
    c.save(); c.translate(0,f(.5)); c.new_path(); c.arc(0,0,h*.31,0,7); c.set_source_rgba(*CREAM,a); c.fill(); text(c,tag,0,h*.145,h*.40,"big",hx("#0C6B45"),a,align=.5); c.restore()
    for u in (.13,.87): text(c,"1",-w/2+w*u,f(u)+h*.12,h*.30,"big",CREAM,a,align=.5)
    c.restore()
def burst(c,x,y,q,r=70,col=VERM,ring=CREAM):
    """An impact mark: a jagged star that snaps open, with a ring going out."""
    if q<0: return
    k=back(min(1,q/.2),2.6); 
    if q<1.1: z=out(min(1,q/1.1)); c.new_path(); c.arc(x,y,r*(.6+2.0*z),0,7); c.set_line_width(7*(1-z)+1); c.set_source_rgba(*ring,.9*(1-z)); c.stroke()
    n=11; c.save(); c.translate(x,y); c.rotate(.2+.15*math.sin(q*3)); c.scale(max(k,1e-3),max(k,1e-3)); 
    for g,cc in ((1.22,ring),(1.,col)):
        c.new_path()
        for i in range(2*n): rr=r*g*((1. if i%4==0 else .84) if i%2==0 else .54); an=math.pi*i/n; (c.move_to if i==0 else c.line_to)(rr*math.cos(an),rr*math.sin(an))
        c.close_path(); c.set_source_rgba(*cc,1); c.fill()
    c.restore()
def dotwipe(c,q,col,ang=0.):
    """Scene change: printer's dots swell until they fill the frame."""
    if q<=0: return
    if q>=1: c.set_source_rgb(*col); c.paint(); return
    g=78.; ca,sa=math.cos(ang),math.sin(ang); c.set_source_rgb(*col); c.new_path()
    for j in range(-1,int(H/g*1.16)+2):
        for i in range(-1,int(W/g)+2):
            x=(i+.5*(j%2))*g; y=j*g*.866; p=((x-W/2)*ca+(y-H/2)*sa)/(abs(ca)*W+abs(sa)*H)+.5; r=(q*1.7-p*.7)*g*.62
            if r>.5: c.new_sub_path(); c.arc(x,y,r,0,7)
    c.fill()
# ---------- the opening: everything a stranger needs, from the first frame ----------
def told(c,t,placed,says,col=CREAM,hot=GOLDT,track=-.022,until=None):
    """The opening headline. All of it is there from the first frame, and each word lights up as he says it."""
    if until is not None and t>=until: return
    g=1+.09*(1-out(min(1,max(0.,t)/.18)))
    for (tx,x,y,sz,f,co,_),ts in zip(placed,says):
        q=t-ts-.03; b=math.exp(-(q/.05)**2) if q<0 else math.exp(-(q/.20)**2); wd=width(tx,sz,f,track); base=co or col; mates=sum(q_[2]==y for q_ in placed)>1; k=1+(min(.075,.62*width(" ",sz,f,track)/max(1.,wd)) if mates else .075)*b; X=W/2+(x+wd/2-W/2)*g; Y=340+(y-.35*sz-340)*g
        c.save(); c.translate(X,Y); c.scale(g*k,g*k); text(c,tx,0,.35*sz,sz,f,mixc(base,hot,min(1,b*1.2)) if co is None else mixc(base,(1,1,1),.55*b),1,track=track,align=.5); c.restore()
def lens(c,t,shots,jolts=(),cy=1180.):
    """Hard cuts and a punch on one picture. shots: (from, zoom at the cut, zoom it settles at, seconds, focus x, focus y, turn). jolts: moments the frame shakes."""
    t0,z0,z1,d,fx,fy,a=[q for q in shots if t>=q[0]-1e-6][-1]; z=z0+(z1-z0)*out(min(1,(t-t0)/d))+.030*max(0.,t-t0-d); j=sum(math.exp(-(t-q)/.075)*(t>=q) for q in jolts); c.translate(W/2+30*j*math.sin(t*71),cy+34*j*math.cos(t*83)); c.rotate(a+.012*j*math.sin(t*63)); c.scale(z*(1+.02*j),z*(1+.02*j)); c.translate(-fx,-fy)
# ---------- the two things a reel asks for: a send while people are still watching, a follow from those who stayed ----------
def call(c,t,tx,t0,t1,y=1440,x=75,room=930,plus=False):
    """A strip that unrolls under the headline. Gold with a paper plane for the send, cream with a plus for the follow."""
    q=out(ramp(t,t0,t0+.30))*(1-ramp(t,t1,t1+.18))
    if q<=0: return
    sz=min(50,(room-128)/max(1e-6,width(tx,1000,"big",-.012))*1000); h=max(78,sz*.70+46); L=width(tx,sz,"big",-.012)+128; c.save(); c.translate(x,y-h/2); c.rotate(-.010); c.rectangle(-16,-h,(L+40)*q,2*h); c.clip()
    for dx,cc in ((9,(.05,.02,.03,.36)),(0,(*(CREAM if plus else GOLDT),1))): c.new_path(); c.move_to(dx-3,-h/2+dx*1.3); c.line_to(L+dx+2,-h/2-3+dx*1.3); c.line_to(L+dx-4,h/2+2+dx*1.3); c.line_to(dx+3,h/2+dx*1.3); c.close_path(); c.set_source_rgba(*cc); c.fill()
    k=1+.10*math.exp(-((t-t0-.45)/.12)**2); c.save(); c.translate(52,0); c.scale(k,k); c.new_path(); c.arc(0,0,27,0,7); c.set_source_rgb(*(VERM if plus else NIGHT)); c.fill(); c.set_source_rgb(*CREAM)
    if plus: c.rectangle(-14,-3.5,28,7); c.rectangle(-3.5,-14,7,28); c.fill()
    else: c.new_path(); c.move_to(-15,-2); c.line_to(16,-14); c.line_to(5,16); c.line_to(-1,4); c.close_path(); c.fill(); c.move_to(16,-14); c.line_to(-1,4); c.set_line_width(2.6); c.set_source_rgb(*NIGHT); c.stroke()
    c.restore(); text(c,tx,96,sz*.35,sz,"big",NIGHT,1,track=-.012); c.restore()
