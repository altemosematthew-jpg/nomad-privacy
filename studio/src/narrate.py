"""The Gilded Ticker's narrator, from a marked-up script to a voice track on the beat. Every line is read ten ways; judges pick one."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import sys,json,re,pickle,time,os,math,subprocess,difflib
import numpy as np
AU=ROOT+"work/audio/"; OUT=ROOT+"work/out/"; ROWS=(None,40,55,75,95,120,150,180,220,260)
says=lambda p: [p["say"]] if isinstance(p["say"],str) else p["say"]
wl=lambda s: re.sub(r"[^a-z' ]"," ",s.lower().replace("-"," ").replace("’","'")).split()
def aims(n): return [126.]+[(120.,115.,122.,116.)[i%4] for i in range(n-2)]+([119.] if n>1 else [])
def off(script,heard):
    """Words the listener got wrong. A name it spells differently doesn't count."""
    a,b=wl(script),wl(heard); bad=[]
    for op,i0,i1,j0,j1 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op=="equal": continue
        x,y="".join(a[i0:i1]),"".join(b[j0:j1])
        if difflib.SequenceMatcher(None,x,y).ratio()<.58: bad.append(f"'{' '.join(a[i0:i1])}' heard as '{' '.join(b[j0:j1])}'")
    return bad
def one(tx,aim,pace=1.):
    """Ten readings of one line. The pick is the one that sounds most natural, is alive, has every word clear and sits near his normal pitch."""
    from record import perform,NEW,plain,score,measure,SR; from level import cut,med,hear; from lay import trim
    W=plain(tx); wd=" ".join(W); R=[]; kw=lambda j,r: dict(voice=NEW,speed=1.07*pace*(1.+.02*(j%2)),row=r,wide=1.5,lift=3.7,fall=4.6,first=1.,energy=.6)
    for j,r in enumerate(ROWS):
        b=max(80.,100.*aim/perform(tx,base=100.,dry=True,**kw(j,r))); a,T=perform(tx,base=b,**kw(j,r)); x,w=cut(a,T); R.append((j,r,b,x,w,trim(dict(x=x,words=[]))[2]))
    q=score([z[3] for z in R],SR); d0=float(np.median([z[5] for z in R])); best=None
    for (j,r,b,x,w,d),s in zip(R,q):
        m=measure(x,SR,W); h,k=map(int,m["ok"].split("/")); hd=hear(x,SR); ex=max(0,len(wl(hd))-len(wl(wd))); v=4.*float(s)+.05*min(m["rng"],19)-5*(k-h)/k-1.2*ex-2.*max(0,d/d0-1.03)-.6*len(off(wd,hd))
        if best is None or v>best[0]: best=(v,j,r,b,x,w,float(s),hd)
    v,j,r,b,x,w,s,hd=best; p=med(x)
    for _ in range(3):   # bring the pick back to his normal pitch
        if abs(p-aim)<3.5: break
        b2=max(76.,min(170.,b*aim/p)); a,T=perform(tx,base=b2,**kw(j,r)); x2,w2=cut(a,T); p2=med(x2)
        if abs(p2-aim)>=abs(p-aim): break
        b,x,w,p=b2,x2,w2,p2
    m=measure(x,SR,W); return dict(text=wd,x=x,words=w,row=r,pitch=p,natural=float(score([x],SR)[0]),rng=m["rng"],heard=hear(x,SR),secs=trim(dict(x=x,words=[]))[2])
def _job(a):
    import front; i,tx,aim,extra,pace=a; front.WORDS.update(extra); return i,one(tx,aim,pace)
def old(J,only=None):
    L=[x for p in J["scenes"] for x in says(p)]; n=len(L); A=[a for p in J["scenes"] for a in (p["aim"] if isinstance(p.get("aim"),list) else [p.get("aim")]*len(says(p)))]; A=[a or b for a,b in zip(A,aims(n))]; P=ROOT+f"work/takes/{J['id']}.pkl"; O=pickle.load(open(P,"rb")) if os.path.exists(P) else []; O=(O+[None]*n)[:n] if only else [None]*n; t=time.time()
    from record import plain
    todo=[i for i in range(n) if not (only and i not in only and O[i] and O[i]["text"]==" ".join(plain(L[i])))]; os.environ["VOICE_THREADS"]="1"
    from multiprocessing import get_context
    with get_context("spawn").Pool(min(2,len(todo) or 1)) as pool:
        for i,o in pool.imap(_job,[(i,L[i],A[i],J.get("sounds",{}),J.get("pace",1.13) if i==0 else 1.) for i in todo]):
            O[i]=o; b=off(o["text"],o["heard"]); print(f"{i:2d} natural {o['natural']:.2f}/5  pitch {o['pitch']:.0f}  range {o['rng']}  {o['secs']:.1f}s  {re.sub(r'[*~|]','',L[i])}",("  <<< "+"; ".join(b)) if b else "",flush=True); pickle.dump(O,open(P,"wb"))
    return O
