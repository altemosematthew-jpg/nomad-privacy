"""The director. The voice model's own reading comes back as timing, melody and energy; each is shaped before the sound is made."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import sys,re,math
import numpy as np,onnxruntime as ort
import front
_o=ort.SessionOptions(); _o.intra_op_num_threads=int(os.environ.get("VOICE_THREADS","2"))
_S={k:ort.InferenceSession(f"{ROOT}models/split/{k}.onnx",_o,providers=["CPUExecutionProvider"]) for k in "abc"}
import json; VOC=json.load(open(ROOT+"assets/data/sounds.json")); _v=np.load(ROOT+"models/voices-v1.0.bin"); V={n:np.asarray(_v[n]) for n in ("am_puck","am_michael","af_heart")}
def mix(**w): return sum(V[n]*x for n,x in w.items())/sum(w.values())
def cross(tone,manner): o=np.array(tone,copy=True); o[...,128:]=np.asarray(manner)[...,128:]; return o
NARR=mix(am_puck=.85,am_michael=.15); SR=24000; VOW=set("AIOQWYaeiouæɑɒɔəɚɛɜɪʊʌɐᵻᵊ")
FUNC=set("a an the of to in on at and or for it its it's is was were be as by that this he she they his their from with had has have but then so".split())
def read(text):
    """Text with marks -> phonemes, and for every written word where its sounds sit. *word* is the word that matters, **word** more so, | is a held beat, ~word~ is said slower."""
    marks=[]; clean=[]
    for w in text.split():
        lv=2 if re.search(r"\*\*.+\*\*",w) else (1 if re.search(r"\*.+\*",w) else 0); slow=bool(re.search(r"~.+~",w)); q=w.replace("*","").replace("~","")
        if q=="|": marks[-1]["beat"]=marks[-1].get("beat",0)+1; continue
        marks.append(dict(w=q,lv=lv,slow=slow)); clean.append(q)
    tx=" ".join(clean); src=tx
    for w,p in sorted(front.WORDS.items(),key=lambda x:-len(x[0])): src=re.sub(rf"(?<![\w\[/]){re.escape(w)}(?![\w\]'])",f"[{w}](/{p}/)",src)
    if any(m["lv"] for m in marks):
        out=[]; 
        for tok,m in zip(src.split(" "),marks):
            if m["lv"] and not tok.startswith("["): g=re.match(r"^([\"“'(]*)([\w'’\-]+)(.*)$",tok); tok=f"{g[1]}[{g[2]}](+1){g[3]}" if g else tok
            out.append(tok)
        src=" ".join(out)
    p,tk=front._g(src); pos=0; units=[]
    for t in tk: ph=t.phonemes or ""; units.append((t.text,pos,pos+len(ph))); pos+=len(ph)+len(t.whitespace or "")
    # group spoken units back into written words
    W=[]; j=0
    for m in marks:
        need=re.sub(r"[^\w]","",m["w"]).lower(); got=""; a=None; b=None
        while j<len(units) and len(got)<len(need):
            x=re.sub(r"[^\w]","",units[j][0]).lower()
            if x: a=units[j][1] if a is None else a; b=units[j][2]; got+=x
            j+=1
        W.append({**m,"a":a,"b":b})
    return p,W
def still(a,G,sr=SR):
    """Fade out whatever sounds between the end of one word and the start of the next, leaving the word endings and the first consonant alone."""
    a=a.copy(); e=np.sqrt(np.convolve(a**2,np.ones(240)/240,"same")); p=np.percentile(e,98)
    for g0,g1 in G:
        if g1-g0<int(.10*sr): continue
        lo=max(0,g0-int(.03*sr)); mid=(g0+g1)//2; s0=lo+int(np.argmin(e[lo:mid])); hi=min(len(a),g1+int(.01*sr)); r=e[mid:hi]; k=np.where(r<max(r.min()*1.6,p*10**(-30/20)))[0]; s1=mid+int(k[-1]) if len(k) else mid
        if s1-s0<int(.06*sr): continue
        f=int(.022*sr); g=np.ones(len(a),np.float32); g[s0:s1]=.0; g[max(0,s0-f):s0]=np.linspace(1,0,s0-max(0,s0-f)); m=min(len(a),s1+int(.006*sr)); g[s1:m]=np.linspace(0,1,m-s1); a*=g
    return a
def perform(text,voice=NARR,speed=1.04,row=None,wide=1.25,lift=3.0,fall=3.5,first=.8,energy=.5,pause=1.,keep=1.,floor=66.,ceil=250.,sway=0.,seed=0,base=None,debug=False,hush=True,dry=False):
    p,W=read(text); ids=[]; at=[]
    for i,ch in enumerate(p):
        if ch in VOC: at.append(i); ids.append(VOC[ch])
    n=len(ids); T=np.array([[0,*ids,0]],np.int64); st=np.asarray(voice)[min(n,509) if row is None else row].astype(np.float32).reshape(1,256); inv={c:k+1 for k,c in enumerate(at)}
    _,raw=_S["a"].run(None,{"tokens":T,"style":st,"speed":np.array([speed],np.float32)}); raw=raw[0].astype(float); ch=["^",*[p[i] for i in at],"$"]
    # ---- timing ----
    for w in W:
        if w["a"] is None: continue
        s=[inv[i] for i in range(w["a"],w["b"]) if i in inv]; w["t"]=s; k=next((q for q in s if ch[q]=="ˈ"),None); vs=[q for q in s if ch[q] in VOW]; w["v"]=next((q for q in vs if k is None or q>k),vs[0] if vs else (s[0] if s else None)); w["fn"]=re.sub(r"[^\w']","",w["w"]).lower() in FUNC
        if w["lv"]: 
            for q in s: raw[q]*=1.05+.05*w["lv"]
            raw[w["v"]]*=1.12+.10*w["lv"]
        elif w["fn"]: 
            for q in s: raw[q]*=.95
        if w["slow"]:
            for q in s: raw[q]*=1.16
    ends=[]; gaps=[]   # sentence ends as word numbers; held pauses as sound numbers
    for i,w in enumerate(W):
        e=re.sub(r"[\"”’')]+$","",w["w"]); last=i==len(W)-1; w["end"]=last or bool(re.search(r"[.!?]$",e)) ; w["cm"]=bool(re.search(r"[,:;…—-]$",e))
        if w["end"]: ends.append(i)
        if w.get("t") is None: continue
        q=w["t"][-1]+1; tgt=None
        if w["end"] and not last: tgt=15.*pause
        elif e.endswith("…"): tgt=13.*pause
        elif e.endswith((":","—")): tgt=9.*pause
        elif e.endswith((",",";")): tgt=5.5*pause
        if w.get("beat"): tgt=(tgt or 0)+9.*w["beat"]*pause
        if tgt is not None:   # punctuation and the space after it share the silence
            z=[k for k in range(q,min(q+3,len(raw)-1)) if ch[k] in " ,.:;…—!?\"“”"]; 
            if z: raw[z]=np.maximum(1.,raw[z]*0+tgt/len(z)); gaps.append((z[0],z[-1]+1))
    c=np.concatenate([[0],np.cumsum(raw)]); d=np.maximum(1,np.diff(np.round(c))).astype(np.int64)   # rounding is carried forward, so the rhythm stays true
    f0,N,asr=_S["b"].run(None,{"tokens":T,"style":st,"/encoder/Cast_output_0":d[None]}); f=f0[0].astype(float); N=N[0].astype(float); C=np.concatenate([[0],np.cumsum(d)])*2; m=len(f); tt=np.arange(m)
    # ---- melody ----
    v=f>50; med=float(np.exp(np.median(np.log(f[v])))); s=np.interp(tt,tt[v],12*np.log2(f[v]/med)); g=np.exp(-.5*(np.arange(-9,10)/3.2)**2); g/=g.sum(); sm=np.convolve(np.pad(s,9,"edge"),g,"valid"); mic=(s-sm)*keep; mid=np.median(sm[v]); up=np.where(sm>mid,wide,1+(wide-1)*.55); new=mid+(sm-mid)*up; add=np.zeros(m); eg=np.zeros(m); b0=0
    def bump(ctr,a,l,r): x=(tt-ctr).astype(float); return a*np.exp(-.5*(x/np.where(x<0,l,r))**2)
    for e in ends:
        S=[w for w in W[b0:e+1] if w.get("t")]; b0=e+1
        if not S: continue
        t0,t1=C[S[0]["t"][0]],C[S[-1]["t"][-1]+1]; foc=[w for w in S if w["lv"]]; fi=next((w for w in S if not w["fn"]),S[0]); add+=bump((C[fi["v"]]+C[fi["v"]+1])/2,first,7,16)
        for w in foc:
            ctr=(C[w["v"]]*.45+C[w["v"]+1]*.55); add+=bump(ctr,lift*(.75+.35*w["lv"]),6.5,9.); eg+=bump(ctr,energy*(.6+.4*w["lv"]),6,9); z=(tt>C[w["t"][-1]+1])&(tt<min(t1,C[w["t"][-1]+1]+34)); nxt=[x for x in foc if x is not w and C[x["v"]]>ctr]; 
            if z.any(): add[z]-=.9*np.minimum(1,(tt[z]-C[w["t"][-1]+1])/8)*(0 if nxt and C[nxt[0]["v"]]-ctr<30 else 1)
        L=S[-1]; q=re.sub(r"[\"”’')]+$","",L["w"]); a=C[L["v"]]+(C[L["v"]+1]-C[L["v"]])*.45; z=(tt>=a)&(tt<=t1+4); depth=fall if not q.endswith("?") else -fall
        if z.any(): x=np.clip((tt[z]-a)/max(6,t1-a),0,1); add[z]-=depth*x**1.15
        if sway: r=np.random.default_rng(seed+e); add[(tt>=t0)&(tt<=t1)]+=sway*r.normal()
    new=new+add+mic; h=np.clip((base or med)*2**(new/12),floor,ceil); f2=np.where(v,h,f); N2=np.where(v,N+eg,N); lo=np.percentile(N,2)
    if hush:
        for p0,p1 in gaps:
            q0,q1=C[p0]+3,C[p1]-7
            if q1-q0>4: f2[q0:q1]=0.; N2[q0:q1]=lo
    if dry: return float(np.median(h[v]))
    a=_S["c"].run(None,{"/encoder/MatMul_1_output_0":asr,"/encoder/Reshape_output_0":f2[None].astype(np.float32),"/encoder/Reshape_1_output_0":N2[None].astype(np.float32),"style":st})[0].ravel().astype(np.float32)
    if hush: a=still(a,[(C[p0]*300,C[p1]*300) for p0,p1 in gaps])
    T_=[(w["w"],float(C[w["t"][0]]*300/SR),float(C[w["t"][-1]+1]*300/SR)) if w.get("t") else (w["w"],None,None) for w in W]
    return (a,T_,f,f2,N,N2,d) if debug else (a,T_)
