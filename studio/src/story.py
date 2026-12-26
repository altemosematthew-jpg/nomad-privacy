"""Draws any story from a plan (JSON). Each scene names a kind of picture, the words that land in it and the objects it uses.
Kinds: hero, price, count, map, quote, paper, photo, bars, split, days. See RUNBOOK.md for every option."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import sys
from look import *
import json,re,os
VIO,VIOD,DEEP,EMER,EMERD,MINT,MINTD,LILAC,LILACD=[hx(x) for x in ("#5B2BFF","#3F17CF","#1B0B4B","#008A5C","#006B47","#B6F5D4","#6EDDAA","#D9C9FF","#B197FF")]
REDD=hx("#C81E08"); AQD=hx("#2FB9B4")
PAL=dict(violet=(VIO,VIOD,CREAM,GOLDT),green=(EMER,EMERD,CREAM,GOLDT),red=(VERM,REDD,CREAM,GOLDT),blue=(COBALT,hx("#1631BD"),CREAM,GOLDT),sea=(SEA,hx("#0B5563"),CREAM,GOLDT),night=(DEEP,hx("#33188A"),CREAM,GOLDT),lilac=(LILAC,LILACD,DEEP,VIO),mint=(MINT,MINTD,DEEP,VIO),blush=(BLUSH,ROSE,DEEP,VIO),aqua=(AQUA,AQD,SEA,REDD),turq=(hx("#17C3B2"),hx("#0E9C8E"),DEEP,CREAM))
SUNC=dict(violet=(ROSE,hx("#FF4F93")),green=(MINT,MINTD),red=(BLUSH,ROSE),blue=(AQUA,AQD),sea=(VERM,REDD),night=(VERM,REDD),lilac=(VERM,REDD),mint=(ROSE,hx("#FF4F93")),blush=(LILAC,LILACD),aqua=(VERM,REDD),turq=(BLUSH,ROSE))
COL=dict(cream=CREAM,gold=GOLDT,red=VERM,violet=VIO,night=DEEP,green=EMER,blue=COBALT,rose=ROSE,aqua=AQUA,mint=MINT,lilac=LILAC,sea=SEA)
SIZE=dict(chip=620,coin=600,die=600,dome=1000,drum=540,gavel=860,mic=620,pen=1080,pen2=1080,pig=760,ship=1090,tanker=1060); LOWS={"ship","tanker","pen","pen2","gavel"}
norm=lambda x: re.sub(r"[^a-z0-9']","",x.lower().replace("’","'"))
says=lambda p: [p["say"]] if isinstance(p["say"],str) else p["say"]
low=lambda x,y: np.clip((y-560)/1500,0,1)**1.2*.58
def shade(c,col=DEEP,y1=860,a=.93):
    g=cairo.LinearGradient(0,0,0,y1); g.add_color_stop_rgba(0,*col,a); g.add_color_stop_rgba(.58,*col,a*.80); g.add_color_stop_rgba(1,*col,0); c.set_source(g); c.rectangle(-260,-260,W+520,y1+260); c.fill()   # wider than the frame, so a shake never shows its edge
# ---------- small things that fly, fill and ride ----------
class CutSprite:
    def __init__(s,q,sh=(7,12,.34)): s.q=q; s.w=q.w-2*q.p; s.h=q.h-2*q.p; s.sh=sh
    def put(s,c,x,y,rot=0.,k=1.,a=1.,sy=1.): put(c,s.q,x,y,rot,k,a,sh=s.sh,sy=sy)
def card_sprite(tag,bar=VERM,w=118):
    def f(c):
        h=w*.66; c.rectangle(-w/2+4,-h/2+7,w,h); c.set_source_rgba(.03,.0,.12,.32); c.fill(); c.rectangle(-w/2,-h/2,w,h); c.set_source_rgb(*CREAM); c.fill(); c.rectangle(-w/2,-h/2,w,h*.21); c.set_source_rgb(*bar); c.fill(); z=min(w*.42,(w-14)/max(1e-6,width(tag,1000,"big",-.01))*1000); text(c,tag,0,h*.105+z*.35,z,"big",DEEP,1,align=.5)
    s=Sprite(w+32,w*.66+32,f); s.w0,s.h0=w,w*.66; return s
def dot_sprite(w,col):
    def f(c): c.arc(2,4,w/2,0,7); c.set_source_rgba(.03,0,.1,.3); c.fill(); c.arc(0,0,w/2,0,7); c.set_source_rgb(*col); c.fill()
    s=Sprite(w+12,w+12,f); s.w0=s.h0=w; return s
def sprite(kind,w=150,tag=None,col=CREAM):
    """note, card and dot are drawn; anything else is a cut-out by name."""
    if kind=="note": s=notesprite(w,tag or "$1"); s.w0,s.h0=w,w*.44; return s
    if kind=="card": return card_sprite(tag or "YES",w=w)
    if kind=="dot": return dot_sprite(w,col)
    s=CutSprite(Cut(kind,w,edge=6 if w>140 else 4,con=1.06,eps=1.2 if w<200 else 2.)); s.w0,s.h0=s.w,s.h; return s
# ---------- one scene: its words, its colours, its overlays ----------
class Ctx:
    def __init__(s,St,k):
        s.St,s.k,s.p=St,k,St.P[k]; p=s.p; s.t0,s.t1=St.T[k],St.T[k+1]; s.n=s.t1-s.t0; s.words=[(norm(w),t-.05) for i in St.of[k] for w,t in St.L[i]["words"]]; s.bg=p.get("bg","violet"); s.base,s.dot,s.ink,s.hot=PAL[s.bg]; s.ptr=0; s.H=None; s.end=St.L[St.of[k][-1]]["end"]; s.over_=[]; s._prep()
    def bad(s,m): raise SystemExit(f"scene {s.k+1} ({s.p['kind']}): {m}\n  spoken words: {' '.join(w for w,_ in s.words)}")
    def at(s,key):
        """When a word is said: 'word', 'word:2' for its second time, or a number of seconds after the scene starts."""
        if isinstance(key,(int,float)): return s.t0+key
        if re.fullmatch(r"-?[\d.]+",key): return s.t0+float(key)
        w,_,n=key.partition(":"); q=[t for x,t in s.words if x==norm(w)]; n=int(n or 1)
        return q[n-1] if len(q)>=n else s.bad(f"'{key}' is never said here")
    def ev(s,t,name,pan=0.,lv=0.,**k): s.St.ev.append(dict(t=float(t),e=name,pan=pan,lv=lv,scene=s.k,**k))
    def find(s,tx,an,soft=False):
        if an:
            if re.fullmatch(r"-?[\d.]+",an): return s.t0+float(an)
            w,_,n=an.partition(":"); I=[i for i,(x,_) in enumerate(s.words) if x==norm(w)]
            if not I: s.bad(f"headline word '{tx}' waits for '{an}', which is never said")
            i=I[int(n)-1] if n else next((j for j in I if j>=s.ptr),I[0])
        else:
            i=next((j for j in range(max(0,s.ptr-1),len(s.words)) if s.words[j][0]==norm(tx)),None)
            if i is None and soft:   # the opening headline is all there from the first frame, so a word he never says just doesn't light up
                i=next((j for j,(z,_) in enumerate(s.words) if z==norm(tx)),None)
                return -9. if i is None else s.words[i][1]
            if i is None: s.bad(f"headline word '{tx}' isn't said (after the word before it). Add @word, like {tx}@{s.words[0][0]}")
        s.ptr=i+1; return s.words[i][1]
    def rows(s,R,w=930,x=W/2,top=276,limit=800,mx=330,align=.5,soft=False):
        """Rows of a headline. A word lands when it is spoken. WORD@said waits for another word, WORD* takes the accent colour, _ joins words."""
        L=[]
        for r in R:
            o=[]
            for tk in r.split():
                hot=tk.endswith("*"); tk=tk.rstrip("*"); tx,_,an=tk.partition("@"); tx=tx.replace("_"," "); o.append((tx.replace("'","’"),s.find(tx,an,soft))+((s.hot,) if hot else ()))
            L.append(o)
        f=1.
        while 1:
            P=block([{"w":o,"width":w*f,"gap":28*f,"mx":mx*f} for o in L],w*f,x=x,top=top,align=align); bot=max(q[2] for q in P)
            if bot<=limit or f<.45: return P,bot,len(L[0])
            f*=.95
    def _prep(s):
        p=s.p; H=p.get("heads") or ([p["head"]] if p.get("head") else []); s.H=[]; lim=p.get("limit",dict(price=640,count=640,bars=640,split=560).get(p["kind"],800)); top=p.get("top",276); s.bot=top
        for i,R in enumerate(H):
            big=p["kind"]=="quote" and i==len(H)-1; P,b_,n0=s.rows(R,limit=lim if not big else 960,mx=330 if not big else 270,top=top,soft=s.k==0 and i==0 and not p.get("build"),**(dict(x=75,align=0.) if big and p.get("left",True) else {})); s.H.append([P,None,s.ink,n0 if s.k==0 and i==0 else 0]); s.bot=max(s.bot,b_)
        for a,b_ in zip(s.H,s.H[1:]): a[1]=min(q[6] for q in b_[0])-.03
        for l in p.get("labels",[]): l["t"]=s.at(l.get("say",0.2))
        for l in p.get("strips",[]): l["t"]=s.at(l.get("say",0.2)); s.ev(l["t"],"rip",0,-3)
        for l in p.get("cards",[]):
            l["t"]=s.at(l.get("say",0.3)); f=l["file"]; f=f if f.startswith("/") else A+"photos/"+f; os.path.exists(f) or s.bad(f"there is no picture at {f}"); l["q"]=card(f,l.get("w",620),crop=l.get("crop")); s.ev(l["t"],"shutter",.2)
    def field(s,cover=low): return field(s.base,s.dot,24,40,cover)
    def tape(s,c,P,w=56,off=0.,t=0.,**k): tape(c,P,w,off=off,t=t,txt=k.pop("txt",s.St.txt),**k)
    def over(s,c,t,v):
        p=s.p
        for l in p.get("cards",[]):
            q=out(ramp(t,l["t"],l["t"]+.35)); sd=l.get("side",1)
            if q>0: x=l.get("x",W/2)+sd*900*(1-q); y=l.get("y",1130); r=l.get("rot",.035)+.10*sd*(1-q); put(c,l["q"],x,y,r,1+.02*ramp(t,l["t"],s.t1),1,sh=(20,28,.42)); l.get("note") and label(c,l["note"],x,min(1226,y+l["q"].h/2-l["q"].p+36),27,a=q)
        for i,(P,until,col,first) in enumerate(s.H): told(c,t,P,[q[6] for q in P],col,s.hot,until=until) if s.k==0 and i==0 and not p.get("build") else slam(c,t,P,col,until=until,first=first)
        for l in p.get("strips",[]): strip(c,t,l["text"],l.get("x",75),l.get("y",s.bot+100),l.get("size",56),COL[l.get("col","night")],COL[l.get("on","cream")],l["t"],l.get("rot",-.012),face=l.get("face","big"))
        for l in p.get("labels",[]): label(c,l["text"],l.get("x",W/2),l.get("y",1226),l.get("size",29),DEEP,CREAM,ramp(t,l["t"],l["t"]+.2),align=l.get("align",.5))
        if p.get("credit"): label(c,p["credit"],75,p.get("credit_y",1500 if p["kind"] in ("count","bars") else 1226),25,a=.95*ramp(v,.3,.6),align=0)
    def flock(s,cx,cy):
        """Things in the air: up (tossed), fall (rain down), burst (fly out on a word), across (blown past)."""
        z=s.p.get("fly")
        if not z: return None
        z=dict(kind=z) if isinstance(z,str) else z; n=z.get("n",26); g=z.get("how","up"); sp=sprite(z["kind"],z.get("w",dict(note=150,card=118).get(z["kind"],120)),z.get("tag")); r=np.random.default_rng(12+s.k); R=r.random((n,6)); t0=s.at(z["say"]) if "say" in z else s.t0-(.62 if s.k==0 else .1); s.ev(max(s.t0,t0),"flips",0,0,n=min(14,n))
        def f(c,t,front):
            q0=t-t0
            if q0<0: return
            for i in range(n):
                if (i%2==1)!=front: continue
                a,b_,d,e,k,h=R[i]; k=.72+.4*k
                if g=="up": q=q0+(i%5)*.03; vx=-.8+1.6*a; x=cx+vx*980*(1-math.exp(-q*1.25)); y=max(cy-420+40*(i%3),cy+80-(.75+.5*b_)*620*(1-math.exp(-q*1.9))*(.62+.38*(i%4)/3)+150*q**1.5+22*math.sin(q*3+e*6)); sp.put(c,x+30*math.sin(q*2.2+e*6),y,.5*math.sin(q*1.7+e*6)+(d-.5)*.7,k*(1.18 if front else .86),1,sy=.35+.65*abs(math.cos(q*2.4+e*6)))
                elif g=="fall": q=(q0*(.34+.2*b_)+d)%1.15; sp.put(c,60+960*a+36*math.sin(q*9+e*6),s.bot+20+(1750-s.bot)*q,.6*math.sin(q*6+e*6),k*(1.1 if front else .8),min(1,q*8),sy=.35+.65*abs(math.cos(q*8+e*6)))
                elif g=="burst": q=q0/1.5; an=-math.pi*(.08+.84*a); m=out(min(1,q)); (q<1.35) and sp.put(c,cx+math.cos(an)*(320+420*b_)*m,cy-120+math.sin(an)*(260+380*d)*m+520*q*q,(e-.5)*3*q,k,max(0,min(1,(1.35-q)*4)),sy=.3+.7*abs(math.cos(q*8+e*6)))
                else: q=(q0*(.55+.45*a)+b_)%1.25-.12; sp.put(c,-120+1320*q,s.bot+120+760*d+40*math.sin(q*7+e*6),.5*math.sin(q*5+e*6),k,1,sy=.3+.7*abs(math.cos(q*8+e*6)))
        return f
def shots(x):
    """Scene one gets a punch and two hard cuts, so a stranger's thumb has a reason to stop. "cuts" in the plan names the words (or seconds) they fall on; "focus" is what the close shot looks at."""
    p=x.p; k=p["kind"]
    if x.k or p.get("calm"): return None
    if k not in ("hero","photo","split"): x.jolts=(.03,); return [(x.t0,1.0 if k=="map" else 1.16,1.0,.28,W/2,1180.,0.)]
    n=x.n; c1,c2=[x.at(q) for q in p.get("cuts",[max(.8,min(1.3,.34*n)),max(1.7,min(2.3,.68*n))])]; fx,fy=p.get("focus",[p.get("x",W/2)-60,p.get("y",1180)-60]); x.ev(c1-.08,"whoosh",.2,-3); x.ev(c1+.02,"hit",0,-4); x.ev(c2-.08,"whoosh",-.2,-3); x.ev(c2+.02,"hit",0,-3); x.jolts=(.03,c1+.02,c2+.03)
    return [(x.t0,1.38,1.0,.30,W/2,1180.,0.),(c1,p.get("close",1.45),p.get("close",1.45)*1.07,.8,fx,fy,-.03),(c2,1.16,1.0,.28,W/2,1180.,0.)]
