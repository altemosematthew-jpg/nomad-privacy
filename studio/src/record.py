"""Record a script line by line with the directed narrator. Several readings of every line; the judges pick."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import sys,json,time
from stage import *
from judge import score
from ears import measure
from scipy.signal import resample_poly
H=V["af_heart"]; NEW=cross(NARR,.4*NARR+.6*H); BASE=110.
def plain(t): return [w for w in re.sub(r"[*~|“”\"]","",t).replace("-"," ").replace("…"," ").split() if any(c.isalnum() for c in w)]
def spread(T_):
    """Hyphenated words are one unit to the model and two on screen."""
    o=[]
    for w,a,b in T_:
        q=[x for x in re.sub(r"[“”\"…]","",w).split("-") if x]; n=len(q)
        if n==1: o.append([q[0],a]); continue
        L=[len(x) for x in q]; s=0
        for x,l in zip(q,L): o.append([x,a+(b-a)*s/sum(L)]); s+=l
    return o
def takes(tx,voice=NEW,base=BASE,rows=(None,55,95,150,220),speed=1.06,**k):
    C=[]
    for i,r in enumerate(rows):
        a,T_=perform(tx,voice=voice,base=base,speed=speed*(1.+.02*(i%2)),row=r,**{**dict(wide=1.5,lift=3.8,fall=4.6,first=1.,energy=.6),**k}); C.append((r,a,T_))
    return C
def best(tx,key=(),**k):
    C=takes(tx,**k); q=score([c[1] for c in C],SR); W=plain(tx); K_={re.sub(r"[^\w']","",w).lower() for w in tx.split() if "*" in w}; K_={x for y in K_ for x in y.split("-")}; R=[]
    for (r,a,T_),s in zip(C,q): m=measure(a,SR,W,K_ or set(key)); h,n=map(int,m["ok"].split("/")); R.append((1.6*s+.8*m["nat"]+.05*min(m["rng"],20)-9*(n-h)/n,r,s,m,a,T_))
    R.sort(key=lambda x:-x[0]); return R[0]
