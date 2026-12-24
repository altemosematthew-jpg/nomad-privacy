"""Puts a rendered cut-out on the page's paper: halftone, paper edge, shadow."""
import sys; sys.path[:0]=["/home/claude/brand"]
from g import *
def rd(f): a=cv2.imread(f,-1).astype(np.float32)/65535; return a
def paper(bg,dot,sun=None,sund=None,R=430,cy=540,n=1080,cx=540):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,n,n); c=cairo.Context(s); c.set_source_rgb(*hx(bg)); c.paint(); c.set_source_rgba(*hx(dot),1); c.mask_surface(dots(n,n,28,40,lambda x,y: np.clip((x*.35+y-520)/1000,0,1)**1.1*.62),0,0)
    if sun: c.arc(cx,cy,R,0,7); c.set_source_rgb(*hx(sun)); c.fill(); c.save(); c.arc(cx,cy,R,0,7); c.clip(); c.set_source_rgba(*hx(sund),1); c.mask_surface(dots(n,n,24,40,lambda x,y: np.clip((y-cy+R)/(2.2*R),0,1)**1.1*.62),0,0); c.restore()
    s.flush(); return np.frombuffer(s.get_data(),np.uint8).reshape(n,s.get_stride()//4,4)[:,:n,:3].copy()
def put3(base,f,edge=15,off=(16,26),blur=20,sh=.42,k=1.,dx=0,dy=0,edgecol="#FFF6E3",n=1080,fill=False,shcol=(.20,.02,.12)):
    a=rd(f) if isinstance(f,str) else f; m=int(round(n*k)); a=cv2.resize(a,(m,m),interpolation=cv2.INTER_AREA if m<a.shape[0] else cv2.INTER_CUBIC); A=np.zeros((n,n,4),np.float32); x0=(n-m)//2+dx; y0=(n-m)//2+dy; X0,Y0=max(x0,0),max(y0,0); X1,Y1=min(x0+m,n),min(y0+m,n); A[Y0:Y1,X0:X1]=a[Y0-y0:Y1-y0,X0-x0:X1-x0]; al=np.clip(A[...,3],0,1); o=base.astype(np.float32)/255
    if edge:
        q=cv2.distanceTransform((al<.5).astype(np.uint8),cv2.DIST_L2,5); e=np.clip(edge+.5-q,0,1)
        if fill: cs,_=cv2.findContours((e>.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); z=np.zeros_like(e,np.uint8); cv2.drawContours(z,cs,-1,1,-1); e=np.maximum(e,z.astype(np.float32))
        e=np.maximum(e,al)
    else: e=al
    s=np.zeros_like(e); dx_,dy_=off; s[max(dy_,0):,max(dx_,0):]=e[:n-dy_ if dy_ else None,:n-dx_ if dx_ else None]; s=cv2.GaussianBlur(s,(0,0),blur)*.75+cv2.GaussianBlur(s,(0,0),blur*.3)*.25; o=o*(1-(sh*s)[...,None])+np.array(shcol[::-1],np.float32)*(sh*s)[...,None]*.5
    if edge: o=o*(1-e[...,None])+np.array(hx(edgecol)[::-1],np.float32)*e[...,None]
    o=o*(1-al[...,None])+A[...,:3]*al[...,None]; return (o*255).clip(0,255).astype(np.uint8)
def sheet(ims,f,big=420,cols=4):
    out=[]
    for im in ims:
        z=np.full((big+130,big,3),255,np.uint8); z[:big]=cv2.resize(im,(big,big),interpolation=cv2.INTER_AREA); z[big+65:]=20; x=14
        for n in (110,56,40,32):
            for y,b in ((big+4,(255,255,255)),(big+69,(20,20,20))):
                if n>60: continue
                z[y+2:y+2+n,x:x+n]=circle(im,n,b)
            x+=n+16 if n<=60 else 0
        q=circle(im,120,(255,255,255)); z[big+5:big+125,big-125:big-5]=q; out.append(z)
    out+=[np.full_like(out[0],255)]*(-len(out)%cols); cv2.imwrite(f,np.vstack([np.hstack(out[i:i+cols]) for i in range(0,len(out),cols)]),[1,93])