def band(c,col,y0,y1):
    """Keeps the headline readable when the picture comes close: the scene's own colour, fading out below it."""
    g=cairo.LinearGradient(0,0,0,y1); g.add_color_stop_rgba(0,*col,1); g.add_color_stop_rgba(y0/y1,*col,1); g.add_color_stop_rgba(1,*col,0); c.set_source(g); c.rectangle(0,0,W,y1); c.fill()
# ---------- hero: one big object on a sun ----------
def hero(x,cover=False):
    p=x.p; n=p.get("cut"); f=x.field(); sc=None if p.get("sun")==False else (SUNC[p["sun"]] if p.get("sun") else SUNC[x.bg])
    q=Cut(n,p.get("w",SIZE.get(n,760)),edge=11,con=p.get("con",1.1)) if n else None; hh,ww=(q.h-2*q.p,q.w-2*q.p) if q else (500,700); cx=p.get("x",W/2); cy=p.get("y",max(x.bot+70+hh/2,1200)); r=min(480,max(ww,hh)*.5+50); lo=p.get("low",n in LOWS); a=ww/2; y0=cy+.12*hh; F=x.flock(cx,cy); yb=cy+hh*.42
    B1=curve([(-120,y0+230),(40,y0+185),(max(cx-a*1.06,70),y0+75),(max(cx-a*.96,120),y0-20),(max(cx-a*.66,200),y0-62)]); B2=curve([(max(cx-a*.98,130),y0-30),(max(cx-a*.80,210),y0+50),(cx-a*.38,y0+112),(cx+a*.05,y0+126),(cx+a*.48,y0+104),(min(cx+a*.88,1000),y0+40),(1110,y0+4),(1230,y0-14)]); B3=curve([(-120,yb+70),(180,yb+24),(520,yb+62),(840,yb+14),(1220,yb-30)])
    hit=x.at(p["hit"]) if "hit" in p else None
    if hit: x.ev(hit,"hit")
    x.ev(x.t0,"drop" if x.k==0 else "whoosh",-.2)
    def d(c,t,v,u):
        lay(c,f,12*math.sin(t*.9),-10*u); g=out(ramp(v,-.1,.4)) if x.k else 1.
        if sc: sun(c,cx,cy-20,r,*sc,.94+.06*g+.03*u)
        if F: F(c,t,False)
        jolt=26*math.exp(-((t-hit-.08)/.09)**2) if hit else 0
        if lo: x.tape(c,B3,60,off=-t*200,t=t)
        else: x.tape(c,B1,56,off=-t*200,t=t)
        if q: put(c,q,cx,cy+80*(1-g)+6*math.sin(t*2.1)-jolt,p.get("rot",0)+.014*math.sin(t*1.6),(1+.035*u)*(.9+.1*g),1,sh=(24,30,.36))
        if not lo: x.tape(c,B2,56,off=-t*200-400,t=t)
        if F: F(c,t,True)
    return d
