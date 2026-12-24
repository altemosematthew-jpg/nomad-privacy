"""Scene parts shared by every plate: big type, stamps, coins, papers, ships, frames."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
from relief import *
BPM=96; BEAT=60/BPM
def b(n): return n*BEAT
def back(t,k=1.9): t=max(0.,min(1.,t)); u=t-1; return 1+(k+1)*u**3+k*u*u
def scrim(c,y1=760,a=.86,y0=0):
    g=cairo.LinearGradient(0,y0,0,y1); g.add_color_stop_rgba(0,*INK,a); g.add_color_stop_rgba(.62,*INK,a*.80); g.add_color_stop_rgba(1,*INK,0); c.set_source(g); c.rectangle(0,y0,W,y1-y0); c.fill()
def say(c,t,rows,t0,t1,x=W/2,align=.5,halo=18,first=False):
    """rows=[(text,baseline y,size,face,colour,delay in seconds)]; each line rises out of its own baseline."""
    o=1-ramp(t,t1-.14,t1)
    if t<t0 or o<=0: return
    for i,(tx,y,sz,face,col,dl) in enumerate(rows):
        q=1. if (first and i==0) else out(ramp(t,t0+dl,t0+dl+.22))
        if q<=0: continue
        sz=min(sz,sz*930/max(1,width(tx,sz,face))); c.save(); c.rectangle(0,y-sz*1.02,W,sz*1.38); c.clip(); text(c,tx,x,y+(1-q)*sz*.72-(1-o)*16,sz,face,col,min(1,q*1.6)*o,align=align,halo=halo,halo_a=.9); c.restore()
def frame(c,cam=None,plate=None,grat=5,a=1):
    """Depth and grain, and the small series line. No ruled border: Instagram says it shows reels with borders less."""
    c.set_source_surface(SHADE); c.paint(); c.set_source_surface(GRAIN); c.paint()
    if plate:
        w=width(plate,27,"reg",.22); text(c,plate,W/2,236,27,"reg",GOLD,.95*a,track=.22,align=.5,halo=12); c.new_path()
        for sgn in (-1,1): x=W/2+sgn*(w/2+26); c.move_to(x,227); c.line_to(x+sgn*74,227)
        c.set_line_width(1.6); c.set_source_rgba(*GOLD,.6*a); c.stroke()
def path_cam(keys,t,cy=1010):
    """Camera moves with the map's centre lower on the screen, so the headline has room."""
    q=cam_path(keys,t); q.cy=cy; return q
def gold_grad(x0,y0,x1,y1,shift=0):
    g=cairo.LinearGradient(x0,y0,x1,y1)
    for p,col in ((0,(.36,.24,.09)),(.22,(.80,.58,.24)),(.42,(1,.90,.62)),(.55,(.88,.66,.30)),(.78,(.50,.34,.13)),(1,(.92,.72,.36))): g.add_color_stop_rgb(min(1,max(0,p+shift)),*col)
    return g
_g={}
def guilloche(c,cx,cy,R0,t,a=.5,petals=12,key="a"):
    """Banknote lathe-work, drawn once and turned slowly."""
    if key not in _g:
        n=int(R0*2+20); s=cairo.ImageSurface(cairo.FORMAT_ARGB32,n,n); q=cairo.Context(s); q.translate(n/2,n/2); th=np.linspace(0,2*np.pi,1100)
        for lo,hi,p,k,w,al in ((.30,1.0,petals,22,1.15,.62),(.16,.56,petals+7,16,1.0,.5),(.80,1.0,petals*3,9,1.0,.55)):
            for i in range(k):
                f=i/k*math.pi; r=R0*((lo+hi)/2+(hi-lo)/2*np.sin(p*th+0)*math.cos(f)*.96+(hi-lo)*.10*np.sin(2*p*th+f)); L=np.stack([r*np.cos(th+f*.13),r*np.sin(th+f*.13)],1).tolist(); q.move_to(*L[0]); [q.line_to(*z) for z in L[1:]]; q.close_path(); q.set_line_width(w); q.set_source_rgba(*GOLD,al); q.stroke()
        _g[key]=(s,n)
    s,n=_g[key]; c.save(); c.translate(cx,cy); c.rotate(t*.05); c.translate(-n/2,-n/2); c.set_source_surface(s); c.paint_with_alpha(a); c.restore()
