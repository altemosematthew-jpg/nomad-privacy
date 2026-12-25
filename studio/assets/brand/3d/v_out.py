"""Six logos to choose from: one file each, and a sheet with all of them at Instagram's own sizes."""
import sys; sys.path.insert(0,"/home/claude/r3d")
from finish import *
from look import text,width
OUTV=OUT+"versions/"; import os; os.makedirs(OUTV,exist_ok=True)
C=[("A","The G",("#5B2BFF","#3F17CF"),None),("B","GT arrow",("#2346F0","#1631BD"),"V_gt.png"),("C","Compass",("#FF4F93","#E02A73"),"V_compass.png"),("D","World in a ring",("#FF4B1F","#D63210"),"V_ring.png"),("E","Price line",("#17C3B2","#0E9C8E"),"V_line.png"),("F","Glass dome",("#8DE4DC","#2FB9B4"),"V_dome.png")]
IM=[]
for k,n,bg,f in C:
    if f is None: im=cv2.imread(OUT+"Logo - profile picture.png")
    elif os.path.exists(D+f): im=over(paper(*bg),sticker(f,k={"E":.93,"F":.93,"B":.97}.get(k,1.0),edge=16,dy={"F":-14}.get(k,0)))
    else: im=over(paper(*bg),sticker("t_"+f[2:],k=1.0,edge=16))
    cv2.imwrite(OUTV+f"Logo {k} - {n}.png",im); IM.append(im)
W=1500; CW=W//2; RH=880; H=190+3*RH; s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(s); c.set_source_rgb(1,1,1); c.paint(); s.flush(); w=np.frombuffer(s.get_data(),np.uint8).reshape(H,s.get_stride()//4,4)
for i,(im,q) in enumerate(zip(IM,C)):
    x=(i%2)*CW; y=130+(i//2)*RH; d=560; w[y:y+d,x+(CW-d)//2:x+(CW-d)//2+d,:3]=circle(im,d,(255,255,255))
    a=x+CW//2-6; yy=y+d+104
    w[yy:yy+130,x+60:x+CW//2-10,:3]=255; w[yy:yy+130,x+CW//2+10:x+CW-60,:3]=14
    for z0,bg in ((x+60,(255,255,255)),(x+CW//2+10,(14,14,14))):
        X=z0+18
        for n in (110,64,40): w[yy+(130-n)//2:yy+(130-n)//2+n,X:X+n,:3]=circle(im,n,bg); X+=n+22
s.mark_dirty()
text(c,"PICK ONE",W/2,92,74,"big",hx("#1B0B4B"),1,align=.5)
for i,q in enumerate(C): x=(i%2)*CW+CW/2; y=130+(i//2)*RH+560+74; text(c,f"{q[0]}   {q[1]}",x,y,50,"big",hx("#1B0B4B"),1,align=.5)
text(c,"The small circles show it at Instagram’s real sizes, on light and dark screens.",W/2,H-34,30,"semi",hx("#5A5470"),1,align=.5)
s.flush(); w=np.frombuffer(s.get_data(),np.uint8).reshape(H,s.get_stride()//4,4)[:,:W,:3].copy(); cv2.imwrite(OUT+"Logo versions.png",w); cv2.imwrite("/tmp/lv.jpg",cv2.resize(w,None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA),[1,90]); print(w.shape)
