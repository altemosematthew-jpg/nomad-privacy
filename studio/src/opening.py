"""How lively are the first three seconds? Measured on drawn frames, so nothing has to be rendered first.   usage: python3 -I src/opening.py plan.json"""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import json
from look import *
from story import Story
def lively(g):
    """Average change per second (seconds 1, 2, 3) and the hard cuts, from small grey frames at 30 a second."""
    m=np.abs(np.diff(g,axis=0)).mean((1,2)); return [float(m[int(i*30):int((i+1)*30)].mean()) for i in range(3)],[round(i/30,2) for i in range(1,min(len(m)-1,96)) if m[i]>14 and m[i]>2.2*m[i-1] and m[i]>1.5*m[i+1]]
def on_map(J):
    """True when scene 1 opens on a map, or on a country cut out of one (the owner's rule since Jan 1, 2027)."""
    import re
    from atlas import countries
    z=J["scenes"][0]; n=z.get("cut") or ""; return z["kind"]=="map" or (z["kind"]=="hero" and any(n==q or n.startswith(q+"-") for q in (re.sub(r"[^a-z]+","-",k.lower()).strip("-") for k in countries())))
def main(f):
    on_map(json.load(open(f))) or print("PROBLEMS: scene 1 doesn't open on a map or a country cut-out")
    S=Story(f,only={0,1}); G=[]
    for i in range(102):
        t=i/30
        if S.CK.scene(t)>1: break
        s=cairo.ImageSurface(cairo.FORMAT_RGB24,1080,1920); S.draw(cairo.Context(s),t); s.flush(); a=np.frombuffer(s.get_data(),np.uint8).reshape(1920,s.get_stride()//4,4)[:,:1080,:3]; G.append(cv2.cvtColor(cv2.resize(a,(90,160),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32))
    mv,cuts=lively(np.stack(G)); print(f"movement {mv[0]:.1f} {mv[1]:.1f} {mv[2]:.1f} (want 3, 1.5, 1.5), hard cuts at {cuts}")
if __name__=="__main__": main(sys.argv[1])