def ring_text(c,tx,cx,cy,r,size,mid,face="reg",col=INK,a=1,track=.12,inside=False):
    f=F[face]; w=width(tx,size,face,track); ang=mid-w/r/2 if not inside else mid+w/r/2
    for ch in tx:
        cw=width(ch,size,face)+track*size; h=ang+cw/r/2 if not inside else ang-cw/r/2; c.save(); c.translate(cx+math.cos(h)*r,cy+math.sin(h)*r); c.rotate(h+math.pi/2 if not inside else h-math.pi/2); text(c,ch,0,0,size,face,col,a,align=.5); c.restore(); ang+=cw/r if not inside else -cw/r
def coin(c,x,y,r,t,big="10¢",around=None,a=1):
    c.push_group(); c.save(); c.translate(x,y)
    for q in range(14): c.arc(0,10+q*2.2,r*1.02+q*1.6,0,2*math.pi); c.set_source_rgba(0,0,0,.055); c.fill()
    c.arc(0,0,r,0,2*math.pi); c.set_source(gold_grad(-r*math.cos(t*.7),-r*math.sin(t*.7+.8),r*math.cos(t*.7),r*math.sin(t*.7+.8))); c.fill()
    for i in range(150): h=i/150*2*math.pi; c.move_to(math.cos(h)*r*.952,math.sin(h)*r*.952); c.line_to(math.cos(h)*r*.995,math.sin(h)*r*.995)
    c.set_line_width(r*.013); c.set_source_rgba(.17,.10,.03,.62); c.stroke()
    for k,w,al in ((.935,.012,.75),(.66,.008,.7),(.635,.004,.6)): c.arc(0,0,r*k,0,2*math.pi); c.set_line_width(r*w); c.set_source_rgba(.17,.10,.03,al); c.stroke()
    c.save(); c.arc(0,0,r*.63,0,2*math.pi); c.clip()
    for i in range(-40,41): c.move_to(-r,i*r*.034+r*.3); c.line_to(r,i*r*.034-r*.3)
    c.set_line_width(r*.007); c.set_source_rgba(.17,.10,.03,.28); c.stroke(); c.restore(); c.restore()
    s=r*.60; text(c,big,x+r*.012,y+s*.345+r*.012,s,"bold",(1,.95,.78),.8,align=.5); text(c,big,x,y+s*.345,s,"bold",(.13,.075,.02),1,align=.5)
    if around: ring_text(c,around[0],x,y,r*.755,r*.125,-math.pi/2,"bold",(.15,.09,.025)); ring_text(c,around[1],x,y,r*.845,r*.125,math.pi/2,"bold",(.15,.09,.025),inside=True)
    c.pop_group_to_source(); c.paint_with_alpha(a)
def stamp(c,t,t0,x,y,big,small="",size=132,rot=-.12,col=(.93,.36,.22),a=1):
    """Slams down from twice its size."""
    if t<t0 or a<=0: return
    q=ramp(t,t0,t0+.13); z=1+(1-q)**2*1.1; w=max(width(big,size,"bold",.05),width(small,size*.30,"bold",.12) if small else 0); h=size*(1.02 if not small else 1.50); c.push_group(); c.save(); c.translate(x,y); c.rotate(rot); c.scale(z,z); px,py=size*.34,size*.26
    c.rectangle(-w/2-px,-size*.86-py,w+2*px,h+2*py-size*.02); c.set_source_rgba(*INK,.80); c.fill_preserve(); c.set_line_width(size*.075); c.set_source_rgba(*col,1); c.stroke(); c.rectangle(-w/2-px+size*.10,-size*.86-py+size*.10,w+2*px-size*.20,h+2*py-size*.22); c.set_line_width(size*.02); c.stroke()
    text(c,big,0,0,size,"bold",col,1,track=.05,align=.5)
    if small: text(c,small,0,size*.50,size*.30,"bold",col,1,track=.12,align=.5)
    c.restore(); c.pop_group_to_source(); c.paint_with_alpha(min(1,q*2)*a)
