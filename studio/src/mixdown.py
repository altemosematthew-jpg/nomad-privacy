"""Shared finishing: score alone, and score tucked under the narrator, both at phone loudness."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import sys,json,re
from score import *
class Cue:
    def __init__(s,name): s.J=json.load(open(f"{ROOT}work/audio/{name}.json")); s.S=s.J["S"]; s.L=s.J["lines"]; s.name=name; s.M=Mix(s.J["total"])
    def t(s,i,word,k=0): return [t for x,t in s.L[i]["words"] if re.sub(r"[^a-z0-9']","",x.lower())==word][k]
    def finish(s,level=-10.5,duck=8.):
        A=ROOT+"work/audio/"; x=s.M.out(); print("music",master(x,A+s.name+"_music.wav",-14.)); v,_=sf.read(A+s.name+".wav"); mu,_=sf.read(A+s.name+"_music.wav"); n=min(len(v),len(mu)); g=v[:n]/np.abs(v).max()*.62; y=under(mu[:n],g,duck,level); print("voiced",master(y,A+s.name+"_mix.wav",-14.)); on=np.abs(g)>.02; r=lambda z: 20*np.log10(np.sqrt((z**2).mean())+1e-9); print("voice over music while talking, dB:",round(float(r(g[on])-r((y-np.stack([g,g],1))[on])),1))