def voice(f,only=None):
    """Reads the script. "narrator": "kokoro" in a plan brings the old line-by-line voice back."""
    J=json.load(open(f)); t=time.time(); n=sum(len(says(p)) for p in J["scenes"])
    if J.get("narrator")=="kokoro" or not os.path.exists(ROOT+"models/pocket/lm_main.onnx"): O=old(J,only)
    else: from human import takes; O=takes(J,only)
    from lay import trim,lay,BEAT as B
    z=[trim(l)[2] for l in O]; place=[]; N=[]; k=0; S=J["scenes"]
    for s,p in enumerate(S):
        m=len(says(p)); o=0.
        for j in range(m):
            if j: o=math.ceil((o*B+z[k+j-1]+p.get("gap",.30))/B*4)/4
            place.append((s,o))
        N.append(math.ceil((o*B+.10+z[k+m-1]+(.30 if s<len(S)-1 else .22))/B)+p.get("hold",0)); k+=m
    lay(J["id"],J["id"],N,place,breaths=tuple(i for i in range(1,n) if i%3==1),gain={n-2:-.6} if n>3 else {}); print(f"voice done in {time.time()-t:.0f} s, average {np.mean([o['natural'] for o in O]):.2f}/5 for naturalness")
def check(f):
    """What a stranger would get: length, loudness, and the words heard over the music."""
    import soundfile as sf; from level import hear
    J=json.load(open(f)); v=OUT+J["id"]+".mp4"; run=lambda *a: subprocess.run(a,capture_output=True,text=True); d=float(run("ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",v).stdout); w=OUT+"parts/check.wav"; run("ffmpeg","-hide_banner","-loglevel","error","-y","-i",v,"-ac","1","-ar","16000",w); e=run("ffmpeg","-hide_banner","-nostats","-i",v,"-af","ebur128=peak=true","-f","null","-").stderr; I=float(re.findall(r"I:\s+(-?[\d.]+)",e)[-1]); pk=float(re.findall(r"Peak:\s+(-?[\d.]+)",e)[-1]); x,sr=sf.read(w,dtype="float32"); K=json.load(open(AU+J["id"]+".json")); bad=[]
    for i,l in enumerate(K["lines"]):
        b=off(l["text"],hear(x[int(max(0,l["start"]-.06)*sr):int((l["end"]+.12)*sr)],sr)); b and bad.append(f"line {i}: "+"; ".join(b))
    hd=hear(x,sr).split(); dbl=[" ".join(hd[i:i+k]) for k in (1,2) for i in range(len(hd)-2*k+1) if hd[i:i+k]==hd[i+k:i+2*k]]; s=[" ".join(l["text"].split()).lower() for l in K["lines"]]; dbl=[q for q in dbl if not any(f"{q} {q}" in z for z in s)]
    run("ffmpeg","-hide_banner","-loglevel","error","-y","-i",v,"-vf",f"fps=14/{d},scale=170:-1,tile=7x2:padding=3","-frames:v","1",OUT+J["id"]+" - check.jpg")
    g=subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-i",v,"-t","3.4","-vf","fps=30,scale=90:160,format=gray","-f","rawvideo","-"],capture_output=True).stdout; g=np.frombuffer(g,np.uint8).reshape(-1,160,90).astype(np.float32); m=np.abs(np.diff(g,axis=0)).mean((1,2)); mv=[float(m[int(i*30):int((i+1)*30)].mean()) for i in range(3)]; cuts=int(sum(1 for i in range(1,min(len(m)-1,96)) if m[i]>14 and m[i]>2.2*m[i-1] and m[i]>1.5*m[i+1])); l0=K["lines"][0]["end"]-K["lines"][0]["start"]
    from opening import on_map; P=[]; z=J.get("ask") or ""; z=z if isinstance(z,str) else z.get("text",""); (6<len(z)<=38) or P.append('no send line on screen: put "ask": "SEND TO SOMEONE WHO ..." at the top of the plan, 38 letters or fewer'); on_map(J) or P.append("scene 1 doesn't open on a map or a country cut-out: change it, photos and objects start in scene 2"); l0<=3.05 or P.append(f"the first sentence takes {l0:.1f} s, want 3 or less: cut words"); (mv[0]>=3 and min(mv[1:])>=1.5) or P.append(f"the opening is too still (movement {mv[0]:.1f}, {mv[1]:.1f}, {mv[2]:.1f}; want 3, 1.5, 1.5)"); cuts>=2 or P.append(f"{cuts} hard cuts in the first 3 seconds, want 2 or more"); print(f"opening: first sentence {l0:.1f} s, movement {mv[0]:.1f} {mv[1]:.1f} {mv[2]:.1f}, {cuts} hard cuts"); lo,hi=(61.5,80) if J.get("minute") else (15,59); lo<=d<=hi or P.append(f"length {d:.1f} s, want {lo} to {hi}"); abs(I+14)<=1 or P.append(f"loudness {I} (want -14)"); pk<=-.5 or P.append(f"peak {pk} dB"); dbl and P.append(f"doubled words {dbl}"); print(f"{d:.1f} s, loudness {I}, peak {pk}\n"+("LISTEN AGAIN\n  "+"\n  ".join(bad) if bad else "every line is heard as written")+("\nPROBLEMS: "+"; ".join(P) if P else "\nlength and sound are fine")+"\nsheet: "+OUT+J["id"]+" - check.jpg")