def paper(c,x,y,w,h,rot=0,z=1,a=1):
    """Starts a sheet of old paper; draw on it in its own coordinates (centre 0,0), then call paper_end."""
    c.push_group(); c.save(); c.translate(x,y); c.rotate(rot); c.scale(z,z)
    for q in range(12): c.rectangle(-w/2-q*2,-h/2+8+q*2.4,w+q*4,h+q*2); c.set_source_rgba(0,0,0,.05); c.fill()
    g=cairo.LinearGradient(-w/2,-h/2,w/2,h/2); [g.add_color_stop_rgb(p,*q) for p,q in ((0,(.95,.90,.78)),(.5,(.93,.87,.73)),(1,(.84,.76,.60)))]; c.rectangle(-w/2,-h/2,w,h); c.set_source(g); c.fill()
    r=np.random.default_rng(4)
    for i in range(170): X,Y=r.uniform(-w/2,w/2),r.uniform(-h/2,h/2); c.move_to(X,Y); c.line_to(X+r.uniform(-26,26),Y+r.uniform(-5,5)); c.set_line_width(.8); c.set_source_rgba(.45,.33,.18,.13); c.stroke()
    for m,lw in ((26,5),(38,1.6)): c.rectangle(-w/2+m,-h/2+m,w-2*m,h-2*m); c.set_line_width(lw); c.set_source_rgba(.12,.08,.04,.9); c.stroke()
def paper_end(c,a=1): c.restore(); c.pop_group_to_source(); c.paint_with_alpha(a)
PI=(.12,.08,.045)
def ironclad(c,x,y,s,t,face=1,a=1,seed=0):
    """A 1870s warship in profile: hull, three masts with yards, one funnel. s = pixels for the whole length."""
    if s<8: return
    k=s/200; c.push_group(); c.save(); c.translate(x,y+1.2*k*math.sin(t*1.7+seed)*2); c.rotate(.012*math.sin(t*1.3+seed)); c.scale(k*face,k)
    c.save(); c.scale(1,-.42); c.translate(0,2); _ship(c); c.set_source_rgba(.02,.03,.04,.55); c.fill(); c.restore()
    for i in range(9): q=(t*.22+i/9+seed*.3)%1; c.arc(18-q*92,-62-q*34+4*math.sin(i*2.1),5+q*17,0,2*math.pi); c.set_source_rgba(.78,.70,.58,.34*(1-q)**1.3); c.fill()
    _ship(c); c.set_source_rgba(.055,.045,.035,1); c.set_line_width(5); c.stroke_preserve(); g=cairo.LinearGradient(0,-60,0,20); g.add_color_stop_rgb(0,.99,.90,.70); g.add_color_stop_rgb(.7,.86,.68,.38); g.add_color_stop_rgb(1,.40,.27,.12); c.set_source(g); c.fill()
    for mx,h in ((-58,92),(-4,108),(50,90)):
        c.move_to(mx,-12); c.line_to(mx,-h)
        for u,l in ((.46,25),(.68,19),(.86,12)): c.move_to(mx-l,-h*u); c.line_to(mx+l,-h*u+1)
    c.move_to(98,-14); c.line_to(126,-26); c.move_to(-58,-92); c.line_to(-4,-108); c.line_to(50,-90); c.line_to(122,-25); c.move_to(-58,-92); c.line_to(-99,-14); c.set_line_width(1.7); c.set_source_rgba(.98,.88,.66,.95); c.stroke()
    for i in range(9): c.rectangle(-62+i*15,-7,6,4)
    c.set_source_rgba(.10,.07,.04,1); c.fill()
    for sd in (-1,1): c.move_to(sd*-100 if sd<0 else -96,17); c.curve_to(-140,19,-170,21,-206,21+sd*3)
    c.set_line_width(1.6); c.set_source_rgba(.75,.82,.85,.5); c.stroke(); c.restore(); c.pop_group_to_source(); c.paint_with_alpha(a)
