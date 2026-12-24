"""World terrain, decoded once from public-domain relief pictures and cached: land shading, height, sea floor."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import numpy as np, cv2, glob, os
from scipy.fft import rfft2, irfft2, fftfreq, rfftfreq
C=ROOT+"cache"; B=ROOT+"cache/raw/mpl_toolkits/basemap_data"
RAMP=[(0,69,117,47),(30,60,150,55),(150,158,212,136),(350,231,202,167),(450,232,194,151),(900,218,178,105),(1000,193,155,82),(1600,172,151,36),(1650,157,136,30),(2300,139,120,22),(2400,123,103,15),(2800,123,84,33),(3100,113,77,24),(3660,146,93,17),(4700,156,145,143),(5000,172,150,154),(5800,225,215,220)]
def build():
    et=cv2.imread(f"{B}/etopo1.jpg"); sr=cv2.imread(f"{B}/shadedrelief.jpg"); h,w=et.shape[:2]
    # height from the colour of the elevation map (tone removed, so shading doesn't read as height)
    e=cv2.GaussianBlur(et,(0,0),1.3).astype(np.float32)[...,::-1]; s=e.sum(2,keepdims=True)+1; q=np.concatenate([e/s*900,s/3*.55],2)
    R=np.array(RAMP,np.float32); rs=R[:,1:].sum(1,keepdims=True); K=np.concatenate([R[:,1:]/rs*900,rs/3*.55],1); z=np.array([r[0] for r in RAMP],np.float32)
    num=np.zeros((h,w),np.float32); den=np.full((h,w),1e-9,np.float32)
    for k,v in zip(K,z): d=((q-k)**2).sum(2); g=np.exp(-d/(2*16.**2))+1e-7/(1+d); num+=g*v; den+=g
    H=num/den; sea=(e[...,2]>e[...,0]+18)&(e[...,2]>e[...,1]-12); H[sea]=0
    H=cv2.medianBlur(H.astype(np.float32),5); H=cv2.GaussianBlur(H,(0,0),1.6); H=cv2.resize(H,(w*2,h*2),interpolation=cv2.INTER_CUBIC)
    # fine shape: integrate the light and shade of the relief picture along the direction of its light
    L=cv2.cvtColor(sr,cv2.COLOR_BGR2LAB)[...,0].astype(np.float32); hp=L-cv2.GaussianBlur(L,(0,0),9); b=sr.astype(np.int16); land=(cv2.GaussianBlur(((b[...,0]-b[...,1])<8).astype(np.float32),(0,0),1)>.5)
    hp[~land]=0; hp=np.clip(hp,-38,38); F=rfft2(hp,workers=2); kx=rfftfreq(w*2)[None,:]; ky=fftfreq(h*2)[:,None]; D=2j*np.pi*(kx+ky)*.707
    k2=kx**2+ky**2; F=F*np.conj(D)/(np.abs(D)**2+(2*np.pi*.012)**2)*np.exp(-k2/(2*.17**2)); d=irfft2(F,s=hp.shape,workers=2).astype(np.float32); d-=cv2.GaussianBlur(d,(0,0),10); d[~land]=0
    m=land&(H>1500); d*=430/d[m].std(); d=np.clip(d,-1300,1700); base=cv2.GaussianBlur(np.maximum(H,0),(0,0),5); H=np.maximum(base+d*np.clip(base/2200,.10,1.15),0)*land
    np.save(f"{C}/height.npy",H.astype(np.float32)); np.save(f"{C}/shade.npy",np.clip(128+hp*2.6,0,255).astype(np.uint8)); np.save(f"{C}/land.npy",land)
    # sea floor: shape and depth
    Y=cv2.GaussianBlur(et,(0,0),.7).astype(np.float32); lum=Y@np.array([.11,.59,.30],np.float32); dep=np.clip((Y[...,1]-40)/190,0,1); sh=lum-cv2.GaussianBlur(lum,(0,0),7)
    np.save(f"{C}/seashade.npy",np.clip(128+sh*2.2,0,255).astype(np.uint8)); np.save(f"{C}/seadepth.npy",(dep*255).astype(np.uint8)); print(H.max(), np.percentile(H[land],[50,90,99]))
if __name__=="__main__": build()
