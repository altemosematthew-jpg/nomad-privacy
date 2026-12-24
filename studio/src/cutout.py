"""Cut an object out of a photo, ready for the collage.   usage: python3 -I cutout.py picture.png name [x0,y0,x1,y1] [darkest] [lightest]
Writes assets/cut/name.png and a preview. The picture must be free to use (public domain, CC0, or CC BY with credit)."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"
import numpy as np,cv2,subprocess,onnxruntime as ort
M=ROOT+"models/isnet.onnx"
def cut(f,name,box=None,lo=.30,hi=.80):
    if not os.path.exists(M): subprocess.run(["curl","-fsSL","--retry","4","-o",M,"https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx"],check=True)
    im=cv2.imread(f)[...,:3]; im=im[box[1]:box[3],box[0]:box[2]] if box else im; r=cv2.resize(im[...,::-1],(1024,1024),interpolation=cv2.INTER_AREA).astype(np.float32)/255-.5; s=ort.InferenceSession(M,providers=["CPUExecutionProvider"]); o=s.run(None,{s.get_inputs()[0].name:r.transpose(2,0,1)[None]})[0][0,0]; o=(o-o.min())/(o.max()-o.min()+1e-9); a=np.clip((cv2.resize(o,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC)-lo)/(hi-lo),0,1)
    n,lab,st,_=cv2.connectedComponentsWithStats((a>.5).astype(np.uint8)); keep=[i for i in range(1,n) if st[i,4]>.02*st[1:,4].max()]; a*=cv2.dilate(np.isin(lab,keep).astype(np.uint8),np.ones((9,9)))
    ys,xs=np.where(a>.1); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; q=np.dstack([im,(a*255).astype(np.uint8)])[y0:y1,x0:x1]; k=min(1.,1300/max(q.shape[:2])); q=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); cv2.imwrite(ROOT+f"assets/cut/{name}.png",q)
    al=q[...,3:]/255.; bg=np.full_like(q[...,:3],(210,185,255)); p=(q[...,:3]*al+bg*(1-al)).astype(np.uint8); k=420/max(p.shape[:2]); o=ROOT+f"work/out/cut-{name}.jpg"; cv2.imwrite(o,cv2.resize(p,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)); print(f"assets/cut/{name}.png",q.shape[1],"x",q.shape[0],"| preview",o)
if __name__=="__main__": a=sys.argv; cut(a[1],a[2],[int(v) for v in a[3].split(",")] if len(a)>3 and a[3]!="-" else None,*(float(v) for v in a[4:6]))