def _ship(c): c.new_path(); c.move_to(-100,-13); c.line_to(98,-15); c.curve_to(103,-4,100,8,94,17); c.line_to(-90,17); c.curve_to(-98,10,-102,0,-100,-13); c.close_path(); c.rectangle(12,-50,13,38); c.rectangle(-36,-21,22,9)
def patrol(c,x,y,s,t,a=1):
    if s<6 or a<=0: return
    k=s/130; c.push_group(); c.save(); c.translate(x,y+3*math.sin(t*2.2)); c.rotate(.022*math.sin(t*1.9)); c.scale(k,k)
    def hull(): c.new_path(); c.move_to(-60,-4); c.line_to(68,-14); c.curve_to(60,6,50,18,42,21); c.line_to(-52,21); c.close_path(); c.move_to(-30,-6); c.line_to(-26,-31); c.line_to(12,-31); c.line_to(26,-10); c.close_path(); c.rectangle(-9,-66,3,36)
    c.save(); c.scale(1,-.5); c.translate(0,-62); hull(); c.set_source_rgba(.02,.03,.04,.5); c.fill(); c.restore(); hull(); c.set_source_rgba(.05,.04,.03,1); c.set_line_width(7); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); g=cairo.LinearGradient(0,-60,0,22); g.add_color_stop_rgb(0,1,.96,.86); g.add_color_stop_rgb(1,.72,.62,.44); c.set_source(g); c.fill()
    for i in range(3): c.rectangle(-20+i*11,-26,7,8)
    c.set_source_rgba(.08,.06,.04,1); c.fill(); w=4*math.sin(t*6); c.move_to(-6,-66); c.curve_to(8,-70+w,18,-62-w,34,-66+w); c.line_to(34,-46+w); c.curve_to(18,-42-w,8,-50+w,-6,-46); c.close_path(); c.set_source_rgba(*GOLD,1); c.fill(); c.restore(); c.pop_group_to_source(); c.paint_with_alpha(a)
def pin(c,x,y,label,a=1,size=40,side=1,face="it",col=IVORY):
    if a<=0: return
    c.new_path(); c.arc(x,y,11,0,2*math.pi); c.set_source_rgba(*IVORY,a); c.fill_preserve(); c.set_line_width(5); c.set_source_rgba(*INK,a); c.stroke(); text(c,label,x+side*26,y+size*.32,size,face,col,a,align=0 if side>0 else 1,halo=13)
def shake(t,t0,amp=16,d=.34):
    if t<t0 or t>t0+d: return 0,0
    q=(t-t0)/d; k=amp*(1-q)**2; return k*math.sin(q*47),k*math.cos(q*39)
# ---------- news and market parts ----------
RED=(.96,.36,.20)
def odometer(c,val,cx,y,size,prefix="$",dec=2,col=IVORY,face="bold",a=1,suffix=""):
    """A price that rolls like a mechanical counter."""
    if a<=0: return
    cw=max(width(str(i),size,face) for i in range(10)); s=f"{val:,.{dec}f}"; W0=width(prefix,size,face)+sum(cw if ch.isdigit() else width(ch,size,face) for ch in s)+width(suffix,size,face); x=cx-W0/2; text(c,prefix,x,y,size,face,col,a,halo=14); x+=width(prefix,size,face); n=sum(ch.isdigit() for ch in s); k=0; top=round(val*10**dec,6)
    for ch in s:
        if not ch.isdigit(): text(c,ch,x,y,size,face,col,a,halo=14); x+=width(ch,size,face); continue
        p=n-1-k; d=(top/10**p)%10; base=math.floor(d+1e-6); fr=d-base
        if p>0: z=top/10**p; z-=math.floor(z+1e-9); fr=max(0,(z-(1-10.**-p))*10**p) if z>1-10.**-p+1e-9 else 0   # a higher digit turns only during the last cent, so the number always reads true
        c.save(); c.rectangle(x-4,y-size*.80,cw+8,size*.98); c.clip()
        for j in (0,1): text(c,str(int(base+j)%10),x+cw/2,y+(j-fr)*size*.98,size,face,col,a,align=.5,halo=14)
        c.restore(); x+=cw; k+=1
    text(c,suffix,x,y,size,face,col,a,halo=14)
