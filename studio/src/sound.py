"""Music and effects for any story. The band follows the scenes; every thing that lands on screen makes its own sound."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import sys,json,zlib
import numpy as np
PROG=dict(tape=["F","Dm","Bb","C"],dispatch=["Dm","Bb","Gm","A"],plate=["F","C","Dm","Bb"])
PAT=dict(tape=(0,None,2,4,None,2,3,None,5,None,4,2,None,3,None,1),dispatch=(0,2,4,2,None,3,1,None,0,2,5,None,4,3,None,1),plate=(0,None,None,2,4,None,3,None,2,None,None,4,5,None,3,None))
def sound(f):
    from story import Story; import mixdown as X; from groove import whoosh,rip,flip,shutter,pop,drop,beat,bass,riff,stab,SC_,note,hit,pad
    St=Story(f); Q=X.Cue(St.id); M,a=Q.M,Q.S; n=len(a)-1; ser=St.J["series"]; r=np.random.default_rng(zlib.crc32(St.id.encode())); at=lambda x,t,db,pan=0,send=-14: M.add(x,0,db,pan,send,t=max(0,t)); prog=PROG[ser]; sh=int(r.integers(0,4))*4; pat=PAT[ser][sh:]+PAT[ser][:sh]; ins=("mar","mar","pno")[int(r.integers(0,3))]; EV=sorted(St.ev,key=lambda e:e["t"]); quiet={e["scene"] for e in EV if e["e"]=="still"}-{0}; ci=0; was=False
    for k in range(n):
        b0,b1=a[k],a[k+1]; ch=prog[ci%4]
        if k in quiet:
            hit(M,b0,"bds",-9,0,-8); pad(M,b0,b1,ch,.34,("cbsS","celS"),-16); ci+=1
            for b in range(b0,b1): hit(M,b,"rim",-21 if b%2 else -24,.3 if b%2 else -.3,-8,cut=.2); hit(M,b+.5,"shk",-30,.4,-14,cut=.1)
            at(whoosh(.8,300,3000,pk=.9),b1*X.BEAT-.76,-16); was=True; continue
        if was: at(drop(f0=100),b0*X.BEAT,-12,0,-30); stab(M,b0,ch,0)
        was=False; beat(M,b0,b1,.6 if k==0 else (0 if k<n-1 else .3),cong=(k%2==0) or k==n-1); c0=b0
        while c0<b1:
            ch="C" if (k==n-1 and c0+4>=b1 and ser!="dispatch") else ("A" if k==n-1 and c0+4>=b1 else prog[ci%4]); c1=min(b1,c0+4); bass(M,c0,c1,ch,0,busy=k%3!=1); riff(M,c0,c1,ch,-1. if k==0 else -2.6,pat,ins); (k>=n//2 or k==n-1) and pad(M,c0,c1,ch,.38,("celS","vlaS")+(("vlnS",) if k==n-1 else ()),-19); ci+=1; c0=c1
    BZ=X.BEAT; at(whoosh(1.0,240,4200,pk=.9),a[-1]*BZ-.98,-15); hit(M,a[-1]-1,"srol",-27,0,-10,cut=.6); S=SC_["Dm" if ser!="tape" else "F"]
    for e in EV:
        t,p,lv,w=e["t"],e["pan"],e["lv"],e["e"]
        if w=="drop": at(drop(),t,-11,0,-30); hit(M,0,"crash",-22,.15,-6,t=t); stab(M,a[e["scene"]],prog[0],1.)
        elif w=="whoosh": at(whoosh(.45,500,3000),t-.26,-16+lv,p)
        elif w=="zoom": at(whoosh(.75,300,3400,pk=.7),t-.1,-13+lv,p)
        elif w=="hit": at(pop(f=290),t,-15+lv); hit(M,0,"bdm",-10+lv,0,-10,t=t); hit(M,0,"tum",-12+lv,.2,-10,t=t)
        elif w=="pop": at(pop(f=350),t,-14+lv,p); hit(M,0,"con",-13+lv,p,-12,t=t)
        elif w=="rip": at(rip(.22),t-.02,-20+lv,p); at(whoosh(.34,500,2600),t-.16,-17+lv,p)
        elif w=="shutter": at(whoosh(.40,500,2600),t-.05,-18,p); at(shutter(),t+.22,-13,p)
        elif w=="flip": at(flip(),t,-12,p)
        elif w=="flips": [at(flip(),t+.075*i+.02*(i%3),-17-.35*i,.7*np.sin(i*2.3)) for i in range(e.get("n",10))]
        elif w=="pops": [at(pop(f=360+13*i),t+e["d"]*(i/35)**1.2,-21.5+2*i/35,.6*np.sin(i*1.7)) for i in range(36)]
        elif w=="gone": at(whoosh(1.05,3600,260,pk=.22),t-.10,-11); at(drop(f0=92),t,-11,0,-30); [at(flip(),t+.03+.045*i,-15-.4*i,.8-.1*i) for i in range(14)]
        elif w=="rise": d=max(.4,min(1.4,e.get("d",.8))); at(whoosh(d+.2,500,3600,pk=.8),t-.05,-18+lv); [at(note("mar",S[i%6]+(12 if i>5 else 0),.5,.35),t+d*i/9,-13+lv,-.3+.06*i,-8) for i in range(9)]
        elif w=="fall": d=max(.4,min(1.4,e.get("d",.8))); at(whoosh(.95,4200,280,pk=.18),t-.06,-13+lv); [at(note("mar",S[::-1][i%6]+(12 if i<6 else 0),.56,.4),t+d*i/11,-11+lv,.5-.08*i,-8) for i in range(12)]
        elif w=="stamp": hit(M,0,"bdm",-6,0,-9,t=t); hit(M,0,"tum",-8,.1,-9,t=t); hit(M,0,"brake",-20,.1,-9,t=t); hit(M,0,"rim",-13,.1,-9,t=t)
        elif w=="gate": at(whoosh(.36,500,2600),t-.36,-16,p); hit(M,0,"brake",-19,p,-9,t=t); hit(M,0,"tum",-10,p,-10,t=t); hit(M,0,"rim",-16,p,-9,t=t+.14)
        elif w=="tock": i=[z["t"] for z in EV if z["e"]=="tock" and z["scene"]==e["scene"]].index(t); m=(74,72,69,65)[i%4]; at(note("pno",m,.50,1.8),t,-11.5,.1,-5); at(note("pno",m-12,.42,1.8),t,-14.5,-.1,-5); hit(M,0,"bdm",-12,0,-10,t=t)
    Q.finish(level=-10.,duck=8.)
if __name__=="__main__": sound(sys.argv[1])
