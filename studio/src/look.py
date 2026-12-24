"""Parts every new-look reel shares: suns, paper strips, turning prices, printed photos, pre-drawn sprites, night maps."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import sys
from pop import *
def cairo_rgb(im): h,w=im.shape[:2]; s=cairo.ImageSurface(cairo.FORMAT_RGB24,w,h); b_=np.frombuffer(s.get_data(),np.uint8).reshape(h,s.get_stride()//4,4); b_[:,:w,:3]=im; s.mark_dirty(); return s
SUN=dots(980,980,17,40,lambda x,y: np.clip((np.hypot(x-490,y-490)-250)/250,0,1)**1.3*.85*(np.hypot(x-490,y-490)<470))
def sun(c,x,y,r,col,dot,k=1.):
    c.new_path(); c.arc(x,y,r*k,0,7); c.set_source_rgb(*col); c.fill(); c.save(); c.translate(x,y); c.scale(r*k/470,r*k/470); c.set_source_rgba(*dot,1); c.mask_surface(SUN,-490,-490); c.restore()
def card(f,w,col=CREAM,crop=None,bd=20,bot=20,fx=None):
    """A printed photo with a paper border."""
    im=cv2.imread(f) if isinstance(f,str) else f; im=im[crop[1]:crop[3],crop[0]:crop[2]] if crop else im; k=w/im.shape[1]; im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); im=cv2.convertScaleAbs(im,alpha=1.12,beta=-4); im=fx(im) if fx else im; im=cv2.copyMakeBorder(im,bd,bot,bd,bd,cv2.BORDER_CONSTANT,value=tuple(int(v*255) for v in col[::-1])); al=np.full(im.shape[:2],255,np.uint8); return Cut(np.dstack([im,al]),im.shape[1],edge=0,con=1.)
def strip(c,t,tx,x,y,size,col,bg,t0,rot=0.,align=0.,face="big",until=None,pad=(24,17)):
    """A headline on a strip of cut paper that unrolls as it is spoken."""
    q=out(ramp(t,t0,t0+.20))
    if q<=0 or (until and t>=until): return
    w_=width(tx,size,face,-.015); h=size*.70+2*pad[1]; c.save(); c.translate(x,y); c.rotate(rot); X=-(w_+2*pad[0])*align; tw=(w_+2*pad[0])*q
    for dx,dy,cc in ((9,13,(.05,.02,.03,.34)),(0,0,(*bg,1))): c.new_path(); c.move_to(X+dx-3,-h+pad[1]+dy); c.line_to(X+tw+dx+2,-h+pad[1]+dy-3); c.line_to(X+tw+dx-4,pad[1]+dy+2); c.line_to(X+dx+3,pad[1]+dy); c.close_path(); c.set_source_rgba(*cc); c.fill()
    c.rectangle(X,-h*1.3,max(0,tw-6),h*2); c.clip(); text(c,tx,X+pad[0],0,size,face,col,1,track=-.015); c.restore()
def roll(c,val,cx,y,size,col,dec=2,prefix="$",suffix=""):
    """A number that turns like a mechanical counter."""
    f="big"; cw=max(width(str(i),size,f) for i in range(10))*.97; tx=f"{val:,.{dec}f}"; W0=width(prefix,size,f)+sum(cw if ch.isdigit() else width(ch,size,f) for ch in tx)+width(suffix,size,f); x=cx-W0/2; text(c,prefix,x,y,size,f,col); x+=width(prefix,size,f); n=sum(ch.isdigit() for ch in tx); k=0; top=round(val*10**dec,6)
    for ch in tx:
        if not ch.isdigit(): text(c,ch,x,y,size,f,col); x+=width(ch,size,f); continue
        q=n-1-k; z=top/10**q; b_=math.floor(z%10+1e-6)
        if q==0: fr=z%10-b_
        else: z-=math.floor(z+1e-9); fr=max(0,(z-(1-10.**-q))*10**q) if z>1-10.**-q+1e-9 else 0
        c.save(); c.rectangle(x-3,y-size*.80,cw+6,size*.96); c.clip()
        for j in (0,1): text(c,str(int(b_+j)%10),x+cw/2,y+(j-fr)*size*.96,size,f,col,align=.5)
        c.restore(); x+=cw; k+=1
    text(c,suffix,x,y,size,f,col)
def tick(c,x,y,d,p,a=1,up=True,col=NIGHT,size=40,pt=VERM):
    if a<=0: return
    c.new_path(); c.arc(x,y,15,0,7); c.set_source_rgba(*CREAM,a); c.fill(); c.arc(x,y,8,0,7); c.set_source_rgba(*pt,a); c.fill(); text(c,p,x,y+(-44 if up else 86),size*1.25,"big",col,a,track=-.02,align=.5); text(c,d,x,y+(-100 if up else 128),size*.74,"semi",col,a*.86,align=.5)
class Sprite:
    """A vector drawing kept as a picture, so hundreds can be on screen."""
    def __init__(s,w,h,f,ss=1): s.w,s.h=w,h; s.s=cairo.ImageSurface(cairo.FORMAT_ARGB32,int(w*ss),int(h*ss)); c=cairo.Context(s.s); c.scale(ss,ss); c.translate(w/2,h/2); f(c); s.s.flush(); s.ss=ss
    def put(s,c,x,y,rot=0.,k=1.,a=1.,sy=1.):
        if a<=0: return
        c.save(); c.translate(x,y); c.rotate(rot); c.scale(k/s.ss,k*sy/s.ss); c.set_source_surface(s.s,-s.w*s.ss/2,-s.h*s.ss/2); c.paint_with_alpha(a); c.restore()
def notesprite(w,tag="$1B",shadow=True):
    def f(c):
        if shadow: c.rectangle(-w/2+3,-w*.22+5,w,w*.44); c.set_source_rgba(.02,.05,.04,.30); c.fill()
        h=w*.44; c.rectangle(-w/2,-h/2,w,h); c.set_source_rgb(*hx("#BFF2CF")); c.fill(); c.rectangle(-w/2+3.2,-h/2+3.2,w-6.4,h-6.4); c.set_line_width(1.8); c.set_source_rgb(*hx("#0C6B45")); c.stroke(); c.arc(0,0,h*.34,0,7); c.set_source_rgb(*hx("#1E9E6A")); c.fill(); text(c,tag,0,h*.105,h*.30,"big",CREAM,1,align=.5)
        for u in (-1,1): c.rectangle(u*w*.36-w*.045,-h*.10,w*.09,h*.20); c.set_source_rgb(*hx("#1E9E6A")); c.fill()
    return Sprite(w+16,w*.44+16,f,1)
# ---------- maps at night ----------
class Pic:
    """A map picture in plain degrees, placed so a map camera can fly over it."""
    def __init__(s,im,lon0,lat1,R,S,bbox=None):
        b0=bbox or (lon0,lat1-im.shape[0]/R,lon0+im.shape[1]/R,lat1); s.S=S; s.x0=b0[0]; s.y1=merc(b0[3]); w,h=int((b0[2]-b0[0])*S),int((s.y1-merc(b0[1]))*S); s.w,s.h=w,h; lon=b0[0]+(np.arange(w)+.5)/S; lat=inv_merc(s.y1-(np.arange(h)+.5)/S); X=np.ascontiguousarray(np.broadcast_to(((lon-lon0)*R-.5).astype(np.float32),(h,w))); Y=np.ascontiguousarray(np.broadcast_to(((lat1-lat)*R-.5).astype(np.float32)[:,None],(h,w))); s.dim=cv2.remap(im,X,Y,cv2.INTER_CUBIC if S>R*.9 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
def flat(c,tex,cam):
    k=cam.s/tex.S; tx=cam.cx+(tex.x0-cam.x)*cam.s; ty=cam.cy-(tex.y1-cam.y)*cam.s; o=cv2.warpAffine(tex.dim,np.float32([[k,0,tx+.5*k-.5],[0,k,ty+.5*k-.5]]),(W,H),flags=cv2.INTER_CUBIC if k>1.05 else (cv2.INTER_LINEAR if k>.62 else cv2.INTER_AREA),borderMode=cv2.BORDER_REPLICATE); v=view(c); cv2.cvtColor(o,cv2.COLOR_BGR2BGRA,dst=v); c.get_target().mark_dirty()
def land(lon0,lat1,R,w,h):
    """Land as 0..1 from the height map, softly edged."""
    lon=lon0+(np.arange(w)+.5)/R; lat=lat1-(np.arange(h)+.5)/R; X=np.ascontiguousarray(np.broadcast_to(((lon+180)*30-.5).astype(np.float32),(h,w))); Y=np.ascontiguousarray(np.broadcast_to(((90-lat)*30-.5).astype(np.float32)[:,None],(h,w))); ox,oy=int(X.min())-4,int(Y.min())-4; z=cv2.remap(np.array(relief.HT[oy:int(Y.max())+6,ox:int(X.max())+6]).astype(np.float32),X-ox,Y-oy,cv2.INTER_CUBIC); return np.clip(z/6.,0,1),z
def nightgrade(im,L=None,sea=(26,10,70),ground=(74,38,150),gold=(255,196,84),hot=(255,246,214),glow=.55,gain=1.25,th=.16):
    """Violet land, near-black sea, gold city lights with a bloom."""
    f=im.astype(np.float32)/255; g=f.max(2); li=np.clip((g-th)/(1-th),0,1)*gain; h,w=g.shape; q=cv2.resize(li,(w//4,h//4),interpolation=cv2.INTER_AREA); b1=cv2.resize(cv2.GaussianBlur(q,(0,0),2.2),(w,h)); b2=cv2.resize(cv2.GaussianBlur(q,(0,0),7),(w,h)); L=np.clip((cv2.GaussianBlur(g,(0,0),1.2)-.030)/.05,0,1) if L is None else L
    A_=lambda c_: np.array(c_[::-1],np.float32)/255; o=A_(sea)*(1-L[...,None])+A_(ground)*L[...,None]; k=np.clip(li,0,1)[...,None]; o=o*(1-k*.9)+A_(gold)*k*.9; o+=A_(hot)*(np.clip(li-.55,0,1)*1.0)[...,None]; o+=A_((255,140,60))*(glow*b1+glow*.8*b2)[...,None]; return (np.clip(o,0,1)*255).astype(np.uint8)
