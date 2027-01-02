"""One command for every step of a reel. usage: python3 -I make.py STEP story.json [options]
  draft   guess the timing, so pictures can be checked before the voice is recorded
  voice   record the narrator, pick the best take of every line, lay it on the beat
  fix     record chosen lines again: fix story.json 3,7
  look    one sheet with a frame from every scene (add seconds to pick your own: look story.json 0,2.5,9)
  sound   music and effects under the voice
  render  draw every frame and join picture and sound
  cover   the picture for the grid
  check   length, loudness, and what a listener would hear, against the script
  all     sound, render, cover, check
  short   the Instagram cut of a TikTok reel: the same recordings without the scenes marked "long": true (then sound to check, like all)"""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import sys,os,json,re,time,subprocess
AU=ROOT+"work/audio/"; OUT=ROOT+"work/out/"; [os.makedirs(d,exist_ok=True) for d in (AU,OUT+"parts",ROOT+"work/takes")]; FPS=30
says=lambda p: [p["say"]] if isinstance(p["say"],str) else p["say"]
def plain(t): return [w for w in re.sub(r"[*~|“”\"]","",t).replace("-"," ").replace("…"," ").split() if any(c.isalnum() for c in w)]
def pack(n):
    """Joins the picture and the sound. Packing the sound can push a peak up by a decibel, so it is measured afterwards and, if needed, packed once more through a limiter."""
    import re
    def go(*af): subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",OUT+f"parts/{n}.txt","-i",AU+n+"_mix.wav","-map","0:v","-map","1:a","-c:v","copy",*af,"-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",OUT+n+".mp4"],check=True); return float(re.findall(r"Peak:\s+(-?[\d.]+)",subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",OUT+n+".mp4","-vn","-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr)[-1])
    pk=go()
    for lim in (.79,.71):
        if pk<=-.6: break
        pk=go("-af",f"alimiter=limit={lim}:level=false:attack=1:release=60")
