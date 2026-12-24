"""One man, one register: lines that jumped too high are performed again from a lower starting note."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import sys,re,pickle
from record import *
from ears import hear
def med(x):
    import parselmouth; f=parselmouth.Sound(np.asarray(x,np.float64),SR).to_pitch_ac(time_step=.01,pitch_floor=60,pitch_ceiling=420,voicing_threshold=.5,octave_jump_cost=.55).selected_array["frequency"]; return float(np.median(f[f>0]))
def cut(a,T_):
    e=np.sqrt(np.convolve(a**2,np.ones(240)/240,"same")); th=.02*np.percentile(e,98); z=np.where(e>th)[0]; a0=max(0,z[0]-int(.012*SR)); a1=min(len(a),z[-1]+int(.09*SR)); x=a[a0:a1].copy(); f=int(.005*SR); x[:f]*=np.linspace(0,1,f); f=int(.05*SR); x[-f:]*=np.linspace(1,0,f)**.7; return x,[[q,max(-.02,p-a0/SR)] for q,p in spread(T_)]
