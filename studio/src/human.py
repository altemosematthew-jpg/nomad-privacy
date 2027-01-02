"""The narrator, read the way people talk: a whole thought in one take, not line by line.
Pocket TTS (Kyutai, model CC BY 4.0) reads each scene several times in the page's own narrator voice (assets/voice/narrator.wav, made from
Kokoro's Michael, so no real person is copied). Every take is checked by the listener and the judge, the best one is kept, and the exact
time of every word is found by lining the take up with a timed guide reading."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import re,json,time,math,pickle
import numpy as np
SR=24000; P=ROOT+"models/pocket/"; _t=None
def engine():
    global _t
    if _t is None:
        import sherpa_onnx as s,soundfile as sf
        m=s.OfflineTtsPocketModelConfig(lm_flow=P+"lm_flow.onnx",lm_main=P+"lm_main.onnx",encoder=P+"encoder.onnx",decoder=P+"decoder.onnx",text_conditioner=P+"text_conditioner.onnx",vocab_json=P+"vocab.json",token_scores_json=P+"token_scores.json")
        t=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(pocket=m,num_threads=int(os.environ.get("VOICE_THREADS","2")),provider="cpu"))); x,sr=sf.read(ROOT+"assets/voice/narrator.wav",dtype="float32"); _t=(t,s,x[:int(14*sr)],sr)
    return _t
def speak(text,seed,temp=.7,steps=5):
    t,s,rx,rs=engine(); g=s.GenerationConfig(); g.num_steps=steps; g.reference_audio=rx; g.reference_sample_rate=rs; g.extra["seed"]=int(seed); g.extra["temperature"]=float(temp); g.extra["max_reference_audio_len"]=14
    a=t.generate(text,g); return np.asarray(a.samples,np.float32)
def spoken(line,spell={}):
    """What the voice model reads: no marks, plain punctuation, and a name written the way it sounds."""
    x=re.sub(r"[*~|“”\"]","",line).replace("…","...").replace("’","'"); x=re.sub(r"\s*\.\.\.\s*","... ",x).strip()
    for a,b in spell.items(): x=re.sub(rf"(?<!\w){re.escape(a)}(?!\w)",b,x)
    return re.sub(r"\s+"," ",x)
# ---------- where every word sits ----------
def feats(x):
    """A picture of the sound, 100 a second: how loud each band is, and how it is changing."""
    n=600; h=240; x=np.concatenate([np.zeros(300,np.float32),x,np.zeros(600,np.float32)]); x=np.append(x[0],x[1:]-.97*x[:-1]); m=1+(len(x)-n)//h; F=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x,n)[::h][:m]*np.hanning(n),1024))**2
    mel=lambda f: 2595*np.log10(1+f/700); e=700*(10**(np.linspace(mel(80),mel(7600),29)/2595)-1); fr=np.arange(513)*SR/1024; B=np.maximum(0,np.minimum((fr-e[:-2,None])/(e[1:-1,None]-e[:-2,None]),(e[2:,None]-fr)/(e[2:,None]-e[1:-1,None])))
    L=np.log(F@B.T+1e-6); k=np.arange(27); D=np.cos(np.pi*np.outer(np.arange(1,14),(k+.5)/27)); C=L@D.T; en=np.log(F.sum(1)+1e-6)[:,None]; C=(C-C.mean(0))/(C.std(0)+1e-6); en=(en-en.mean())/(en.std()+1e-6); C=np.concatenate([C,2.2*en],1); d=np.gradient(C,axis=0); return np.concatenate([C,1.5*d],1)
def warp(a,b):
    """Dynamic time warping: for each moment of a, the matching moment of b."""
    A,B=feats(a),feats(b); n,m=len(A),len(B); D=np.sqrt(np.maximum(0,(A**2).sum(1)[:,None]+(B**2).sum(1)[None]-2*A@B.T)); G=np.full((n+1,m+1),np.inf); G[0,0]=0; T=np.zeros((n+1,m+1),np.int8)
    for s in range(2,n+m+1):   # one diagonal at a time
        i=np.arange(max(1,s-m),min(n,s-1)+1); j=s-i; c=np.stack([G[i-1,j-1],G[i-1,j]+.35,G[i,j-1]+.35]); k=c.argmin(0); G[i,j]=c[k,np.arange(len(i))]+D[i-1,j-1]; T[i,j]=k
    i,j=n,m; o=np.zeros(n); 
    while i>0 and j>0:
        o[i-1]=j-1; k=T[i,j]; i,j=(i-1,j-1) if k==0 else ((i-1,j) if k==1 else (i,j-1))
    return o/100.,float(G[n,m]/(n+m))
def guide(lines):
    """The same lines from the timed voice, so the start of every word is known."""
    from stage import perform; import stage
    v=stage._v["am_michael"] if "am_michael" in stage._v.files else stage.NARR; X=[]; W=[]; t=0.
    for l in lines:
        a,T=perform(l,voice=np.asarray(v),speed=1.02,wide=1.,lift=1.,fall=1.5,first=.2,energy=.2); a=np.concatenate([a,np.zeros(int(.22*SR),np.float32)]); W.append([(w,None if s is None else t+s,None if e is None else t+e) for w,s,e in T]); X.append(a); t+=len(a)/SR
    return np.concatenate(X),W
def place(x,G):
    """Word times in the take, and where to cut between lines."""
    gx,W=G; m,cost=warp(gx,x); q=lambda s: float(m[min(len(m)-1,max(0,int(round(s*100))))]); O=[[(w,None if s is None else q(s),None if e is None else q(e)) for w,s,e in L] for L in W]; return O,cost
def cuts(x,O):
    e=np.sqrt(np.convolve(x**2,np.ones(480)/480,"same")); th=.02*np.percentile(e,98); z=np.where(e>th)[0]; B=[max(0,z[0]-int(.012*SR))]
    for a,b in zip(O,O[1:]):   # the quietest moment between two lines
        t0=max(s for _,s,_e in a if s is not None); t1=next(s for _,s,_e in b if s is not None); i,j=int(max(0,t0*SR)),int(max(t0*SR+400,(t1+.06)*SR)); B.append(i+int(np.argmin(e[i:min(j,len(e)-1)])))
    return B+[min(len(x),z[-1]+int(.09*SR))]
# ---------- one thought ----------
def tighten(x,keep=.13):
    """Shortens the silences inside a line, so a hook of two sentences lands as one breath."""
    e=np.sqrt(np.convolve(x**2,np.ones(240)/240,"same")); q=e<.035*np.percentile(e,98); o=[]; i=0; n=len(x); K=int(keep*SR)
    while i<n:
        j=i
        while j<n and q[j]==q[i]: j+=1
        if q[i] and j-i>K and i>0 and j<n: h=K//2; a=x[i:i+h].copy(); b=x[j-h:j].copy(); a[-120:]*=np.linspace(1,0,120); b[:120]*=np.linspace(0,1,120); o+=[a,b]
        else: o.append(x[i:j])
        i=j
    return np.concatenate(o).astype(np.float32)
def judge_take(x,wd,marks,G):
    from judge import score; from ears import measure,hear; from narrate import wl,off
    m=measure(x,SR,wd.split()); h,k=map(int,m["ok"].split("/")); hd=hear(x,SR); ex=max(0,len(wl(hd))-len(wl(wd))); s=float(score([x],SR)[0]); O,cost=place(x,G); T=[z for L in O for z in L]; st=0.
    import parselmouth; f=parselmouth.Sound(np.asarray(x,np.float64),SR).to_pitch_ac(time_step=.01,pitch_floor=60,pitch_ceiling=350,voicing_threshold=.5,octave_jump_cost=.55).selected_array["frequency"]; v=f>0; md=np.median(f[v]) if v.any() else 100.; e=np.sqrt(np.convolve(x**2,np.ones(720)/720,"same")); eb=np.sqrt((e**2).mean())+1e-9; n=0
    for (w,a,b),lv in zip(T,marks):   # do the words that matter stand out?
        if lv and a is not None and b>a:
            i,j=int(a*100),max(int(a*100)+3,int(b*100)); z=f[i:j]; z=z[z>0]; p=12*np.log2(np.percentile(z,90)/md) if len(z) else 0.; r=20*np.log10(e[int(a*SR):max(int(a*SR)+10,int(b*SR))].max()/eb+1e-6); st+=lv*(min(p,8)/8+min(r,9)/9); n+=lv
    st=st/n if n else .5; secs=len(x)/SR; nat=4.*s; pace=k/max(.5,secs)
    return dict(v=nat+.07*min(m["rng"],14)-12*(k-h)/k-1.1*ex-1.5*len(off(wd,hd))+1.2*st-1.2*max(0,3.15-pace)-.8*max(0,pace-3.8)-2.2*max(0,cost-1.9),natural=s,rng=m["rng"],pitch=md,heard=hd,ok=m["ok"],secs=secs,O=O,cost=cost,stress=st,pace=pace)
def thought(lines,X,seeds,squeeze=None,tempo=.92):
    """Picks the best of several takes of one scene and returns one recording per line, cut from it."""
    from stage import read; from record import spread,plain
    from ears import hear
    G=guide(lines); marks=[w["lv"] for l in lines for w in read(l)[1]]; wd=" ".join(w for l in lines for w in plain(l)); R=[]
    for x,sd in zip(X,seeds):
        if len(x)<SR*.4: continue
        # the opening line has to fit three seconds; every other line just loses its longest pauses and runs a touch quicker, at the same pitch
        x=tighten(x,.13 if squeeze else .24); k=max(.80,min(1.,squeeze/(len(x)/SR-.12))) if squeeze else tempo
        if k<.995:
            import parselmouth; from parselmouth.praat import call; x=np.asarray(call(parselmouth.Sound(np.asarray(x,np.float64),SR),"Lengthen (overlap-add)",70,320,k).values[0],np.float32)
        r=judge_take(x,wd,marks,G); r["x"]=x; r["seed"]=sd; R.append(r)
    R.sort(key=lambda r:-r["v"]); b=R[0]; B=cuts(b["x"],b["O"]); out=[]
    for i,(l,L) in enumerate(zip(lines,b["O"])):
        a0,a1=B[i],B[i+1]; y=b["x"][a0:a1].copy(); f=int(.006*SR); y[:f]*=np.linspace(0,1,f); f=min(len(y)//3,int(.05*SR)); y[-f:]*=np.linspace(1,0,f)**.7; T=[]; last=0.
        for w,s,e in L: s=last if s is None else s; e=s+.15 if e is None else e; T.append((w,s,e)); last=e
        out.append(dict(text=" ".join(plain(l)),x=y,words=[[q,max(-.02,p-a0/SR)] for q,p in spread(T)],row=b["seed"],pitch=b["pitch"],natural=b["natural"],rng=b["rng"],heard=b["heard"] if len(lines)==1 else hear(y,SR),secs=len(y)/SR))
    return out,b,[(round(r["v"],2),round(r["natural"],2),r["ok"],round(r["pace"],2)) for r in R[:4]]
def _say(a):
    i,tx,seeds=a; return i,[speak(tx,sd,temp=(.62,.72,.8)[q%3]) for q,sd in enumerate(seeds)]
def takes(J,only=None,n=7,say=print):
    """All lines of a plan, in order. Lines of one scene are read together. Two helpers only speak; the listening and judging happens here, so memory stays small."""
    says=lambda p: [p["say"]] if isinstance(p["say"],str) else p["say"]; F=ROOT+f"work/takes/{J['id']}.pkl"; S=[]
    for p in J["scenes"]: S[-1].extend(says(p)) if p.get("join") and S else S.append(list(says(p)))   # "join": true reads a scene in one breath with the one before it
    N=sum(map(len,S)); O=pickle.load(open(F,"rb")) if only and os.path.exists(F) else [None]*N; first=[sum(map(len,S[:i])) for i in range(len(S))]; P_=lambda t: [w for w in re.sub(r"[*~|“”\"]","",t).replace("-"," ").replace("…"," ").split() if any(c.isalnum() for c in w)]
    old={z["text"]:z for z in O if z}; O=[old.get(" ".join(P_(l))) for q in S for l in q]   # what was recorded before is found by its words, so scenes can move
    todo=[i for i in range(len(S)) if not only or any(first[i]+j in only or not O[first[i]+j] or O[first[i]+j]["text"]!=" ".join(P_(l)) for j,l in enumerate(S[i]))]; base=int(J.get("take",1))*1000+(int(time.time())%997 if only else 0); sd=lambda i: [base+41*i+k for k in range(n+(5 if i==0 else 0))]
    os.environ["VOICE_THREADS"]="1"; from multiprocessing import get_context
    with get_context("spawn").Pool(min(2,len(todo) or 1)) as pool:
        it=pool.imap(_say,[(i," ".join(spoken(l,J.get("spell",{})) for l in S[i]),sd(i)) for i in todo]); import front; front.WORDS.update(J.get("sounds",{})); from narrate import off
        names={re.sub(r"[^a-z]","",w) for k in J.get("sounds",{}) for w in k.lower().split()}; V={}; lost=[]
        def keep(i,X):
            """Takes the best reading of scene i. True when a word that isn't a name got lost in it, so it's worth another try."""
            o,b,top=thought(S[i],X,sd(i),J.get("open_secs",2.75) if i==0 else None,J.get("tempo",.92))
            if b["v"]<=V.get(i,-99): return i in lost
            V[i]=b["v"]; worse=False
            for j,l in enumerate(o):
                O[first[i]+j]=l; bad=off(l["text"],l["heard"]); worse|=any(not (names&set(re.findall(r"[a-z]+",q.split(" heard as ")[0].lower()))) for q in bad); say(f"{first[i]+j:2d} natural {b['natural']:.2f}/5  pitch {b['pitch']:.0f}  range {b['rng']}  {l['secs']:.1f}s  {l['text']}",("  <<< "+"; ".join(bad)) if bad else "",flush=True)
            say("     best takes (score, natural, words heard, words a second):",top,flush=True); pickle.dump(O,open(F,"wb")); return worse
        for i,X in it: keep(i,X) and lost.append(i)
        for again in (1,2):   # words got lost: read those scenes again and keep the better take
            if not lost: break
            say(f"reading again: scenes {[i+1 for i in lost]}",flush=True); q=[(i," ".join(spoken(l,J.get("spell",{})) for l in S[i]),[z+500*again for z in sd(i)]) for i in lost]; lost=[i for i,X in list(pool.imap(_say,q)) if keep(i,X)]
    pickle.dump(O,open(F,"wb")); return O   # also when nothing was recorded: lay() reads the lines from this file, in this plan's order