def tanker(c,x,y,s,t,face=1,a=1,seed=0,smoke=0):
    """A modern oil tanker in profile, s pixels long."""
    if s<8 or a<=0: return
    k=s/200; c.push_group(); c.save(); c.translate(x,y+.8*k*math.sin(t*1.5+seed)*2); c.scale(k*face,k)
    def hull(): c.new_path(); c.move_to(-100,-10); c.line_to(-96,-14); c.line_to(92,-12); c.line_to(104,-20); c.curve_to(101,-6,97,4,90,13); c.line_to(-92,13); c.curve_to(-98,8,-101,0,-100,-10); c.close_path(); c.rectangle(-92,-44,24,32); c.rectangle(-84,-58,9,16); c.rectangle(-94,-48,29,6)
    c.save(); c.scale(1,-.4); c.translate(0,4); hull(); c.set_source_rgba(.02,.03,.04,.5); c.fill(); c.restore(); hull(); c.set_source_rgba(.05,.04,.03,1); c.set_line_width(5); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); g=cairo.LinearGradient(0,-50,0,14); g.add_color_stop_rgb(0,1,.93,.74); g.add_color_stop_rgb(.68,.88,.69,.38); g.add_color_stop_rgb(.70,.50,.33,.14); g.add_color_stop_rgb(1,.32,.21,.09); c.set_source(g); c.fill()
    for i in range(7): c.rectangle(-52+i*20,-18,2.4,6)
    c.move_to(-60,-15.5); c.line_to(86,-14.5); c.rectangle(-4,-30,2.6,17); c.rectangle(6,-30,2.6,17); c.set_source_rgba(.98,.88,.66,1); c.set_line_width(2); c.stroke_preserve(); c.fill(); [c.rectangle(-89+i*6,-40,3.6,4) for i in range(3)]; c.set_source_rgba(.09,.06,.04,1); c.fill()
    for sd in (0,1): c.move_to(-98,13); c.curve_to(-130,14,-160,16,-196,16+sd*5)
    c.set_line_width(1.5); c.set_source_rgba(.75,.82,.85,.5); c.stroke()
    if smoke>0:
        for i in range(12): q=(t*.30+i/12)%1; c.arc(30-q*70+5*math.sin(i*2.3),-18-q*96,7+q*26,0,2*math.pi); c.set_source_rgba(.30,.25,.21,.55*(1-q)*smoke); c.fill()
        for i in range(5): q=(t*1.4+i/5)%1; c.arc(30+6*math.sin(i*3.1),-14-q*20,7*(1-q)+2,0,2*math.pi); c.set_source_rgba(1,.52,.18,.8*(1-q)*smoke); c.fill()
    c.restore(); c.pop_group_to_source(); c.paint_with_alpha(a)
def ping_ring(c,x,y,q,r=110,col=RED,flat=1.,lw=6):
    if not 0<q<1: return
    c.save(); c.translate(x,y); c.scale(1,flat); c.new_path(); c.arc(0,0,8+r*out(q),0,2*math.pi); c.restore(); c.set_line_width(lw*(1-q)+1); c.set_source_rgba(*col,(1-q)**.8); c.stroke()
