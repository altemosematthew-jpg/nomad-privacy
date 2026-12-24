"""Smoother continents, and prints laid out by angle so nothing is cut or hidden."""
import sys; sys.path[:0]=["/home/claude/r3d"]
from prep import *
def land2(W=4096,H=2048,s=7.):
    S=cairo.ImageSurface(cairo.FORMAT_A8,W,H); c=cairo.Context(S); c.set_source_rgba(1,1,1,1); k=W/360
    for g in countries().values():
        for q in (g.geoms if hasattr(g,"geoms") else [g]):
            if q.area<9 : continue
            a=np.array(q.exterior.coords); c.new_path(); c.move_to((a[0,0]+180)*k,(90-a[0,1])*k); [c.line_to((x+180)*k,(90-y)*k) for x,y in a[1:]]; c.close_path(); c.fill_preserve(); c.set_line_width(4); c.stroke()
    S.flush(); L=np.frombuffer(S.get_data(),np.uint8).reshape(H,S.get_stride())[:,:W].astype(np.float32)/255
    # blur along the ground, not along the picture: rows near the poles are stretched
    out=np.zeros_like(L); la=np.abs(90-(np.arange(H)+.5)/H*180); P=np.hstack([L[:,-600:],L,L[:,:600]]); base=cv2.GaussianBlur(P,(1,0),sigmaX=.01,sigmaY=s) if False else cv2.GaussianBlur(P,(0,0),sigmaX=.4,sigmaY=s)
    for q in np.unique(np.minimum(np.round(1/np.maximum(np.cos(np.radians(la)),.12)*2)/2,8)): r=np.minimum(np.round(1/np.maximum(np.cos(np.radians(la)),.12)*2)/2,8)==q; out[r]=cv2.GaussianBlur(base[r],(0,0),sigmaX=s*q,sigmaY=.01)[:,600:-600]
    np.save("soft.npy",out); M=np.clip((out-.5)*3.2+.5,0,1); np.save("land.npy",M.astype(np.float32)); h=np.load(C+"/height.npy",mmap_mode="r"); h=cv2.resize(np.array(h[::2,::2],np.float32),(W,H),interpolation=cv2.INTER_AREA); h=np.clip(h/np.percentile(h[M>.5],99.5),0,1.1); h=cv2.GaussianBlur(h,(0,0),5); np.save("hgt.npy",(h*M).astype(np.float32)); cv2.imwrite("landmask.png",(np.clip((out-.47)/.06,0,1)*255).astype(np.uint8)); print("land",M.mean())
def ringprint(name,items,arc,w,h=512,rules=True,extra=1.2):
    """items: (centre angle, text, size, layer) with layer press or ink. arc: start angle and length in degrees. Angles run anticlockwise, as the tape does; words read clockwise."""
    a0,ln=arc; per=math.radians(ln)/(2*w)+extra; W=int(per*h); R=np.zeros((h,W,3),np.uint8)
    for i,lay in ((2,"press"),(1,"ink")):
        S=cairo.ImageSurface(cairo.FORMAT_A8,W,h); c=cairo.Context(S); c.set_source_rgba(1,1,1,1)
        for ang,tx,sz,L in items:
            if L!=lay: continue
            z=sz*h; x=W-math.radians(ang-a0)/(2*w)*h; ws=[z*.92 if q in "▲▼" else (z*.30 if q==" " else width(q,z,"big",0)+z*.045) for q in tx]; X=x-sum(ws)/2
            for q,wd in zip(tx,ws):
                if q in "▲▼": g=1 if q=="▲" else -1; u=z*.43; poly(c,[(X+wd/2-u,h/2+g*u*.82),(X+wd/2+u,h/2+g*u*.82),(X+wd/2,h/2-g*u*.90)]); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_width(z*.06); c.stroke_preserve(); c.fill()
                elif q!=" ": text(c,q,X,h/2+z*.355,z,"big",(1,1,1),1)
                X+=wd
        if lay=="press" and rules: [(c.rectangle(0,y*h,W,.017*h),c.fill()) for y in (.075,.908)]
        S.flush(); R[...,i]=np.frombuffer(S.get_data(),np.uint8).reshape(h,S.get_stride())[:,:W]
    cv2.imwrite(f"ring_{name}.png",R); open(f"ring_{name}.txt","w").write(str(per)); print(name,round(per,3),W)
def signs(a0=48.,n=10,lo=64.,hi=334.,seq="▲$▼€▲¥▼£",sz=.52): return [(float(a),seq[(n-1-i)%len(seq)],sz if seq[(n-1-i)%len(seq)] in "▲▼" else sz*1.08,"press") for i,a in enumerate(np.linspace(lo,hi,n))]
if __name__=="__main__":
    land2(); w=.275; A=(48.,312.); ringprint("signs",signs(),A,w); ringprint("signs9",signs(n=9,sz=.56),A,w); ringprint("bare",[],A,w)
    ringprint("name",[(142.,"THE GILDED TICKER",.50,"ink")]+[(a,q,.50 if q in "▲▼" else .54,"press") for a,q in ((254.,"▼"),(280.,"$"),(306.,"▲"),(332.,"€"))],A,w)
