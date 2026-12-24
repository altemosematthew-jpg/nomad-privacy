"""Flat inputs for the 3D logo: a simplified world (height, colour) and the print on the tape."""
import sys; sys.path[:0]=["/home/claude/brand"]
from g import *
import numpy as np, cv2
C="/home/claude/pkg/studio/cache"
def world(W=4096,H=2048):
    L=cv2.resize(landraster(),(W,H),interpolation=cv2.INTER_AREA); s=W/3600*3.2; L=cv2.GaussianBlur(np.hstack([L[:,-200:],L,L[:,:200]]),(0,0),s)[:,200:-200]; L=np.clip((L-.5)*4+.5,0,1)
    ht=np.load(C+"/height.npy",mmap_mode="r"); print("height",ht.shape,ht.dtype,float(ht.min()),float(ht.max())); k=max(1,ht.shape[1]//W); h=np.array(ht[::k,::k],np.float32); h=cv2.resize(h,(W,H),interpolation=cv2.INTER_AREA); h=np.clip(h/np.percentile(h[L>.5],99.5),0,1.2); np.save("land.npy",L.astype(np.float32)); np.save("hgt.npy",(cv2.GaussianBlur(h,(0,0),1.6)*L).astype(np.float32)); print("ok",L.mean())
def strip(name,tx,sz=.60,w=8192,h=512,face="big",gap=.0,rules=True):
    """One repeat of the print: ink on white. Its length in tape widths goes in the file name."""
    S=cairo.ImageSurface(cairo.FORMAT_A8,w,h); c=cairo.Context(S); c.set_source_rgba(1,1,1,1); z=sz*h; it=[]; x=0
    for ch in tx:
        if ch==" ": x+=z*(.34+gap); continue
        if ch in "▲▼": it.append((ch,x)); x+=z*.98
        else: q=width(ch,z,face,0); it.append((ch,x)); x+=q+z*.05
    n=max(1,int(w//x)); per=x
    for ch,X in it:
        if ch in "▲▼": g=1 if ch=="▲" else -1; u=z*.44; cx=X+z*.49; cy=h/2; poly(c,[(cx-u,cy+g*u*.80),(cx+u,cy+g*u*.80),(cx,cy-g*u*.88)]); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_width(z*.07); c.stroke_preserve(); c.fill()
        else: text(c,ch,X,h/2+z*.355,z,face,(1,1,1),1)
    S.flush(); a=np.frombuffer(S.get_data(),np.uint8).reshape(h,S.get_stride())[:,:int(per)].copy()
    if rules: a[int(h*.075):int(h*.093)]=np.maximum(a[int(h*.075):int(h*.093)],150); a[int(h*.907):int(h*.925)]=np.maximum(a[int(h*.907):int(h*.925)],150)
    cv2.imwrite(f"print_{name}.png",a); open(f"print_{name}.txt","w").write(str(per/h)); print(name,per/h)
if __name__=="__main__":
    world(); strip("money","▲ $ ▼ € ▲ ¥ ▼ £ "); strip("arrows","▲ ▼ ",sz=.66,gap=.25); strip("name","THE GILDED TICKER ▲ ▼ ",sz=.56); strip("plain"," ",rules=True)