# ---------- price: a line that moves, and a number that turns ----------
def price(x):
    p=x.p; D=p["points"]; n=len(D); V=[float(d[1]) for d in D]; lo,hi=min(V),max(V); sg=p.get("seg",n-2); f=x.field(); y1=max(x.bot+440,1050); y2=max(y1+330,1390); X=[190+i*(620/(n-1)) for i in range(n)]; Y=[y2-(v-lo)/((hi-lo) or 1)*(y2-y1) for v in V]; up=V[sg+1]>=V[sg]; pre,suf,dec=p.get("pre","$"),p.get("suf",""),p.get("dec",2)
    L=bend([(-160,Y[0]+(46 if Y[1]<Y[0] else -30))]+list(zip(X,Y))[:sg+2]+[(X[sg+1]+62,Y[sg+1]+(-10 if up else 12))],70); idx=[int(np.argmin(np.hypot(L[:,0]-a,L[:,1]-b_)))/len(L) for a,b_ in list(zip(X,Y))[:sg+2]]; h=x.at(p.get("from",.4)); e=max(x.at(p.get("to",x.end-x.t0)),h+.5)+.1; q=Cut(p.get("ride","coin"),p.get("w",205),edge=7,con=1.05); lift=(q.h/2-q.p)+30; a0,b0=p.get("show",[V[sg],V[sg+1]]); cx=p.get("cx",310 if up else 760); cy=x.bot+p.get("cy",190); fmt=lambda v: f"{pre}{v:,.{dec}f}{suf}"
    N=sprite("note",168,p.get("tag","$1")) if (not up and p.get("money",True)) else None; x.ev(h,"rise" if up else "fall",0,d=e-h); x.ev(e,"hit",.2)
    def d(c,t,v,u):
        lay(c,f,-10*u,6*math.sin(t)); g=ease(ramp(t,h-.05,e)); k=max(4,int(len(L)*(idx[sg]+(idx[sg+1]-idx[sg])*g)))
        if N:
            for i in range(5):
                z=(t-h-.10*i)/1.7
                if 0<z<1.2: N.put(c,X[sg]+70*i-(260-130*i)*out(min(1,z))+34*math.sin(z*6+i),Y[sg]-110-90*math.sin(math.pi*min(1,z*1.4))+1150*z**1.7+20*i,.3-.5*i+1.3*z,1,1,sy=.3+.7*abs(math.cos(z*6+i)))
        x.tape(c,L[:k],62,off=-t*120,t=t); s_=L[k-1]-L[max(0,k-11)]; an=math.atan2(s_[1],s_[0]); b_=abs(math.sin((t-e)*9))*30*math.exp(-(t-e)*4.5) if t>e else 0; put(c,q,L[k-1][0]+math.sin(an)*lift,L[k-1][1]-math.cos(an)*lift-b_,an*.55,1,sh=(16,24,.34))
        for i in range(sg+1): pk=(i==0 and Y[1]>Y[0]) or (0<i and Y[i]<Y[i-1]); tick(c,X[i],Y[i],D[i][0],fmt(V[i]),ramp(v,.1,.3) if i<sg else ramp(g,.25,.4) if g<1 or i<sg+1 else 1,pk,x.ink,pt=VERM if x.bg!="red" else DEEP)
        roll(c,a0+(b0-a0)*g,cx,cy,p.get("size",128 if up else 138),x.ink,dec,pre,suf); p.get("unit") and text(c,p["unit"],cx,cy+58,36,"semi",x.ink,.95,align=.5)
    return d