def dot(c,x,y,r=9,col=RED,a=1): c.new_path(); c.arc(x,y,r,0,2*math.pi); c.set_source_rgba(*col,a); c.fill_preserve(); c.set_line_width(3.4); c.set_source_rgba(*INK,a); c.stroke()
def barrel(c,x,y,w_,h_,t=0,a=1,plate="BRENT CRUDE"):
    """An engraved oil barrel in gold."""
    c.push_group(); c.save(); c.translate(x,y); e=w_*.13
    for q in range(12): c.save(); c.translate(0,h_/2+6); c.scale(1,.22); c.arc(0,0,w_/2+q*5,0,2*math.pi); c.restore(); c.set_source_rgba(0,0,0,.07); c.fill()
    def body(): c.new_path(); c.move_to(-w_/2,-h_/2); c.line_to(-w_/2,h_/2); c.save(); c.translate(0,h_/2); c.scale(w_/2,e); c.arc_negative(0,0,1,math.pi,0); c.restore(); c.line_to(w_/2,-h_/2); c.save(); c.translate(0,-h_/2); c.scale(w_/2,e); c.arc(0,0,1,0,math.pi); c.restore(); c.close_path()
    g=cairo.LinearGradient(-w_/2,0,w_/2,0)
    for p,col in ((0,(.17,.11,.04)),(.14,(.55,.38,.15)),(.33,(1,.88,.58)),(.46,(.86,.65,.30)),(.72,(.46,.31,.12)),(.92,(.20,.13,.05)),(1,(.34,.23,.09))): g.add_color_stop_rgb(p,*col)
    body(); c.set_source(g); c.fill_preserve(); c.save(); c.clip()
    for i in range(int(h_/7)+20): yy=-h_/2-20+i*7; c.move_to(-w_/2,yy); c.curve_to(-w_/4,yy+e*1.3,w_/4,yy+e*1.3,w_/2,yy)
    c.set_line_width(1.3); c.set_source_rgba(.13,.08,.03,.42); c.stroke()
    for f in (-.17,.17,-.47,.47):
        yy=f*h_
        for d,col,lw in ((0,(.12,.07,.02),13),(-3,(1,.90,.62),4)): c.move_to(-w_/2,yy+d); c.curve_to(-w_/4,yy+d+e*1.3,w_/4,yy+d+e*1.3,w_/2,yy+d); c.set_line_width(lw); c.set_source_rgba(*col,.72); c.stroke()
    c.restore(); c.save(); c.translate(0,-h_/2); c.scale(w_/2,e); c.new_path(); c.arc(0,0,1,0,2*math.pi); c.restore(); c.set_source_rgb(.78,.57,.25); c.fill_preserve(); c.set_line_width(5); c.set_source_rgb(1,.90,.62); c.stroke(); c.save(); c.translate(0,-h_/2); c.scale(w_/2*.90,e*.84); c.new_path(); c.arc(0,0,1,0,2*math.pi); c.restore(); c.set_source_rgb(.30,.20,.08); c.fill(); c.save(); c.translate(w_*.18,-h_/2+2); c.scale(1,.34); c.arc(0,0,w_*.055,0,2*math.pi); c.restore(); c.set_source_rgb(.90,.70,.36); c.fill()
    if plate: text(c,plate,0,e*1.02,w_*.098,"bold",(.11,.065,.02),1,track=.06,align=.5)
    c.restore(); c.pop_group_to_source(); c.paint_with_alpha(a)
def quote(c,t,t0,t1,lines,who,y=560,size=150):
    """Someone's exact words, with their name."""
    a=ramp(t,t0,t0+.12)*(1-ramp(t,t1-.14,t1))
    if a<=0: return
    n=len(lines)
    for i,(tx,dl) in enumerate(lines): q=out(ramp(t,t0+dl,t0+dl+.22)); text(c,tx,W/2,y+i*size*1.04+(1-q)*26,min(size,size*930/width(tx,size,"it")),"it",IVORY,a*q,align=.5,halo=20)
    text(c,who,W/2,y+(n-1)*size*1.04+82,32,"bold",GOLD,a*ramp(t,t0+.25,t0+.5),track=.14,align=.5,halo=12)
def polyline(c,P,col=GOLD,lw=4,a=1,dash=None,off=0,cap=True):
    c.new_path(); c.move_to(*P[0]); [c.line_to(*q) for q in P[1:]]; c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND)
    if dash: c.set_dash(dash,off)
    if cap: c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgba(*col,a); c.stroke(); c.set_dash([]); c.set_line_cap(cairo.LINE_CAP_BUTT)
def smooth_path(P,n=16):
    """A smooth line through map points."""
    P=[np.array(p,float) for p in P]; Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; o=[]
    for a,b_,c_,d in zip(Q,Q[1:],Q[2:],Q[3:]):
        for i in range(n): u=i/n; o.append(tuple(.5*((2*b_)+(-a+c_)*u+(2*a-5*b_+4*c_-d)*u*u+(-a+3*b_-3*c_+d)*u**3)))
    return o+[tuple(P[-1])]
def along(p,u): u=max(0,min(1,u))*(len(p)-1); i=min(int(u),len(p)-2); f=u-i; return p[i][0]+(p[i+1][0]-p[i][0])*f,p[i][1]+(p[i+1][1]-p[i][1])*f
class Clock:
    """Scene times and spoken-word times for one reel."""
    def __init__(s,name):
        import json; J=json.load(open(f"{ROOT}work/audio/{name}.json")); s.S=J["S"]; s.T=[b(x) for x in s.S]; s.total=s.T[-1]; s.L=J["lines"]
    def at(s,line,word,k=0):
        import re; return [t for x,t in s.L[line]["words"] if re.sub(r"[^a-z0-9']","",x.lower())==word][k]-.05
    def scene(s,t): return max(0,min(len(s.T)-2,next((k for k in range(len(s.T)-1) if t<s.T[k+1]-1e-6),len(s.T)-2)))
