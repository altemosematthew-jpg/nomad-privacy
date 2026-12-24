"""Put a directed recording on the beat: trim, breathe, level, and write the word clock the pictures and the score follow."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import sys,json,pickle
import numpy as np,soundfile as sf
from scipy.signal import resample_poly
from booth import chain,breath,BEAT
SR=48000; A=ROOT+"work/audio/"
rms=lambda z: float(np.sqrt((z[np.abs(z)>.02*np.abs(z).max()]**2).mean()))
def trim(l,sr=24000,db=-27,tail=.085):
    x=l["x"]; e=np.sqrt(np.convolve(x**2,np.ones(480)/480,"same")); p=np.percentile(e,98); z=np.where(e>p*10**(db/20))[0][-1]; n=min(len(x),z+int(tail*sr)); y=x[:n].copy(); f=int(.075*sr); y[-f:]*=np.cos(np.linspace(0,np.pi/2,f))**2; return y,l["words"],z/sr
def lay(src,dst,beats,place,breaths=(),gain={},swap={}):
    """beats: scene lengths. place: line -> (scene, beats after its start). gain: dB by line. swap: line -> another recording's (file, line)."""
    get=lambda s: pickle.load(open(f"{ROOT}work/takes/{s}.pkl","rb")); L=get(src); [L.__setitem__(i,get(s)[j]) for i,(s,j) in swap.items()]
    N=[0]; [N.append(N[-1]+b) for b in beats]; out=np.zeros(int(N[-1]*BEAT*SR)+1,np.float32); W=[]
    for i,l in enumerate(L):
        y,w,z=trim(l); x=resample_poly(y,2,1).astype(np.float32); k,o=place[i]; t=(N[k]+o)*BEAT+.10; p=chain(np.concatenate([x/np.abs(x).max()*.55,np.zeros(int(.10*SR),np.float32)])); p=(p/rms(p)*.12*10**(gain.get(i,0)/20)).astype(np.float32); e=t+z
        if i in breaths: b=breath(.30+.05*(i%3),.12*10**(-24/20)); q=int((t-.03)*SR)-len(b); s0=max(0,-q); out[q+s0:q+len(b)]+=b[s0:]
        q=int(t*SR); m=min(len(p),len(out)-q); out[q:q+m]+=p[:m]; W.append(dict(start=round(t,3),end=round(e,3),text=l["text"],words=[[a,round(t+float(b),3)] for a,b in w]))
        assert e<N[k+1]*BEAT-.02,("too long for its scene",l["text"],round(e,2),N[k+1]*BEAT)
        if i: assert t>W[-2]["end"]+.12,("too close",l["text"],round(t,2),W[-2]["end"])
    out*=min(1,.7/np.abs(out).max()); sf.write(A+dst+".wav",out,SR); json.dump(dict(S=N,total=N[-1]*BEAT,lines=W),open(A+dst+".json","w"),indent=1); print(dst,"beats",N,"seconds",N[-1]*BEAT)
    for i,w in enumerate(W): print(f"{i:2d} scene {place[i][0]+1} {w['start']:6.2f}-{w['end']:5.2f} then {((W[i+1]['start'] if i+1<len(W) else N[-1]*BEAT)-w['end']):.2f}",w["text"])
def lengths(src):
    for i,l in enumerate(pickle.load(open(f"{ROOT}work/takes/{src}.pkl","rb"))): y,w,z=trim(l); print(i,"ends",round(z,2),"beats",round(z/BEAT,2),l["text"])
if __name__=="__main__": lengths(sys.argv[1])
