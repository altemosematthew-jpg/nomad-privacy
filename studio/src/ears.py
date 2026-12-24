"""What a listener hears: the words, when each one starts, and how lively the reading is."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import re,difflib,glob,numpy as np,sherpa_onnx,parselmouth
from scipy.signal import resample_poly
Z=ROOT+"models/ears"; _f=lambda k: next(f for f in sorted(glob.glob(f"{Z}/{k}-*.onnx")) if "int8" not in f)
rec=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=_f("encoder"),decoder=_f("decoder"),joiner=_f("joiner"),tokens=f"{Z}/tokens.txt",num_threads=2)
def to16(a,sr): a=np.asarray(a,np.float32); return a if sr==16000 else resample_poly(a,16000,sr).astype(np.float32)
def _run(x): s=rec.create_stream(); s.accept_waveform(16000,x); rec.decode_stream(s); return s.result
def hear(x,sr): return _run(np.concatenate([np.zeros(4800,np.float32),to16(x,sr),np.zeros(8000,np.float32)])).text.lower()
key=lambda w: re.sub(r"[^a-z0-9]","",w.lower())
def matched(a,sr,words):
    """How many of the script's words were heard."""
    h=[key(w) for w in _run(np.concatenate([to16(a,sr),np.zeros(8000,np.float32)])).text.split()]; return sum(m.size for m in difflib.SequenceMatcher(None,[key(w) for w in words],h,autojunk=False).get_matching_blocks())
def measure(a,sr,words,_=None):
    s=parselmouth.Sound(np.asarray(a,np.float64),sr); f=s.to_pitch_ac(time_step=.01,pitch_floor=60,pitch_ceiling=420,voicing_threshold=.5,octave_jump_cost=.55).selected_array["frequency"]; v=f>0; st=12*np.log2(f[v]/np.median(f[v])); return dict(pitch=round(float(np.median(f[v]))),rng=round(float(np.percentile(st,95)-np.percentile(st,5)),1),ok=f"{matched(a,sr,words)}/{len(words)}")
