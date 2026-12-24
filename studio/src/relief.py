"""Gilded relief: real terrain toned in gold leaf and engraved like a banknote. Builds on the first atlas engine for type, borders and cameras."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import sys, ctypes, math
0
from atlas import *
import atlas, cv2
C=ROOT+"cache"; cv2.setNumThreads(1)
SH=np.load(f"{C}/shade.npy",mmap_mode="r"); HT=np.load(f"{C}/height.npy",mmap_mode="r"); SS=np.load(f"{C}/seashade.npy",mmap_mode="r"); SD=np.load(f"{C}/seadepth.npy",mmap_mode="r")
def inv_merc(y): return np.degrees(2*np.arctan(np.exp(np.radians(y)))-np.pi/2)
def ramp_lut(stops):
    p=np.array([s[0] for s in stops])*255; x=np.arange(256); return np.stack([np.interp(x,p,[s[1][i] for s in stops]) for i in (2,1,0)],1).astype(np.uint8)   # BGR
GOLD_L=ramp_lut([(0,(38,26,13)),(.2,(74,51,23)),(.42,(134,95,40)),(.64,(208,156,70)),(.84,(244,205,126)),(1,(255,242,208))])
DIM_L=ramp_lut([(0,(11,10,9)),(.25,(27,24,19)),(.5,(55,47,36)),(.75,(94,81,60)),(1,(150,131,99))])
SEA_L=ramp_lut([(0,(6,9,12)),(.35,(12,19,25)),(.65,(24,38,47)),(1,(58,80,90))])
def smooth(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
class Tex:
    """One zoom level: the same ground in a dim and a gilded version."""
    def __init__(s,bbox,S,land,pitch=7.0,ang=32,boost=1.0):
        s.b=lon0,lat0,lon1,lat1=bbox; s.S=S; s.x0=lon0; s.y1=merc(lat1); w,h=int((lon1-lon0)*S),int((s.y1-merc(lat0))*S); s.w,s.h=w,h
        lon=lon0+(np.arange(w)+.5)/S; lat=inv_merc(s.y1-(np.arange(h)+.5)/S); X=np.broadcast_to(((lon+180)*30-.5).astype(np.float32),(h,w)); Y=np.broadcast_to(((90-lat)*30-.5).astype(np.float32)[:,None],(h,w)); X=np.ascontiguousarray(X); Y=np.ascontiguousarray(Y)
        ox,oy=max(0,int(X.min())-4),max(0,int(Y.min())-4); ex,ey=int(X.max())+6,int(Y.max())+6; cut=lambda a,k: np.array(a[oy//k:ey//k+2,ox//k:ex//k+2])
        sh=cv2.remap(cut(SH,1),X-ox,Y-oy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); ht=cv2.remap(cut(HT,1).astype(np.float32),X-ox,Y-oy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        X2,Y2=(X+.5)/2-.5-ox//2,(Y+.5)/2-.5-oy//2; ss=cv2.remap(cut(SS,2),X2,Y2,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); sd=cv2.remap(cut(SD,2),X2,Y2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)/255
        yy,xx=np.mgrid[0:h,0:w].astype(np.float32); a=math.radians(ang); d=np.tanh((sh-128)/98)*.60; lift=np.clip(ht/4600,0,1)
        t=(.42+.80*d+.15*lift)*boost; ph=(xx*math.cos(a)+yy*math.sin(a))/pitch+ht/900+d*.55; v=np.abs((ph%1)*2-1); line=smooth(np.clip(t,.04,1)*1.12-v,-.30,.30)
        tone=np.clip(t*.66+line*(.10+.46*np.clip(t,0,1)),0,1); g=cv2.LUT(cv2.merge([(tone*255).astype(np.uint8)]*3),GOLD_L[None]); td=np.clip((t*.70+line*.24*np.clip(t+.15,0,1))*.92,0,1); dd=cv2.LUT(cv2.merge([(td*255).astype(np.uint8)]*3),DIM_L[None])
        # sea: engraved water lines that follow the coast, over the real shape of the sea floor
        m=np.zeros((h,w),np.uint8); sf=cairo.ImageSurface(cairo.FORMAT_A8,w,h); c=cairo.Context(sf); cam=Cam(lon0,0,S,0,0); cam.y=s.y1
        c.new_path(); atlas_path(c,land,cam,w,h); c.set_source_rgba(1,1,1,1); c.fill(); sf.flush(); m=np.frombuffer(sf.get_data(),np.uint8).reshape(h,sf.get_stride())[:,:w].copy(); s.land=m
        dist=cv2.distanceTransform((m<128).astype(np.uint8),cv2.DIST_L2,5)/S; wl=np.zeros((h,w),np.float32)
        ds=cv2.GaussianBlur((ss-128)/110,(0,0),max(.6,S/34))*min(1.,(70/S)**.35); q=dist*S/ (pitch*1.9); fade=np.exp(-dist/(1.15)); L=np.abs((q**.82%1)*2-1); wl=smooth(L,.72,.97)*fade
        tsea=np.clip(.15+.33*sd+.46*ds+.20*np.exp(-dist/.7)+.42*wl,0,1); se=cv2.LUT(cv2.merge([(tsea*255).astype(np.uint8)]*3),SEA_L[None])
        ml=cv2.merge([m]*3).astype(np.float32)/255; s.dim=(se+(dd.astype(np.float32)-se)*ml).astype(np.uint8); s.gold=(se+(g.astype(np.float32)-se)*ml).astype(np.uint8); s.ht=ht*(m>127)
def atlas_path(c,rs,cam,w,h,pad=300):
    for a in rs:
        p=cam.arr(a)
        if p[:,0].max()<-pad or p[:,0].min()>w+pad or p[:,1].max()<-pad or p[:,1].min()>h+pad: continue
        L=p.tolist(); c.move_to(*L[0]); [c.line_to(*q) for q in L[1:]]; c.close_path()
def view(c):
    """The cairo picture as a numpy array that shares its memory."""
    s=c.get_target(); s.flush(); return np.frombuffer(s.get_data(),np.uint8).reshape(H,s.get_stride()//4,4)
def mask(cam,parts):
    """parts = [(rings, alpha)] -> 0..1 coverage picture"""
    sf=cairo.ImageSurface(cairo.FORMAT_A8,W,H); c=cairo.Context(sf)
    for rs,a in parts: c.new_path(); path(c,rs,cam); c.set_source_rgba(1,1,1,a); c.fill()
    sf.flush(); return np.frombuffer(sf.get_data(),np.uint8).reshape(H,sf.get_stride())[:,:W]
def warp(tex,which,cam,s):
    k=cam.s/s.S; tx=cam.cx+(s.x0-cam.x)*cam.s; ty=cam.cy-(s.y1-cam.y)*cam.s; return cv2.warpAffine(tex,np.float32([[k,0,tx+.5*k-.5],[0,k,ty+.5*k-.5]]),(W,H),flags=cv2.INTER_LINEAR if k>.62 else cv2.INTER_AREA,borderValue=(9,8,7))
def pick(levels,scale):
    """Two nearest zoom levels and how much of the finer one to use."""
    L=sorted(levels,key=lambda t:t.S); 
    if scale<=L[0].S*1.0: return L[0],L[0],0.
    for a,b in zip(L,L[1:]):
        if scale<b.S:
            u=(math.log(scale)-math.log(a.S))/(math.log(b.S)-math.log(a.S)); return a,b,float(smooth(np.float64(u),.38,.72))
    return L[-1],L[-1],0.
def ground(c,levels,cam,lit=(),dim=1.0):
    """Paint the relief map, with the lit shapes in gold leaf."""
    a,b,u=pick(levels,cam.s)
    def lay(which):
        A=warp(getattr(a,which),which,cam,a)
        return A if u<=.004 else (warp(getattr(b,which),which,cam,b) if u>=.996 else cv2.addWeighted(A,1-u,warp(getattr(b,which),which,cam,b),u,0))
    o=lay("dim")
    if dim!=1: o=cv2.convertScaleAbs(o,alpha=dim)
    lit=[p for p in lit if p[1]>.003]
    if lit: m=mask(cam,lit).astype(np.float32)*(1/255.); o=cv2.blendLinear(o,lay("gold"),1-m,m)
    v=view(c); cv2.cvtColor(o,cv2.COLOR_BGR2BGRA,dst=v); c.get_target().mark_dirty()
def borders(c,reg,cam,a=1,skip=()):
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.new_path(); [path(c,r,cam) for n,r in reg.c_r.items() if n not in skip]; c.set_line_width(4.5); c.set_source_rgba(.03,.025,.02,.55*a); c.stroke_preserve(); c.set_line_width(1.7); c.set_source_rgba(.62,.52,.33,.62*a); c.stroke()
def rim(c,rs,cam,a=1,w=3.6,col=(.98,.83,.50),glow=1):
    if a<=0: return
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.new_path(); path(c,rs,cam)
    for ww,k in ((26,.07*glow),(14,.13*glow),(7.5,.22*glow)): c.set_line_width(ww); c.set_source_rgba(.98,.72,.28,k*a); c.stroke_preserve()
    c.set_line_width(w); c.set_source_rgba(*col,a); c.stroke()
# ---------- flying over the ground ----------
_L=ctypes.CDLL(ROOT+"src/fly.so"); F_=ctypes.c_float; I_=ctypes.c_int; P8=ctypes.POINTER(ctypes.c_ubyte)
HAZE=(22,46,68)   # BGR, the bronze air at the horizon
_gy=np.linspace(0,1,H)[:,None]
class Fly:
    """A stretch of ground with gilded areas and outlines baked in, seen from the air."""
    def __init__(s,tex,lit=(),lines=(),words=(),zs=15/111000.,smooth_h=1.6,dash=()):
        s.t=tex; cam=Cam(tex.b[0],0,tex.S,0,0); cam.y=tex.y1; w,h=tex.w,tex.h; o=tex.dim.copy()
        def cov(draw):
            sf=cairo.ImageSurface(cairo.FORMAT_A8,w,h); c=cairo.Context(sf); c.set_line_join(cairo.LINE_JOIN_ROUND); draw(c); sf.flush(); return np.frombuffer(sf.get_data(),np.uint8).reshape(h,sf.get_stride())[:,:w].copy()
        for rs,k in lit:
            m=cov(lambda c:(atlas_path(c,rs,cam,w,h),c.set_source_rgba(1,1,1,k),c.fill())).astype(np.float32)/255; o=cv2.blendLinear(o,tex.gold,1-m,m)
        for rs,lw,col,a,gl in lines:
            many=rs if isinstance(rs[0],list) else [rs]
            m=cov(lambda c:([atlas_path(c,q,cam,w,h) for q in many],c.set_line_width(lw),c.set_source_rgba(1,1,1,1),c.set_dash([14,11]) if any(rs is q for q in dash) else None,c.stroke())).astype(np.float32)/255
            if gl:
                b=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),4.2),(w,h)); g=np.clip(b*gl*3.2,0,1)[...,None]*np.array([52,150,214],np.float32); o=np.clip(o+g,0,255).astype(np.uint8)
            o=cv2.blendLinear(o,np.full_like(o,tuple(int(v*255) for v in col[::-1])),1-m*a,m*a)
        for txt,lo,la,size,ang,face,col,a,tr in words:   # lettering laid on the ground; size in degrees
            def wr(c): x,y=cam.pt(lo,la); c.translate(x,y); c.rotate(math.radians(ang)); text_path(c,txt,0,0,size*tex.S,face,tr,.5); c.set_source_rgba(1,1,1,1); c.fill()
            m=cov(wr).astype(np.float32)/255; o=cv2.blendLinear(o,np.full_like(o,tuple(int(v*255) for v in col[::-1])),1-m*a,m*a)
        o=np.dstack([o,255-tex.land]); s.m=[np.ascontiguousarray(o)]
        while len(s.m)<6: s.m.append(np.ascontiguousarray(cv2.pyrDown(s.m[-1])))
        k=max(1,int(tex.S//34)); s.k=tex.S/k; s.h=np.ascontiguousarray(cv2.resize(cv2.GaussianBlur(tex.ht,(0,0),k*smooth_h),(int(w/k),int(h/k)),interpolation=cv2.INTER_AREA).astype(np.float32)); s.zs=zs
    def draw(s,c,lon,lat,alt,head,f=1350,cx=W/2,hor=640,s0=.3,s1=26,fog=(6.5,17),clock=0,glow=1.):
        v=view(c); y=np.clip((np.arange(H)-(hor-620))/620.,0,1)[:,None]**3.2*glow; ink=np.array([[8,9,11]],np.float32); v[...,:3]=(ink+(np.array([HAZE],np.float32)-ink)*y).astype(np.uint8)[:,None,:]; v[...,3]=255; v[int(hor)+2:]=HAZE+(255,)
        for i in range(26):   # an engraver's sky: ruled lines that open out with height
            q=int(hor-6-7*i-1.25*i*i)
            if q>40: v[q,:,:3]=np.clip(v[q,:,:3].astype(np.int16)+np.array([10,19,27])*(1-i/26)*glow,0,255).astype(np.uint8)
        n=len(s.m); s.cam=(lon,merc(lat),alt,math.radians(head),f,cx,hor)
        _L.fly(s.h.ctypes.data_as(ctypes.POINTER(F_)),s.h.shape[1],s.h.shape[0],(P8*n)(*[m.ctypes.data_as(P8) for m in s.m]),(I_*n)(*[m.shape[1] for m in s.m]),(I_*n)(*[m.shape[0] for m in s.m]),n,F_(s.t.x0),F_(s.t.y1),F_(s.k),F_(s.t.S),
          F_(lon),F_(merc(lat)),F_(alt),F_(math.radians(head)),F_(f),F_(cx),F_(hor),F_(s.zs),F_(s0),F_(s1),F_(fog[0]),F_(fog[1]),(F_*3)(*[float(q) for q in HAZE]),F_(clock),v.ctypes.data_as(P8),W,H); c.get_target().mark_dirty()
    def pt(s,lon,lat,h=0):
        """Screen position and scale (pixels per degree) of a place, at height h metres."""
        x,y,z,a,f,cx,hor=s.cam; dx,dy=lon-x,merc(lat)-y; d=dx*math.sin(a)+dy*math.cos(a); r=dx*math.cos(a)-dy*math.sin(a); d=max(d,.01); return cx+r*f/d,hor+(z-h*s.zs)*f/d,f/d
