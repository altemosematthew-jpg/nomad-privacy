"""Final files: paper background, cream edge, shadow; big renders brought down for clean edges."""
import sys; sys.path.insert(0,"/home/claude/r3d")
from comp import *
D="/home/claude/r3d/"; OUT="/home/claude/brand/"; V=("#5B2BFF","#3F17CF"); K=dict(sun="#FF7FB0",sund="#FF4F93")
def sticker(f,k=.90,n=1080,edge=15.,S=2160,dx=0,dy=0,rot=0.,col="#FFF6E3"):
    """The cut-out with its paper edge, premultiplied, at n pixels."""
    a=cv2.imread(D+f,-1).astype(np.float32)/65535; a[...,:3]*=a[...,3:]; m=int(round(S*k)); a=cv2.resize(a,(m,m),interpolation=cv2.INTER_AREA if m<a.shape[0] else cv2.INTER_CUBIC); A=np.zeros((S,S,4),np.float32); M=np.float32([[1,0,(S-m)/2+dx*S/n],[0,1,(S-m)/2+dy*S/n]])
    if rot: R=cv2.getRotationMatrix2D((m/2,m/2),rot,1.); R[:,2]+=M[:,2]; M=R.astype(np.float32)
    A=np.clip(cv2.warpAffine(a,M,(S,S),flags=cv2.INTER_LINEAR),0,1); al=A[...,3]; q=cv2.distanceTransform((al<.5).astype(np.uint8),cv2.DIST_L2,5); e=np.clip(edge*S/n+.5-q,0,1); e=cv2.GaussianBlur(e,(0,0),2.2); e=np.maximum(np.clip((e-.5)*3+.5,0,1),al); o=np.zeros_like(A); ec=np.array(hx(col)[::-1],np.float32); o[...,:3]=ec*(e*(1-al))[...,None]+A[...,:3]; o[...,3]=e; return cv2.resize(o,(n,n),interpolation=cv2.INTER_AREA)
def over(base,st,off=(14,24),blur=20,sh=.44,col=(.16,.0,.12)):
    n=base.shape[0]; o=base.astype(np.float32)/255; e=st[...,3]; M=np.float32([[1,0,off[0]],[0,1,off[1]]]); s=cv2.warpAffine(e,M,(base.shape[1],n)); s=(cv2.GaussianBlur(s,(0,0),blur)*.72+cv2.GaussianBlur(s,(0,0),blur*.3)*.28)*sh; o=o*(1-s[...,None])+np.array(col[::-1],np.float32)*s[...,None]*.5; o=o*(1-e[...,None])+st[...,:3]; return (o*255+.5).clip(0,255).astype(np.uint8)
def straight(st): a=st[...,3:]; c=np.array(hx('#FFF6E3')[::-1],np.float32); return (np.dstack([np.where(a>.004,st[...,:3]/np.maximum(a,1e-4),c),a])*255+.5).clip(0,255).astype(np.uint8)   # paper colour under the clear parts, so no app draws a dark fringe
def crop(im,p=4): y,x=np.where(im[...,3]>8); return im[max(y.min()-p,0):y.max()+p,max(x.min()-p,0):x.max()+p]
if __name__=="__main__":
    q=sys.argv[1]
    if q=="logo":
        P=paper(*V); a=sticker("F_signs.png",k=.985,edge=16); b=sticker("F_name.png",k=.985,edge=16); A=over(P,a); B_=over(P,b); cv2.imwrite(OUT+"Logo - profile picture.png",A); cv2.imwrite(OUT+"Logo - large with name.png",B_); cv2.imwrite(OUT+"Logo - transparent.png",straight(sticker("F_signs.png",k=1.,edge=16)))
        e=crop(straight(sticker("F_name.png",k=1.,edge=15,n=1080))); cv2.imwrite(D+"emblem.png",e); print("emblem",e.shape)
        R=np.zeros((720,720,4),np.uint8); m=np.zeros((1440,1440),np.uint8); cv2.circle(m,(720,720),716,255,-1,cv2.LINE_AA); m=cv2.resize(m,(720,720),interpolation=cv2.INTER_AREA); u=np.zeros((1440,1440),np.uint8); cv2.circle(u,(720,720),676,255,-1,cv2.LINE_AA); u=cv2.resize(u,(720,720),interpolation=cv2.INTER_AREA)[...,None]/255.; z=cv2.resize(A,(720,720),interpolation=cv2.INTER_AREA); R[...,:3]=(z*u+np.array(hx("#FFF6E3")[::-1])*255*(1-u)).astype(np.uint8); R[...,3]=m; cv2.imwrite(OUT+"Logo - sticker.png",R)
        w=np.full((1080,1080+560,3),255,np.uint8); w[:,:1080]=A; w[540:,1080:]=20; w[20:300,1090:1370]=circle(A,280,(255,255,255)); w[20:300,1380:1636]=0; w[20:20+256,1380:1380+256]=cv2.resize(B_,(256,256),interpolation=cv2.INTER_AREA); x=1100
        for n in (110,64,40,32): w[330:330+n,x:x+n]=circle(A,n,(255,255,255)); w[600:600+n,x:x+n]=circle(A,n,(20,20,20)); x+=n+24
        cv2.imwrite(D+"f1.jpg",w,[1,93])