def run(c,t,CK,SC,skip=()):
    i=CK.scene(t); SC[i](c,t,t-CK.T[i],(t-CK.T[i])/(CK.T[i+1]-CK.T[i])); q=t-CK.T[i]
    if i and q<.07 and i not in skip: c.set_source_rgba(1,.93,.76,.28*(1-q/.07)); c.paint()
def names_on(c,cam,L,a=1,size=27,col=PALE,face="reg"):
    for n,lo,la in L: x,y=cam.pt(lo,la); text(c,n,x,y,size,face,col,.88*a,track=.2,align=.5,halo=10,halo_a=.8)
def chip(c,x,y,s,t=0,a=1,label="AI"):
    """A gold processor: package, die and pins."""
    if a<=0: return
    c.push_group(); c.save(); c.translate(x,y)
    for q in range(12): c.rectangle(-s/2-q*2,-s/2+8+q*2.4,s+q*4,s+q*2); c.set_source_rgba(0,0,0,.05); c.fill()
    n=13; p=s/(n+1)
    for i in range(n):
        o=-s/2+p*(i+1)
        for r in range(4): c.save(); c.rotate(r*math.pi/2); c.rectangle(o-p*.22,-s/2-p*1.15,p*.44,p*1.3); c.set_source(gold_grad(o-p*.3,0,o+p*.3,0)); c.fill(); c.restore()
    c.rectangle(-s/2,-s/2,s,s); g=cairo.LinearGradient(-s/2,-s/2,s/2,s/2); [g.add_color_stop_rgb(q,*k) for q,k in ((0,(.16,.13,.09)),(1,(.07,.055,.04)))]; c.set_source(g); c.fill_preserve(); c.set_line_width(4); c.set_source_rgba(*GOLD,.9); c.stroke()
    r=np.random.default_rng(3)
    for k in range(4):
        c.save(); c.rotate(k*math.pi/2)
        for i in range(9): o=-s*.40+s*.10*i; d=s*(.29+.03*(i%3)); c.move_to(o,-s*.47); c.line_to(o,-d-s*.03); c.line_to(o*.62,-s*.27)
        c.set_line_width(2); c.set_source_rgba(*GOLD,.55); c.stroke(); c.restore()
    d=s*.52; c.rectangle(-d/2,-d/2,d,d); c.set_source(gold_grad(-d/2*math.cos(t*.6),-d/2,d/2*math.cos(t*.6),d/2)); c.fill_preserve(); c.set_line_width(5); c.set_source_rgba(.12,.075,.02,.9); c.stroke()
    for i in range(1,8): c.move_to(-d/2,-d/2+d*i/8); c.line_to(d/2,-d/2+d*i/8); c.move_to(-d/2+d*i/8,-d/2); c.line_to(-d/2+d*i/8,d/2)
    c.set_line_width(1.2); c.set_source_rgba(.15,.09,.03,.4); c.stroke(); text(c,label,0,d*.17,d*.48,"bold",(.12,.07,.02),1,align=.5); c.restore(); c.pop_group_to_source(); c.paint_with_alpha(a)
_mc={}
def mini(c,x,y,r,a=1):
    """A small coin, drawn once and stamped many times."""
    k=int(r)
    if k not in _mc:
        n=k*2+8; s=cairo.ImageSurface(cairo.FORMAT_ARGB32,n,n); q=cairo.Context(s); q.translate(n/2,n/2); q.arc(0,3,k,0,7); q.set_source_rgba(0,0,0,.5); q.fill(); q.arc(0,0,k,0,7); q.set_source(gold_grad(-k,-k,k,k)); q.fill_preserve(); q.set_line_width(1.6); q.set_source_rgba(.15,.09,.03,.8); q.stroke(); q.arc(0,0,k*.76,0,7); q.set_line_width(1.2); q.stroke(); f=F["bold"]; text_path(q,"$",0,k*.42,k*1.15,"bold",0,.5); q.set_source_rgba(.13,.075,.02,1); q.fill(); _mc[k]=(s,n)
    s,n=_mc[k]; c.save(); c.translate(x-n/2,y-n/2); c.set_source_surface(s); c.paint_with_alpha(a); c.restore()
