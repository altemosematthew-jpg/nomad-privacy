"""The narrator's microphone: a breath, a close and warm tone, a small room."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import numpy as np
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve,sosfiltfilt
SR=48000; BEAT=60/96; rng=np.random.default_rng(11)
def breath(sec=.34,gain=1.):
    """A short breath in: soft noise through an open mouth, rising then cut off just before the word."""
    n=int(sec*SR); x=rng.standard_normal(n); t=np.linspace(0,1,n); y=sum(g*sosfilt(butter(2,[lo,hi],"bp",fs=SR,output="sos"),x) for lo,hi,g in ((420,900,.5),(1200,2300,1.),(2900,4600,.62),(5200,8200,.22))); e=np.sin(np.pi*np.minimum(t*.78,1))**1.6*(1-np.clip((t-.90)/.10,0,1)); y=y*e; return (y/np.sqrt((y**2).mean())*gain).astype(np.float32)
def chain(x):
    """Close microphone: clear the rumble, a little warmth and air, two gentle levellers, a small room."""
    x=sosfilt(butter(2,70,"hp",fs=SR,output="sos"),x); lo=sosfilt(butter(1,[110,240],"bp",fs=SR,output="sos"),x); pr=sosfilt(butter(1,[2600,5200],"bp",fs=SR,output="sos"),x); mud=sosfilt(butter(1,[300,520],"bp",fs=SR,output="sos"),x); x=x+.26*lo+.16*pr-.14*mud
    ex=sosfilt(butter(2,3500,"hp",fs=SR,output="sos"),x); ex=np.tanh(ex*5)/5; ex=sosfilt(butter(2,8500,"hp",fs=SR,output="sos"),ex-sosfilt(butter(2,3500,"hp",fs=SR,output="sos"),x)*.98); x=x+1.1*ex
    for th,ra,at,re in ((.16,2.2,.006,.14),(.10,1.8,.03,.30)):
        env=np.abs(x); a1,a2=np.exp(-1/(at*SR)),np.exp(-1/(re*SR))
        g=_env(env.astype(np.float64),a1,a2); gain=np.where(g>th,np.maximum(g/th,1e-9)**(1/ra-1),1.); x=x*gain
    n=int(.11*SR); ir=rng.standard_normal(n)*np.exp(-np.arange(n)/(.024*SR)); ir=sosfilt(butter(2,[220,6200],"bp",fs=SR,output="sos"),ir); ir/=np.sqrt((ir**2).sum()); er=np.zeros(int(.03*SR)); [er.__setitem__(int(d*SR),g) for d,g in ((.0061,.5),(.0113,-.36),(.0187,.26),(.0264,-.2))]
    return x+fftconvolve(x,ir)[:len(x)]*10**(-27/20)+fftconvolve(x,er)[:len(x)]*10**(-19/20)
import ctypes
_C=ctypes.CDLL(ROOT+"src/fly.so"); _C.env.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_long,ctypes.c_double,ctypes.c_double]
def _env(e,a1,a2): e=np.ascontiguousarray(e,np.float64); o=np.empty_like(e); _C.env(e.ctypes.data,o.ctypes.data,len(e),a1,a2); return o
