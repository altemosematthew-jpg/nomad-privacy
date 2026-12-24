"""How natural a reading sounds, 1 to 5, from a model trained on listeners' scores (UTMOS22, MIT licence)."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import numpy as np,onnxruntime as ort
from scipy.signal import resample_poly
_s=None
def score(clips,sr):
    global _s
    if _s is None: o=ort.SessionOptions(); o.intra_op_num_threads=int(os.environ.get("VOICE_THREADS","2")); _s=ort.InferenceSession(ROOT+"models/judge.onnx",o,providers=["CPUExecutionProvider"])
    R=[]
    for x in clips:
        g=np.gcd(16000,sr); y=resample_poly(np.asarray(x,np.float32),16000//g,sr//g).astype(np.float32); y=np.concatenate([np.zeros(1600,np.float32),y/np.abs(y).max()*.7,np.zeros(1600,np.float32)]); n=len(y); y=np.concatenate([y,np.zeros(320 if ((n-400)//320+1)%2 else 0,np.float32)]); R.append(float(_s.run(None,{"wave":y[None]})[0].ravel()[0]))
    return R