def draft(f):
    J=json.load(open(f)); B=60/96; S=[0]; L=[]
    for p in J["scenes"]:
        t=S[-1]*B+.10
        for x in says(p):
            W=plain(x); w=[]
            for q in W: w.append([q,round(t,3)]); t+=.13+.052*len(re.sub(r"\W","",q))+(.18 if q[-1] in ",.!?:" else 0)
            L.append(dict(start=w[0][1],end=round(t-.1,3),text=" ".join(W),words=w)); t+=.30
        S.append(int(-(-(t-.05)//B))+p.get("hold",0))
    json.dump(dict(S=S,total=S[-1]*B,lines=L,draft=True),open(AU+J["id"]+".json","w"),indent=1); print("draft timing,",round(S[-1]*B,1),"seconds,",len(S)-1,"scenes")
def shot(St,t):
    import cairocffi as cairo,numpy as np
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,1080,1920); c=cairo.Context(s); St.draw(c,t); s.flush(); return np.frombuffer(s.get_data(),np.uint8).reshape(1920,s.get_stride()//4,4)[:,:1080,:3].copy()
def look(f,times=None,k=.27):
    import cv2,numpy as np; from story import Story
    St=Story(f); ts=[float(x) for x in times.split(",")] if times else [St.T[i]+(St.T[i+1]-St.T[i])*.86-.05 for i in range(len(St.P))]; ims=[]
    for t in ts: a=time.time(); im=cv2.resize(shot(St,t),None,fx=k,fy=k,interpolation=cv2.INTER_AREA); cv2.putText(im,f"{St.CK.scene(t)+1}  {t:.1f}s",(8,im.shape[0]-10),0,.55,(255,255,255),2); ims.append(im); print(f"{t:.1f}s {1000*(time.time()-a):.0f} ms",end="  ")
    n=min(6,len(ims)); ims+=[np.zeros_like(ims[0])]*(-len(ims)%n); o=OUT+St.id+" - sheet.jpg"; cv2.imwrite(o,np.vstack([np.hstack(ims[i:i+n]) for i in range(0,len(ims),n)]),[1,88]); print("\n"+o)
def part(f,i,a,b,o):
    import cairocffi as cairo; from story import Story
    St=Story(f); p=subprocess.Popen(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","bgr0","-s","1080x1920","-r",str(FPS),"-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-preset","medium","-b:v","5600k","-maxrate","9000k","-bufsize","14000k","-profile:v","high","-threads","1","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",o+".part.mp4"],stdin=subprocess.PIPE); s=cairo.ImageSurface(cairo.FORMAT_RGB24,1080,1920); c=cairo.Context(s)
    for n in range(a,b): c.save(); St.draw(c,n/FPS); c.restore(); s.flush(); p.stdin.write(s.get_data())
    p.stdin.close(); assert p.wait()==0; os.replace(o+".part.mp4",o)
def render(f):
    from multiprocessing import get_context
    X=get_context("spawn"); J=json.load(open(f)); t=time.time(); n=J["id"]; K=json.load(open(AU+n+".json")); assert not K.get("draft"),"the voice isn't recorded yet: run voice first"; N=int(round(K["total"]*FPS)); h=N//2; O=[OUT+f"parts/{n}_{i}.mp4" for i in (0,1)]; P=[X.Process(target=part,args=(f,i,a,b,O[i])) for i,(a,b) in enumerate(((0,h),(h,N)))]; one=os.environ.get("ONE_AT_A_TIME")
    for q in P: q.start(); one and q.join()
    [q.join() for q in P]
    for i,q in enumerate(P):   # a half that was stopped (too little memory for two) is drawn again on its own
        if q.exitcode: q=X.Process(target=part,args=(f,i,*((0,h),(h,N))[i],O[i])); q.start(); q.join(); assert q.exitcode==0
    open(OUT+f"parts/{n}.txt","w").write("".join(f"file '{o}'\n" for o in O)); pack(n); print("drawn",N,"frames in",round(time.time()-t),"s:",OUT+n+".mp4",round(os.path.getsize(OUT+n+".mp4")/1e6,1),"MB")
def short(f):
    """Instagram gets the tighter cut. Nothing is recorded again: the lines are found by their words in the takes of the long one."""
    import shutil; from narrate import voice
    J=json.load(open(f)); n=J["id"]; keep=[i for i,s in enumerate(J["scenes"]) if not s.get("long")]; assert len(keep)<len(J["scenes"]),'no scene is marked "long": true'
    if "cover" in J and "scene" in J["cover"]: c=J["cover"]["scene"]; J["cover"]["scene"]=keep.index(c) if c in keep else len(keep)-1
    J["scenes"]=[J["scenes"][i] for i in keep]; J.pop("minute",None); J["id"]=n+"-ig"; o=ROOT+f"work/{n}-ig.json"; json.dump(J,open(o,"w"),indent=1,ensure_ascii=False); shutil.copy(ROOT+f"work/takes/{n}.pkl",ROOT+f"work/takes/{n}-ig.pkl"); voice(o,[-1]); return o
def docover(f):
    from story import Story,cover
    J=json.load(open(f)); St=Story(f,only=()); cover(St,OUT+J["id"]+"-cover.jpg"); print(OUT+J["id"]+"-cover.jpg")
if __name__=="__main__":
    if len(sys.argv)<3: raise SystemExit(__doc__)
    st,f=sys.argv[1],os.path.abspath(sys.argv[2]); a=sys.argv[3:]
    if st=="draft": draft(f)
    elif st=="look": look(f,*a)
    elif st=="voice": from narrate import voice; voice(f)
    elif st=="fix": from narrate import voice; voice(f,[int(x) for x in a[0].split(",")] if a else [-1])
    elif st=="sound": from sound import sound; sound(f)
    elif st=="render": render(f)
    elif st=="cover": docover(f)
    elif st=="check": from narrate import check; check(f)
    elif st=="short": from sound import sound; from narrate import check; f=short(f); sound(f); render(f); docover(f); check(f)
    elif st=="all": from sound import sound; from narrate import check; sound(f); render(f); docover(f); check(f)
    else: raise SystemExit(__doc__)