# ---------- count: one little picture stands for a number of things ----------
def count(x):
    p=x.p; N=int(p["n"]); f=x.field(); y0=x.bot+120; hh=1590-y0; asp=dict(note=.52,card=.72,dot=1.,ship=.55,tanker=.42).get(p.get("unit","note"),1.); nc=max(1,min(N,int(math.ceil(math.sqrt(N*930*asp/hh))))); nc=min([k for k in range(max(1,int(nc*.75)),min(N,int(nc*1.5)+1)+1)],key=lambda k:(0 if N%k==0 else 1,abs(k-nc))); nr=math.ceil(N/nc); cw=930/nc; ch=min(hh/nr,cw*asp*1.15); w=min(cw*.90,ch/asp*.92,340); sp=sprite(p.get("unit","note"),w,p.get("tag"),COL[p.get("col","cream")]); y0+=max(0,(hh-ch*nr)*.18); S_=[(75+cw*(i%nc+.5),y0+ch*(i//nc+.5)) for i in range(N)]; R=np.random.default_rng(5).random((N,6)); a0=x.at(p.get("from",-.3)); a1=max(a0+.3,x.at(p["to"])) if "to" in p else a0+1.2; g=x.at(p["leave"]) if "leave" in p else None; stay=int(p.get("stay",0)); x.ev(a0,"pops",0,d=a1-a0)
    if g: x.ev(g,"gone")
    def slots(c,a):
        if a<=0: return
        c.set_line_width(2); c.set_dash([7,6]); c.set_source_rgba(*x.ink,a)
        for i in range(stay,N): X,Y=S_[i]; c.rectangle(X-sp.w0*.46,Y-sp.h0*.43,sp.w0*.92,sp.h0*.86)
        c.stroke(); c.set_dash([])
    def d(c,t,v,u):
        lay(c,f,-10*u,8*math.sin(t*.8)); p.get("key") and label(c,p["key"],75,x.bot+76,30,DEEP,CREAM,align=0); n=int(N*np.clip((t-a0)/(a1-a0),0,1)**.8+1e-6); g and slots(c,.42*ramp(t,g,g+.5)); fly=[]
        for i in range(n):
            X,Y=S_[i]; r=R[i]
            if g and i>=stay:
                q=t-(g-.04+.42*((nc-1-i%nc)/nc*.55+(i//nc)/nr*.45)+.10*r[0])
                if q>0: fly.append((i,q)); continue
            ti=a0+(a1-a0)*(((i+1)/N)**1.25); k=ramp(t,ti,ti+.12); sp.put(c,X,Y-26*(1-k),.10*(1-k)*(r[1]-.5),1+.25*(1-k),k)
        for i,q in fly:
            if q<1.5: X,Y=S_[i]; r=R[i]; sp.put(c,X-(980+520*r[1])*q**1.7,Y-(260+520*r[2])*q**1.25+120*q*q+18*math.sin(q*9+r[3]*6),-(1.5+4*r[4])*q,1+.9*q*r[5],1,sy=.25+.75*abs(math.cos(q*(5+4*r[3]))))
    return d
# ---------- quote ----------
def quote_(x):
    p=x.p; f=x.field(lambda X,Y: np.clip(1-np.hypot(X-760,Y-1250)/1150,0,1)**.9*.80); n=p.get("cut","mic"); q=Cut(n,p.get("w",SIZE.get(n,620)),edge=11,con=1.16); tl=curve([(-120,1330),(90,1296),(250,1372),(330,1520),(268,1690),(330,1840),(470,2010)]); X0=p.get("x",745); 
    if x.H and len(x.H)>1: x.H[-1][2]=x.hot if x.bg not in ("red",) else GOLDT
    x.ev(x.t0,"still"); [x.ev(z[6],"tock") for z in (x.H[-1][0] if x.H else [])[:4]]
    def d(c,t,v,u):
        lay(c,f,10*math.sin(t*.8),-14*u); X,Y=X0+8*math.sin(t*1.3),1560-60*out(ramp(v,0,.5))+5*math.sin(t*2.4)
        if n=="mic":
            for j in range(3):
                k=(t*1.2+j/3)%1
                for g in (-1,1): c.new_path(); c.arc(X-118,Y-300,(190 if g>0 else 225)+150*k,(math.pi if g<0 else 0)-.42,(math.pi if g<0 else 0)+.42); c.set_line_width(15*(1-k)+3); c.set_source_rgba(*(VERM if x.bg!="red" else CREAM),.9*(1-k)*ramp(v,.2,.6)); c.stroke()
        x.tape(c,tl,56,off=-t*150,t=t,twist=lambda s: .95*math.sin(s*.0052+t*1.1)); put(c,q,X,Y+90,-.17+.025*math.sin(t*1.9) if n=="mic" else p.get("rot",0),1,sh=(26,30,.32)); p.get("who") and label(c,p["who"],75,1226,30,a=ramp(v,.3,.6),align=0)
    return d
# ---------- paper: a law, a filing, a deal ----------
def sheet(c,x,y,rot,title,rows=7,sign=None,w=880,h=980,hot=()):
    c.save(); c.translate(x,y); c.rotate(rot)
    for dx,dy,cc in ((20,28,(.03,.0,.12,.34)),(0,0,(*CREAM,1))): c.rectangle(-w/2+dx,-h/2+dy,w,h); c.set_source_rgba(*cc); c.fill()
    z=min(46,(w-120)/max(1e-6,width(title,1000,"semi",0))*1000); text(c,title,0,-h/2+92,z,"semi",DEEP,1,align=.5)
    for i in range(rows):
        if i in hot: c.rectangle(-w/2+66,-h/2+142+i*46,(w-132)*(1 if i%4!=3 else .66),32); c.set_source_rgba(*GOLDT,.85); c.fill()
        c.rectangle(-w/2+80,-h/2+150+i*46,(w-160)*(1 if i%4!=3 else .62),15); c.set_source_rgba(*mixc(CREAM,DEEP,.30 if i not in hot else .75),1); c.fill()
    if sign: text(c,"×",-w/2+96,h/2-206,92,"big",VERM,1,align=.5); c.rectangle(-w/2+150,h/2-204,w-250,6); c.set_source_rgb(*DEEP); c.fill(); text(c,sign,-w/2+150,h/2-150,32,"semi",mixc(CREAM,DEEP,.75),1)
    c.restore()
def rubber(c,t,t0,x,y,tx,col=VERM,size=150,rot=-.13):
    """A rubber stamp that lands on its word."""
    q=ramp(t,t0-.06,t0+.08)
    if q<=0: return
    size=min(size,820/max(1e-6,width(tx,1000,"big",0))*1000); w_=width(tx,size,"big",0); k=1+1.1*(1-q)**2; c.save(); c.translate(x,y); c.rotate(rot); c.scale(k,k); c.rectangle(-w_/2-38,-size*.35-40,w_+76,size*.70+80); c.set_source_rgba(*CREAM,.90*q); c.fill_preserve(); c.set_line_width(13); c.set_source_rgba(*col,q); c.stroke(); c.rectangle(-w_/2-20,-size*.35-22,w_+40,size*.70+44); c.set_line_width(4); c.stroke(); text(c,tx,0,size*.35,size,"big",col,q,align=.5); c.restore()
def paper_(x):
    p=x.p; f=x.field(lambda X,Y: np.clip(1-np.hypot(X-300,Y-1500)/1300,0,1)*.7); tl=curve([(-120,860),(70,800),(200,900),(150,1080),(40,1240),(120,1430),(-120,1600)]); tool=p.get("tool","pen2"); q=Cut(tool,p.get("w",SIZE.get(tool,900)),edge=9,con=1.16) if tool else None; st=p.get("stamp"); ts=x.at(st["say"]) if st else None; by=max(x.bot+560,1290); x.ev(x.t0,"still")
    if ts: x.ev(ts,"stamp",.1)
    def d(c,t,v,u):
        lay(c,f,10*math.sin(t*.7),-10*u); x.tape(c,tl,56,off=-t*150,t=t,twist=lambda s: .95*math.sin(s*.0052+t*1.1)); X,Y,r=560,by-40*out(ramp(v,0,.5)),.045+.008*math.sin(t*.9); sheet(c,X,Y,r,p.get("title","The bill"),sign=p.get("sign"),hot=p.get("hot",())); 
        if st: rubber(c,t,ts,X-10,Y-110,st["text"],COL[st.get("col","red")])
        if q: put(c,q,p.get("x",640)+8*math.sin(t*2.3),Y+p.get("dy",330)+9*math.sin(t*3.1),p.get("rot",-.60 if tool.startswith("pen") else -.1)+.02*math.sin(t*1.7),1,sh=(34,46,.36))
    return d
# ---------- photo ----------
def photo(x):
    p=x.p; f=x.field(); P=p["photos"] if "photos" in p else [dict(file=p["file"],note=p.get("note"),crop=p.get("crop"))]; O=[]
    for i,z in enumerate(P): g=z["file"] if z["file"].startswith("/") else A+"photos/"+z["file"]; os.path.exists(g) or x.bad(f"there is no picture at {g}"); O.append((card(g,z.get("w",880 if len(P)==1 else 640),crop=z.get("crop")),z,x.at(z.get("say",0.)) if i or "say" in z else x.t0-.2)); x.ev(max(x.t0,O[-1][2]),"shutter",.2)
    tl=curve([(-120,1690),(200,1652),(560,1700),(860,1640),(1220,1600)])
    def d(c,t,v,u):
        lay(c,f,12*math.sin(t*.8),-10*u); x.tape(c,tl,60,off=-t*170,t=t)
        for i,(q,z,t0) in enumerate(O):
            k=out(ramp(t,t0,t0+.4)); sd=1 if i%2==0 else -1
            if k>0: X=(W/2 if len(O)==1 else W/2+sd*(-130 if i==0 else -140))+sd*1000*(1-k); y0=z.get("y",x.bot+(q.h/2-q.p)+(max(70,(1500-x.bot-(q.h-2*q.p))*.40) if len(O)==1 else 70+i*360)); put(c,q,X,y0+4*math.sin(t*1.5+i),(-.028 if i%2==0 else .035)+.12*sd*(1-k),1+.035*ramp(t,t0,x.t1),1,sh=(22,30,.42)); z.get("note") and label(c,z["note"],X,min(1226,y0+q.h/2-q.p+40),27,a=k)
    return d
# ---------- bars: strips of tape as long as the numbers ----------
def bars(x):
    p=x.p; I=p["items"]; n=len(I); mx=max(float(i[1]) for i in I); f=x.field(); st=min(300,(1330-x.bot-190)/max(1,n-1)) if n>1 else 260; y0=x.bot+200+max(0,(1290-(x.bot+200)-st*(n-1))*.25); T0=[x.at(i[2]) if len(i)>2 else x.t0+.25*k for k,i in enumerate(I)]; dec=p.get("dec",0); q=Cut(p["cut"],p.get("w",460),edge=10,con=1.1) if p.get("cut") else None; [x.ev(t,"rise",0,-4,d=.5) for t in T0]
    def d(c,t,v,u):
        lay(c,f,-10*u,8*math.sin(t*.8)); q and put(c,q,760,1560+6*math.sin(t*2),-.06,1,sh=(18,26,.36))
        for k,(i,t0) in enumerate(zip(I,T0)):
            g=out(ramp(t,t0,t0+.7)); y=y0+k*st; a=ramp(t,t0-.05,t0+.12)
            if a<=0: continue
            hot=k==p.get("hot",0); s_=f"{p.get('pre','')}{float(i[1])*g:,.{dec}f}{p.get('suf','')}"; text(c,s_,1005,y-62,96,"big",x.hot if hot else x.ink,a,track=-.02,align=1); room=905-width(s_,96,"big",-.02); text(c,i[0],75,y-62,min(50,room/max(1e-6,width(i[0],1000,"semi",0))*1000),"semi",x.ink,a); xe=75+max(40,930*float(i[1])/mx)*g
            if xe-75>30: x.tape(c,[(X,y+4*math.sin(X*.008+t*2)) for X in np.arange(75.,xe,7.)],78,off=-t*60,t=t)
    return d
# ---------- split: panels that slide up, one claim each ----------
def split(x):
    p=x.p; Z=p["panels"]; n=len(Z); ys={2:[0,860],3:[0,640,1000]}[n]; O=[]
    for i,z in enumerate(Z):
        b_=PAL[z.get("bg",("lilac","mint","violet")[i])]; x.ink,x.hot=b_[2],b_[3]; P,bot,n0=x.rows(z["head"],top=276 if i==0 else ys[i]+58,limit=(560 if i==0 else ys[i]+(330 if n==2 else 240)),mx=230); q=Cut(z["cut"],z.get("w",360),edge=8,con=1.1) if z.get("cut") and (n==2 or i==n-1) else None; t0=min(w[6] for w in P); O.append((b_,field(b_[0],b_[1],24,40,low),P,q,t0,z)); i and x.ev(t0-.14,"rip",(-.2,.2)[i%2]); i and x.ev(t0,"hit",0,-2)
    x.H=[]
    def d(c,t,v,u):
        for i,(b_,f,P,q,t0,z) in enumerate(O):
            g=1. if i==0 else out(ramp(t,t0-.16,t0+.10))
            if g<=0: continue
            y=ys[i]+(H-ys[i])*(1-g); yn=(ys[i+1] if i+1<n else 1700); c.save(); c.rectangle(0,y,W,H-y); c.clip(); lay(c,f,8*math.sin(t),-6*u+(0 if i==0 else y*.0)); hb=max(w[2] for w in P); my=(hb+yn)/2+(y-ys[i])+(20 if i<n-1 else 40)
            x.tape(c,curve([(-120,my+110),(200,my+80),(560,my+104),(900,my+66),(1220,my+84)]),54,off=(-1)**i*t*170,t=t)
            if q: put(c,q,z.get("x",(800,280,800)[i])+30*u,my+6*math.sin(t*2+i),z.get("rot",-.05),1,sh=(16,22,.34))
            c.restore()
            if i: c.rectangle(0,y-7,W,9); c.set_source_rgb(*CREAM); c.fill()
            slam(c,t,[(a,b2,cc+(y-ys[i]),*r) for a,b2,cc,*r in P],b_[2])
    return d
# ---------- days: a tear-off calendar ----------
def days(x):
    p=x.p; G=p["pages"]; f=x.field(); t1=x.at(p["flip"]) if "flip" in p else x.t0+.6; dt=p.get("each",.115); X,Y=W/2,max(x.bot+90,880); tl=curve([(-120,Y+340),(60,Y+250),(190,Y+110),(260,Y+35),(820,Y+35),(900,Y-40),(1010,Y-80),(1220,Y-60)]); [x.ev(t1+dt*i,"flip",.3*(-1)**i) for i in range(len(G)-1)]
    def page(c,i): m,n_,w_=G[i]; c.rectangle(-310,0,620,700); c.set_source_rgb(*CREAM); c.fill(); c.rectangle(-310,0,620,150); c.set_source_rgb(*VERM); c.fill(); text(c,m,0,104,min(78,560/width(m,1000,"big",.02)*1000),"big",CREAM,1,track=.02,align=.5); text(c,str(n_),0,548,min(460,560/width(str(n_),1000,"big",-.05)*1000),"big",NIGHT,1,track=-.05,align=.5); text(c,w_,0,646,48,"semi",NIGHT,1,track=.08,align=.5)
    def d(c,t,v,u):
        lay(c,f,-12*u,8*math.sin(t*.9)); k=0 if t<t1 else min(len(G)-1,1+int((t-t1)/dt)); x.tape(c,tl,56,off=-t*(130+300*ramp(t,t1,t1+.3)),t=t); c.save(); c.translate(X,Y); c.rotate(-.03+.01*math.sin(t*1.8))
        for g in (18,12,6): c.rectangle(-310+g*.4,g,620,700); c.set_source_rgba(*mixc(CREAM,NIGHT,.10+.012*g),1); c.fill()
        page(c,k)
        for j in range(max(0,k-3),k):
            q=(t-t1-dt*j)/.55
            if 0<=q<1.3: c.save(); c.translate(620*q**1.5*(1 if j%2==0 else -.8),-120*q-60*math.sin(q*3)+760*q**2.6); c.rotate((.9 if j%2==0 else -.8)*q**1.3); c.transform(cairo.Matrix(1,.25*q,-.15*q,max(.12,1-.72*q),0,0)); c.rectangle(-302,12,620,700); c.set_source_rgba(.02,.02,.1,.25); c.fill(); page(c,j); c.restore()
        for g in (-190,-65,65,190): c.new_path(); c.arc(g,8,13,0,7); c.set_source_rgb(*mixc(x.base,NIGHT,.45)); c.fill()
        c.restore()
    return d
# ---------- map: real relief in our colours, countries that light up, a tape for the route ----------
STY=dict(violet=("#190A44","#5A34B4","#B9A2FF","#FF7FB0"),blue=("#1530B8","#86DDD6","#FFF5E1","#FF4B1F"),sea=("#06343F","#1F8F7E","#B6F5D4","#F6B42C"),red=("#8E1505","#F2A98F","#FFF5E1","#5B2BFF"))
MASK=lambda w,h: cairo.ImageSurface(cairo.FORMAT_A8,w,h)
def arr8(s,w,h): s.flush(); return np.frombuffer(s.get_data(),np.uint8).reshape(h,s.get_stride())[:,:w].astype(np.float32)/255
_R={}
def shapes(b):
    """Every country that touches the box, as rings in map units."""
    from shapely.geometry import box
    k=tuple(round(v,1) for v in b)
    if k not in _R:
        from shapely.affinity import translate
        bx=box(*b); _R[k]={}
        for n,g in countries().items():   # the world repeats every 360 degrees, so a view across the date line gets both sides
            q=[translate(g,d).intersection(bx) for d in (-360,0,360) if g.bounds[0]+d<b[2] and g.bounds[2]+d>b[0]]; q=[z for z in q if not z.is_empty]
            if q: _R[k][n]=rings(to_m((q[0] if len(q)==1 else unary_union([z.buffer(.03) for z in q]).buffer(-.03)).buffer(0)))
    return _R[k]
class Land:
    def __init__(s,bbox,S,style="violet",hl=(),dim=()):
        lon0,lat0,lon1,lat1=bbox; lat0,lat1=max(-78,lat0),min(80,lat1); s.S=S; s.x0=lon0; s.y1=merc(lat1); w,h=int((lon1-lon0)*S),int((s.y1-merc(lat0))*S); s.w,s.h=w,h; sea,lnd,brd,hot=[np.array(hx(q)[::-1],np.float32)*255 for q in STY[style]]
        lon=lon0+(np.arange(w)+.5)/S; lat=inv_merc(s.y1-(np.arange(h)+.5)/S); X=np.ascontiguousarray(np.broadcast_to(((lon+180)*30-.5).astype(np.float32),(h,w))); Y=np.ascontiguousarray(np.broadcast_to(((90-lat)*30-.5).astype(np.float32)[:,None],(h,w))); ox,oy=int(X.min())-4,max(0,int(Y.min())-4); ex,ey=int(X.max())+6,int(Y.max())+6
        cut_=lambda a,k: np.array(a[oy//k:ey//k+2])[:,np.arange(ox//k,ex//k+2)%a.shape[1]]; sh=cv2.remap(cut_(relief.SH,1),X-ox,Y-oy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); ss=cv2.remap(cut_(relief.SS,2),(X+.5)/2-.5-ox//2,(Y+.5)/2-.5-oy//2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        G=shapes((lon0,lat0,lon1,lat1)); cam=Cam(lon0,0,S,0,0); cam.y=s.y1; hl=[(q,None) if isinstance(q,str) else tuple(q) for q in hl]; bad=[n for n,_ in hl if n not in countries()]; hl=[q for q in hl if bad or q[0] in G]
        if bad: raise SystemExit(f"map: no country called {bad} in this view. In view: {sorted(G)}")
        def mask(names,stroke=0.):
            q=MASK(w,h); c=cairo.Context(q); c.new_path(); [relief.atlas_path(c,G[n],cam,w,h) for n in names]; c.set_source_rgba(1,1,1,1)
            if stroke: c.set_line_width(stroke); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
            else: c.fill()
            return arr8(q,w,h)[...,None]
        land_=mask(G); d=(np.tanh((sh-128)/98)*.60)[...,None]; z=sea*(1+.30*((ss-128)/110)[...,None])+0; coast=cv2.GaussianBlur(land_[...,0],(0,0),max(3.,S*.10))[...,None]; z=z*(1+.35*coast*(1-land_)); L_=lnd*(1+.62*d); o=z*(1-land_)+L_*land_
        if hl:
            names=[n for n,_ in hl]; m=mask(names); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); a_=math.radians(40); u=(xx*math.cos(a_)+yy*math.sin(a_))/15; v=(-xx*math.sin(a_)+yy*math.cos(a_))/15; dt=np.clip((np.hypot(u-np.floor(u)-.5,v-np.floor(v)-.5)*15-4.2)+.5,0,1)[...,None]; sm=cv2.GaussianBlur(m[...,0],(0,0),9)[...,None]; o=o*(1-.42*np.clip(sm-m,0,1))
            for cc in {q for _,q in hl}: k=mask([n for n,q in hl if q==cc]); H_=(hot if cc is None else np.array(COL[cc][::-1],np.float32)*255)*(.86+.14*dt)*(1+.45*d); o=o*(1-k)+H_*k
        b1=mask(G,2.2); o=o*(1-.55*b1)+brd*.55*b1
        if hl: b2=mask(names,6.); cr=np.array(CREAM[::-1],np.float32)*255; o=o*(1-b2)+cr*b2
        s.dim=np.clip(o,0,255).astype(np.uint8)
def boxof(keys,cy,m=.06):
    x0=min(k[0]-W/2/k[2] for k in keys); x1=max(k[0]+W/2/k[2] for k in keys); y0=min(merc(k[1])-(H-cy)/k[2] for k in keys); y1=max(merc(k[1])+cy/k[2] for k in keys); a,b_=(x1-x0)*m,(y1-y0)*m; return (x0-a,float(inv_merc(y0-b_)),x1+a,float(inv_merc(y1+b_)))
def holds(tx,cam): x0=cam.x-cam.cx/cam.s; y1=cam.y+cam.cy/cam.s; return x0>=tx.x0 and x0+W/cam.s<=tx.x0+tx.w/tx.S and y1<=tx.y1 and y1-H/cam.s>=tx.y1-tx.h/tx.S
def ruler(c,P,L,tx,w,t):
    """A piece of tape with its own words: centred once on a short stretch, repeated along a long one."""
    adv=lambda z: sum(width(ch,z*.60,"semi",0)+z*.60*.05 for ch in tx); w=min(w,w*(L*.80)/max(1.,adv(w))) if adv(w)>L*.80 else w; n=adv(w)
    if L>2.6*n: tape(c,P,w,txt=tx+"   ",off=-t*30,t=t)
    else: tape(c,P,w,txt=tx+" "*60,off=(L-n)/2,t=t)
def gate(c,x,y,ang,L=330):
    for dx,dy,sh in ((12,20,1),(0,0,0)):
        c.save(); c.translate(x+dx,y+dy); c.rotate(ang); c.rectangle(-46,-19,L+46,38)
        if sh: c.set_source_rgba(.03,.0,.10,.38); c.fill()
        else:
            c.set_source_rgb(*CREAM); c.fill_preserve(); c.save(); c.clip()
            for i in range(-1,10): c.move_to(i*62,-20); c.line_to(i*62+31,-20); c.line_to(i*62+13,20); c.line_to(i*62-18,20); c.close_path()
            c.set_source_rgb(*VERM); c.fill(); c.restore()
        c.restore()
    c.new_path(); c.arc(x,y,31,0,7); c.set_source_rgb(*CREAM); c.fill(); c.arc(x,y,21,0,7); c.set_source_rgb(*DEEP); c.fill()
def map_(x):
    p=x.p; V=[list(map(float,k)) for k in p["view"]]; cy=p.get("cy",1040); sty=p.get("style","violet"); hl=p.get("fill",[]); hl=[hl] if isinstance(hl,str) else hl; keys=V if len(V)>1 else [V[0],[V[0][0],V[0][1],V[0][2]*1.05]]; T_=[]; wide_=([[keys[0][0],keys[0][1],keys[0][2]*p.get("far",.40)],p.get("close_view") or [keys[-1][0],keys[-1][1],keys[-1][2]*1.71]] if x.k==0 and not p.get("calm") else [])
    if p.get("sat"):   # a NASA picture of the place, night or day: {"file","bbox":[lon0,lat0,lon1,lat1],"night":true}
        z=p["sat"]; im=cv2.imread(z["file"] if z["file"].startswith("/") else A+"sat/"+z["file"]); b_=z["bbox"]; R=im.shape[1]/(b_[2]-b_[0]); im=cv2.resize(im,(im.shape[1],int(round((b_[3]-b_[1])*R))),interpolation=cv2.INTER_AREA) if abs(im.shape[0]-(b_[3]-b_[1])*R)>2 else im
        if z.get("night",True): L_,_=land(b_[0],b_[3],R,im.shape[1],im.shape[0]); im=nightgrade(im,L=np.clip(L_,0,1).astype(np.float32))
        T_=[Pic(im,b_[0],b_[3],R,min(110.,max(k[2] for k in keys)))]
        if not all(holds(T_[0],(lambda q: (setattr(q,"cy",cy),q)[1])(Cam(*k))) for k in keys): x.bad("the satellite picture is smaller than the view. Zoom in, or fetch a bigger box")
    else:
        far_=lambda K,cap: (lambda b_: (b_,min(max(k[2] for k in K),math.sqrt(cap/((b_[2]-b_[0])*(merc(min(80,b_[3]))-merc(max(-78,b_[1]))))))))(boxof(K,cy)); lv=[far_(keys+wide_,15e6)]
        for K in ([keys] if wide_ else [])+([[wide_[1]]] if wide_ else [[k for k in keys if k[2]>max(q[2] for q in keys)*.55]]):
            z=far_(K,15e6); z[1]>lv[-1][1]*1.25 and lv.append(z)
        def build(h): return [Land(b_,S,sty,h) for b_,S in lv]
        T_=build(hl)
    th=p.get("then"); t2=x.at(th["say"]) if th else 1e9; T2=build(th["fill"]) if th else None; th and x.ev(t2,"hit",.1)
    d_=x.n; go=x.at(p["go"])-x.t0 if "go" in p else 0.; arr=(x.at(p["arrive"])-x.t0) if "arrive" in p else None
    K_=[(0,*keys[0])]+([(go,*keys[0])] if go>.05 else [])+[(go+((arr or d_+.05)-go)*(i+1)/(len(keys)-1),*k) for i,k in enumerate(keys[1:])]
    if arr: K_.append((d_+.1,keys[-1][0],keys[-1][1],keys[-1][2]*1.05))
    if x.k==0 and not p.get("calm"):
        a,b_=keys[0],keys[-1]; far=p.get("far",.40); q_=[x.at(z)-x.t0 for z in p.get("cuts",[])]; c2_=q_[-1] if q_ else max(1.5,min(2.2,.68*d_)); c1_=q_[0] if len(q_)>1 else max(.95,.58*c2_); cl=p.get("close_view") or [b_[0],b_[1],b_[2]*1.71]; K_=[(0,a[0],a[1],a[2]*far),(.44,*a),(c1_-.002,a[0],a[1],a[2]*1.05),(c1_,b_[0],b_[1],a[2]*1.62),(c2_-.002,b_[0],b_[1],a[2]*1.72),(c2_,cl[0],cl[1],cl[2]),(d_+.1,cl[0],cl[1],cl[2]*1.26)]; x.ev(x.t0+.02,"zoom"); [(x.ev(x.t0+q-.08,"whoosh",.2,-3),x.ev(x.t0+q+.02,"hit",0,-4+i)) for i,q in enumerate((c1_,c2_))]
    M=[]; 
    for m in p.get("marks",[]): t0=x.at(m.get("say",.3)); M.append((m,t0,sprite(m["look"],m.get("w",120),m.get("tag")) if m.get("look") not in (None,"label","burst") else None)); x.ev(t0,"hit" if m.get("look")=="burst" else "pop",.2,-3)
    Rt=p.get("route"); ga=p.get("gate"); 
    if Rt: r0=x.at(Rt.get("say",.2)); r1=x.at(Rt["to"]) if "to" in Rt else r0+1.; rs=sprite(Rt["ride"],Rt.get("rw",112)) if Rt.get("ride") else None; x.ev(r0,"whoosh",.3)
    if ga: g0=x.at(ga["say"]); x.ev(g0+.33,"gate",.25)
    if keys[0][2]*1.5<keys[-1][2]: x.ev(x.t0+go,"zoom")
    top=x.bot+110
    def d(c,t,v,u):
        cam=path_cam(K_,v,cy); Q_=T2 if t>=t2 else T_; tx=next((q for q in Q_[::-1] if holds(q,cam)),Q_[0]); flat(c,tx,cam)
        if t2<=t<t2+.16: c.set_source_rgba(*CREAM,.55*(1-(t-t2)/.16)); c.paint()
        shade(c,hx(STY[sty][0]) if not p.get("sat") else DEEP,x.bot+120)
        if Rt:
            C=curve([cam.pt(*q) for q in Rt["pts"]]); n=max(4,int(len(C)*ease(ramp(t,r0,r1))))
            if t>r0:
                
                if "text" in Rt: ruler(c,C[:n],len(C)*7.,Rt["text"],Rt.get("w",54),t)
                else: x.tape(c,C[:n],Rt.get("w",54),off=-t*150,t=t)
                if rs:
                    s=(t*150)%205; LL=n*7.
                    while s<LL-20: i=int(s/7); e=C[min(n-1,i+4)]-C[max(0,i-4)]; k=min(1,(LL-s)/90,s/60+.2); rs.put(c,C[i][0],C[i][1],math.atan2(e[1],e[0])*(1 if abs(math.atan2(e[1],e[0]))<1.6 else 0)*.6,max(.05,k)); s+=205
        for m,t0,sp in M:
            q=t-t0; X,Y=cam.pt(*m["at"])
            if q<0: continue
            if m.get("look")=="burst": burst(c,X,Y,q,m.get("r",40),VERM if sty!="red" else VIO,CREAM)
            elif sp: burst(c,X,Y,q,26,GOLDT,CREAM); sp.put(c,X,Y-34-26*math.sin(math.pi*min(1,q/.3)),-.05,back(min(1,q/.22),2.4))
            else: c.new_path(); c.arc(X,Y,13,0,7); c.set_source_rgba(*CREAM,ramp(q,0,.1)); c.fill(); c.arc(X,Y,7,0,7); c.set_source_rgba(*VERM,ramp(q,0,.1)); c.fill()
            m.get("name") and label(c,m["name"],X+m.get("dx",0),max(top,Y+m.get("dy",62)),m.get("size",34),DEEP,CREAM,ramp(q,.05,.22),align=m.get("align",.5))
        if ga:
            e=(t-g0)/.36; an=-1.25-(1.86*(1-(1-min(1,max(0,e)))**3)-(.20*math.exp(-(e-1)*2.0)*math.sin((e-1)*10) if e>1 else 0) if e>0 else 0)+.015*math.sin(t*3); X,Y=cam.pt(*ga["at"]); gate(c,X,Y,an,ga.get("len",330)); ga.get("text") and label(c,ga["text"],X-160,Y-56,36,CREAM,VERM,ramp(t,g0+.42,g0+.55),rot=.04)
    return d
KIND=dict(hero=hero,price=price,count=count,quote=quote_,paper=paper_,photo=photo,bars=bars,split=split,days=days,map=map_)
# ---------- the whole reel ----------
class Story:
    def __init__(s,f,only=None):
        s.J=json.load(open(f)); s.id=s.J["id"]; s.P=s.J["scenes"]; s.CK=Clock(s.id); s.T=s.CK.T; s.L=s.CK.L; s.total=s.CK.total; s.txt=s.J.get("tape","").strip()+"   THE GILDED TICKER   "; s.ev=[]; s.of=[]; n=0
        for p in s.P: m=len(says(p)); s.of.append(list(range(n,n+m))); n+=m
        if n!=len(s.L): raise SystemExit(f"the plan has {n} sentences and the recording has {len(s.L)}. Record it again")
        for p in s.P:
            if p["kind"] not in KIND: raise SystemExit(f"no scene kind called {p['kind']}. Kinds: {', '.join(KIND)}")
            if p.get("bg","violet") not in PAL: raise SystemExit(f"no colour called {p['bg']}. Colours: {', '.join(PAL)}")
        s.C=[Ctx(s,k) for k in range(len(s.P))]; s.D=[KIND[x.p["kind"]](x) if only is None or k in only else None for k,x in enumerate(s.C)]; s.open=shots(s.C[0]) if s.D and s.D[0] else None; g=s.J.get("sign",False); s.sign=None
        if g is not False and os.path.exists(A+"cut/logo.png"):   # the mark, stuck on near the end
            g=g if isinstance(g,dict) else {}; x=s.C[-1]; s.sign=(Cut("logo",g.get("w",196),edge=0,con=1.),g.get("x",884),g.get("y",x.bot+150),x.t0+min(1.1,.42*x.n)); x.ev(s.sign[3],"pop",.3)
    def draw(s,c,t):
        k=s.CK.scene(t); x=s.C[k]; v=t-x.t0
        if k==0 and s.open:
            c.save(); lens(c,t,s.open,jolts=x.jolts)
            if x.p["kind"]!="map": c.set_source_rgb(*x.base); c.paint()
            s.D[k](c,t,v,v/x.n); c.restore(); x.p["kind"]!="map" and band(c,x.base,x.bot-10,x.bot+130)
        else: s.D[k](c,t,v,v/x.n)
        x.over(c,t,v); s.sign and k==len(s.P)-1 and t>s.sign[3] and put(c,s.sign[0],s.sign[1],s.sign[2],.10+.02*math.sin(t*2.2),back(min(1,(t-s.sign[3])/.24),2.2),1,sh=(10,16,.40)); q=x.t1-t; nx=s.P[(k+1)%len(s.P)]; col=PAL[nx.get("bg","violet")][0] if nx["kind"]!="map" else hx(STY[nx.get("style","violet")][0])
        if k+1<len(s.P): (q<.17 and x.p.get("wipe",k>0)) and dotwipe(c,1-q/.17,col,.9 if k%2 else -.9)
        elif q<.28: dotwipe(c,1-(q-.02)/.26,col,-.9)
        finish(c)
def cover(St,out_):
    """The picture on the grid: the opening object, with a shorter headline. Everything sits inside the 3:4 crop."""
    z=St.J["cover"]; k=z.get("scene",0); x=St.C[k]; s=cairo.ImageSurface(cairo.FORMAT_RGB24,1080,1920); c=cairo.Context(s); x.words=[(w,0) for w,_ in x.words]; x.p={**x.p,**z.get("set",{}),"kind":"hero"}; x.bg=x.p.get("bg","violet"); x.base,x.dot,x.ink,x.hot=PAL[x.bg]; x.p.pop("heads",None); x.p.pop("strips",None); x.p.pop("labels",None); x.p.pop("hit",None); L=[]
    for r in z["head"]: L.append([(tk.rstrip("*").replace("_"," ").replace("'","’"),0)+((x.hot,) if tk.endswith("*") else ()) for tk in r.split()])
    f=1.
    while 1:
        P=block([{"w":o,"width":920*f,"gap":32,"mx":420*f} for o in L],920*f,top=330); x.bot=max(q[2] for q in P)
        if x.bot<=880: break
        f*=.95
    x.H=[]; x.t0,x.k=0.,0; d=hero(x); d(c,1.0,1.0,.3); slam(c,9,P,x.ink); finish(c); s.flush(); im=np.frombuffer(s.get_data(),np.uint8).reshape(1920,s.get_stride()//4,4)[:,:1080,:3].copy(); cv2.imwrite(out_,im,[1,92]); return im
