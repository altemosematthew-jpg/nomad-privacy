"""Cut any country out of the map, as an object for a cover or a hero scene.
usage: python3 -I country.py "Ethiopia" [colour | earth]     writes assets/cut/ethiopia.png and a preview
Several names joined with + make one piece: "Ethiopia+Eritrea". Colours: the names in story.COL, or a #hex."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
from story import *
def country(names,colour="earth",size=1050):
    N=names.split("+"); C=countries(); bad=[n for n in N if n not in C]
    if bad: near=[k for k in C if any(b.lower()[:4] in k.lower() for b in bad)]; raise SystemExit(f"no country called {bad}. Close: {near}")
    P=[max((g.geoms if hasattr(g,"geoms") else [g]),key=lambda q:q.area) if len(N)==1 else g for g in (C[n] for n in N)]; B_=[min(p.bounds[0] for p in P),min(p.bounds[1] for p in P),max(p.bounds[2] for p in P),max(p.bounds[3] for p in P)]; m=.03*max(B_[2]-B_[0],B_[3]-B_[1]); b_=(B_[0]-m,B_[1]-m,B_[2]+m,B_[3]+m); S=size/max(b_[2]-b_[0],merc(b_[3])-merc(b_[1]))
    T_=Land(b_,S,"violet",[(n,colour if colour in COL else "cream") for n in N]); im=T_.dim.astype(np.float32); w,h=T_.w,T_.h
    lon=b_[0]+(np.arange(w)+.5)/S; lat=inv_merc(T_.y1-(np.arange(h)+.5)/S); X=np.ascontiguousarray(np.broadcast_to(((lon+180)*30-.5).astype(np.float32),(h,w))); Y=np.ascontiguousarray(np.broadcast_to(((90-lat)*30-.5).astype(np.float32)[:,None],(h,w)))
    if colour=="earth" or colour.startswith("#"):
        sh=cv2.remap(np.array(relief.SH),X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); d=np.tanh((sh-128)/98)[...,None]
        if colour=="earth":
            f=ROOT+"cache/raw/mpl_toolkits/basemap_data/shadedrelief.jpg"; q=cv2.imread(f); x0,x1,y0,y1=int(X.min())-3,int(X.max())+5,int(Y.min())-3,int(Y.max())+5; q=cv2.resize(q,(10800,5400)) if q.shape[1]!=10800 else q; q=q[max(0,y0):y1,max(0,x0):x1]; q=cv2.bilateralFilter(q,7,22,3); c_=cv2.remap(q,X-max(0,x0),Y-max(0,y0),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); g=c_.mean(2,keepdims=True); im=np.clip((g+(c_-g)*1.75)*np.array([.86,1.,1.02],np.float32),0,255); im=255*np.clip((im/255-.10)/.80,0,1)**1.12*(1+.33*d)
        else: im=np.array(hx(colour)[::-1],np.float32)*255*(1+.36*d)
    s=MASK(w,h); c=cairo.Context(s); cam=Cam(b_[0],0,S,0,0); cam.y=T_.y1; c.new_path(); [relief.atlas_path(c,rings(to_m(p)),cam,w,h) for p in P]; c.set_source_rgba(1,1,1,1); c.fill(); al=arr8(s,w,h); n=re.sub(r"[^a-z]+","-",names.lower()).strip("-"); o=np.dstack([np.clip(im,0,255).astype(np.uint8),(al*255).astype(np.uint8)]); ys,xs=np.where(al>.1); o=o[ys.min():ys.max()+1,xs.min():xs.max()+1]; cv2.imwrite(ROOT+f"assets/cut/{n}.png",o); print(f"assets/cut/{n}.png",o.shape[1],"x",o.shape[0]); return n
if __name__=="__main__": country(sys.argv[1],*(sys.argv[2:3] or ["earth"]))
