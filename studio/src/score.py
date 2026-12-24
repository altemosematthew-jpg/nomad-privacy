"""An original score played by real recorded instruments (VSCO 2 Community Edition, public domain CC0), written to the beat of each reel."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import sys, json, glob, re, os
import numpy as np, soundfile as sf, soxr, subprocess
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; BPM=96; BEAT=60/BPM; V=ROOT+"assets/samples"; rng=np.random.default_rng(7)
PC=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def nm(n): m=re.match(r"([A-G])(#?)(-?\d)$",n); return 12*(int(m[3])+2)+PC[m[1]]+(m[2]=="#")   # the library calls middle C "C3"
def n2m(n): m=re.match(r"([A-G])([#b]?)(-?\d)$",n); return 12*(int(m[3])+1)+PC[m[1]]+dict([("#",1),("b",-1),("",0)])[m[2]]   # scientific pitch names for the writing below
INST=dict(cel=("Strings/Cello Section/spic",r"spic_([A-G]#?\d)_v(\d)_RR(\d)"),vla=("Strings/Viola Section/spic",r"spic_([A-G]#?\d)_v(\d)_rr(\d)"),vln=("Strings/Violin Section/Spic",r"Spic_([A-G]#?\d)_v(\d)_rr(\d)"),cbs=("Strings/Solo Contrabass/Spic",r"Spic_([A-G]#?\d)_v(\d)_rr(\d)"),
 celS=("Strings/Cello Section/susvib",r"susvib_([A-G]#?\d)_v(\d)_(\d)"),cbsS=("Strings/Solo Contrabass/SusVib",r"SusVib_([A-G]#?\d)_v(\d)_rr(\d)"),vlaS=("Strings/Viola Section/susvib",r"susvib_([A-G]#?\d)_v(\d)_(\d)"),vlnS=("Strings/Violin Section/susVib",r"susVib_([A-G]#?\d)_v(\d)()"),vlnT=("Strings/Violin Section/Trem",r"Trem_([A-G]#?\d)_v(\d)()"),
 hrn=("Brass/F Horn/sus",r"sus_([A-G]#?\d)_v(\d)_(\d)"),tbn=("Brass/Tenor Trombone/sus",r"sus_([A-G]#?\d)_v(\d)_(\d)"),pno=("Keys/Upright Nr1",r"UR1_([A-G]#?\d)_(f|mf|pp)_RR(\d)"),glk=("Percussion/Glock",r"medium_([A-G]#?\d)()()"))
_i,_c={},{}
def index(k):
    if k not in _i:
        d,p=INST[k]; o=[]
        for f in sorted(glob.glob(f"{V}/{d}/*.wav")):
            m=re.search(p,f)
            if m: v={"pp":1,"mf":2,"f":3}.get(m[2]) or int(m[2] or 1); o.append((nm(m[1])+(12 if k=="glk" else 0),v,int(m[3] or 1),f))
        _i[k]=o
    return _i[k]
def load(f,st=0.):
    q=(f,round(st,3))
    if q not in _c:
        x,sr=sf.read(f,always_2d=True); x=x.mean(1) if x.shape[1]==1 else x[:,:2]; x=x if x.ndim==2 else np.stack([x,x],1); x=soxr.resample(x,sr*2**(st/12),SR); e=np.abs(x).max(1); i=int(np.argmax(e>.02*e.max())); x=x[max(0,i-int(.004*SR)):]; _c[q]=x/np.abs(x).max()
    return _c[q]
_rr={}
def note(k,m,vel,dur=None,rel=.12):
    """One played note at a loudness 0..1; loud notes use the louder recordings."""
    L=index(k); vs=sorted({v for _,v,_,_ in L}); want=vs[min(len(vs)-1,int(vel*len(vs)))]; best=min(L,key=lambda a:(abs(a[0]-m),abs(a[1]-want))); P=[a for a in L if a[0]==best[0] and a[1]==best[1]]; j=_rr.get((k,m),0); _rr[(k,m)]=j+1; a=P[j%len(P)]; x=load(a[3],m-a[0]).copy()
    if dur: n=int((dur+rel)*SR); x=x[:n]; r=min(len(x),int(rel*SR)); x[-r:]*=np.linspace(1,0,r)[:,None]**1.5
    return x*vel**1.4
PERC=dict(bd=["VSCO 1 Percussion/drums/bass/bdrum_fff_1.wav","VSCO 1 Percussion/drums/bass/bdrum_fff_2.wav"],bdm=["VSCO 1 Percussion/drums/bass/bdrum_muted_fff_1.wav","VSCO 1 Percussion/drums/bass/bdrum_muted_fff_2.wav"],bds=["VSCO 1 Percussion/drums/bass/bdrum_mp_1.wav"],roll=["VSCO 1 Percussion/drums/bass/bdrum_roll_short_1.wav"],
 anvil=["Percussion/Anvil_Hit1_v2_Sum.wav"],tri=["Percussion/Triangle6-Hit_v2_rr1_Sum.wav"],clave=["VSCO 1 Percussion/varWood/claves_ff.wav"],click=["VSCO 1 Percussion/varWood/wood_click_ff_2.wav"],tick=["VSCO 1 Percussion/varWood/wood_click_pp_1.wav","VSCO 1 Percussion/varWood/wood_click_pp_2.wav"],slap=["VSCO 1 Percussion/varWood/slapstick2.wav"],gong=["VSCO 1 Percussion/varMetal/Gong/gong_hit_mf.wav"],scr=["VSCO 1 Percussion/varMetal/Gong/gong_scrape_1.wav"],snr=["Percussion/Snare2-HitSN_v5_rr1_Sum.wav","Percussion/Snare2-HitSN_v5_rr2_Sum.wav"],brake=["Percussion/BrakeDrum1_Hammer_v3_Sum.wav"],
 timD=["Percussion/Timpani/Timpani2_Hit_v4_rr1_Sum.wav","Percussion/Timpani/Timpani2_Hit_v4_rr2_Sum.wav"],timR=["Percussion/Timpani/Rolls/Timpani2_Roll_v5_rr1_Sum.wav"])
class Mix:
    def __init__(s,total,tail=2.5): s.n=int(total*SR); s.dry=np.zeros((s.n+int(tail*SR),2)); s.wet=np.zeros_like(s.dry)
    def add(s,x,beat,db=0,pan=0,send=-9,t=None):
        i=int((beat*BEAT if t is None else t)*SR)
        if i<0: x=x[-i:]; i=0
        if i>=len(s.dry): return
        x=x[:len(s.dry)-i]*10**(db/20); g=np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)])*1.19; s.dry[i:i+len(x)]+=x*g; s.wet[i:i+len(x)]+=x*g*10**(send/20)
    def out(s,rt=2.1):
        n=int(rt*1.15*SR); t=np.arange(n)/SR; ir=np.zeros((n,2))
        for lo,hi,k in ((40,250,1.05),(250,1200,1.),(1200,4500,.72),(4500,11000,.38)): w=rng.standard_normal((n,2)); ir+=sosfilt(butter(2,[lo,hi],"bp",fs=SR,output="sos"),w,axis=0)*np.exp(-6.9*t/(rt*k))[:,None]
        ir*=np.minimum(1,t/.018)[:,None]; ir/=np.sqrt((ir**2).sum(0)); w=np.stack([fftconvolve(s.wet[:,c],ir[:,c])[:len(s.dry)] for c in (0,1)],1); y=s.dry+w; y=sosfilt(butter(2,28,"hp",fs=SR,output="sos"),y,axis=0)
        y[:len(y)-s.n]+=0*y[s.n:][:len(y)-s.n]; f=int(.03*SR); z=y[:s.n].copy(); tl=y[s.n:]; m=min(len(tl),s.n); z[:m]+=tl[:m]*.55; z[-f:]*=np.linspace(1,0,f)[:,None]**.5; return z   # the last echo carries over into the first bar, so the loop has no gap
CH=dict(Dm=("D","A","F",0),Bb=("Bb","F","D",0),Gm=("G","D","Bb",0),A=("A","E","C#",0),F=("F","C","A",0),C=("C","G","E",0),Am=("A","E","C",0),Eb=("Eb","Bb","G",0))
def ost(M,b0,b1,ch,vel=.6,dens=2,ins=("cel","cbs"),swell=.0,db=-13,upper=True):
    """The engine under everything: low strings bouncing on the chord."""
    r,f,t,_=CH[ch]; lo=n2m(r+"2"); lo=lo if lo<=45 else lo-12; fi=n2m(f+"2"); fi=fi if fi>lo else fi+12; th=n2m(t+"3"); th=th if th<lo+20 else th-12; P=[lo,lo,lo+12,lo,fi,lo,th,fi] if dens==2 else [lo,lo,lo+12,lo,fi,lo,lo+12,lo,th,lo,fi,lo,lo+12,lo,fi,th]; st=1/dens; k=0; x=b0
    while x<b1-1e-6:
        u=(x-b0)/max(1e-6,b1-b0); ac=1. if abs(x%1)<1e-6 else .72; v=min(1,vel*ac*(1+swell*u)*rng.uniform(.93,1.05)); jit=rng.uniform(-.006,.006); M.add(note("cel",P[k%len(P)],v),x,db,-.25,-11,t=x*BEAT+jit)
        if "cbs" in ins and abs(x%1)<1e-6: M.add(note("cbs",lo-12 if lo-12>=28 else lo,v),x,db+1,.15,-12)
        if upper and dens==4 and (k%4 in (1,2,3)): M.add(note("vla",P[k%len(P)]+12,v*.8),x,db-3,.35,-9,t=x*BEAT+jit)
        x+=st; k+=1
def pad(M,b0,b1,ch,vel=.45,ins=("celS","cbsS"),db=-17,hi=False):
    r,f,t,_=CH[ch]; d=(b1-b0)*BEAT; lo=n2m(r+"2"); lo=lo if lo<=45 else lo-12; N=[]
    if "cbsS" in ins: N.append(("cbsS",lo-12 if lo-12>=28 else lo,.1))
    if "celS" in ins: N+=[("celS",lo,-.3),("celS",(n2m(f+"2") if n2m(f+"2")>lo else n2m(f+"3")),-.2)]
    if "vlaS" in ins: N+=[("vlaS",n2m(t+"4") if n2m(t+"4")<72 else n2m(t+"3"),.3),("vlaS",n2m(f+"4") if n2m(f+"4")<72 else n2m(f+"3"),.25)]
    if "hrn" in ins: N+=[("hrn",n2m(r+"3") if n2m(r+"3")<62 else n2m(r+"2"),.2),("hrn",n2m(t+"4") if n2m(t+"4")<69 else n2m(t+"3"),.3)]
    if "tbn" in ins: N+=[("tbn",lo if lo>=34 else lo+12,-.1),("tbn",n2m(f+"3") if n2m(f+"3")<60 else n2m(f+"2"),0)]
    if "vlnT" in ins: N+=[("vlnT",n2m(r+"5"),-.4),("vlnT",n2m(t+"5"),-.5)]
    if "vlnS" in ins: N+=[("vlnS",n2m(r+"5"),-.4),("vlnS",n2m(f+"5") if n2m(f+"5")<86 else n2m(f+"4"),-.45)]
    for k,m,p in N:
        x=note(k,m,vel,d,.35); a=int(min(.18,d*.2)*SR); x[:a]*=np.linspace(0,1,a)[:,None]; M.add(x,b0,db+(-3 if k in("vlnT","hrn") else 0),p,-7)
def hit(M,b,k,db=-9,pan=0,send=-8,t=None,cut=None):
    P=PERC[k]; x=load(f"{V}/{P[int(rng.integers(len(P)))]}"); x=x if cut is None else x[:int(cut*SR)]*np.linspace(1,0,min(len(x),int(cut*SR)))[:,None]**.6; M.add(x,b,db,pan,send,t)
def boom(M,b,db=-4): hit(M,b,"bd",db,0,-6); hit(M,b,"timD",db-3,.1,-7); n=int(1.6*SR); t=np.arange(n)/SR; f=36.7+30*np.exp(-t/.07); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.minimum(1,t/.006)*np.exp(-t/.48); M.add(np.stack([x,x],1),b,db-3,0,-40)
def swell(M,b0,b1,db=-15,ch="Dm"):
    """A rise into a scene: tremolo strings, a drum roll and air, cut dead on the beat."""
    d=(b1-b0)*BEAT; n=int(d*SR); e=np.linspace(0,1,n)[:,None]**2.2; r,f,t,_=CH[ch]
    for m,p in ((n2m(r+"5"),-.4),(n2m(f+"5") if n2m(f+"5")<86 else n2m(f+"4"),-.5)): x=note("vlnT",m,.95,d,.02)[:n]; M.add(x*e[:len(x)],b0,db+3,p,-6)
    x=load(f"{V}/{PERC['timR'][0]}")[:n]; M.add(x*e[:len(x)],b0,db+3,.1,-9); w=sosfilt(butter(2,[700,7000],"bp",fs=SR,output="sos"),rng.standard_normal((n,2)),axis=0); M.add(w/np.abs(w).max()*e,b0,db-3,0,-10)
def sea(M,b0,b1,db=-30):
    n=int((b1-b0)*BEAT*SR); t=np.arange(n)/SR; w=sosfilt(butter(2,[160,2400],"bp",fs=SR,output="sos"),rng.standard_normal((n,2)),axis=0); a=.55+.45*np.sin(2*np.pi*t/4.3+np.array([0,.8])[:,None]).T; f=int(.25*SR); g=np.minimum(1,np.minimum(np.arange(n),n-np.arange(n))/f)[:,None]; M.add(w/np.sqrt((w**2).mean())*.3*a*g,b0,db,0,-20)
def lufs(p):
    o=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",p,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr; g=lambda k: float(re.findall(k+r":\s+(-?[\d.]+)",o)[-1]); return g("I"),g("LRA"),g("Peak")
def master(x,out,target=-14.):
    """Loudness for phones: set the level, catch the peaks smoothly."""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    sf.write(out,x,SR,subtype="FLOAT"); y=x
    for _ in range(3):
        i,_,_=lufs(out); y=y*10**((target-i)/20); p=maximum_filter1d(np.abs(y).max(1),int(.006*SR)); g=np.minimum(1,.84/np.maximum(p,1e-9)); g=uniform_filter1d(np.minimum(g,uniform_filter1d(g,int(.05*SR))),int(.006*SR)); y=y*g[:,None]; sf.write(out,np.clip(y,-.89,.89),SR,subtype="FLOAT")
    y=np.clip(y,-.89,.89); sf.write(out,y,SR,subtype="PCM_24"); return lufs(out)
def under(music,voice,duck=9.,level=-15.):
    """Tuck the score under a narrator: lower overall, and lower again while someone is talking, with a dip where speech lives."""
    v=voice if voice.ndim==2 else np.stack([voice,voice],1); n=min(len(v),len(music)); v,m=v[:n],music[:n]; e=np.abs(v).max(1); a=np.zeros(n); b=int(.02*SR); fr=np.array([e[i:i+b].max() for i in range(0,n,b)]); on=fr>.03; g=np.zeros(len(fr)); s=0.
    ah=np.concatenate([on[4:],np.zeros(4,bool)])|on
    for i,o in enumerate(ah): s+= (float(o)-s)*(.35 if o else .07); g[i]=s
    a=np.interp(np.arange(n),np.arange(len(g))*b,g); mid=sosfilt(butter(1,[900,3800],"bp",fs=SR,output="sos"),m,axis=0); m2=m*10**(level/20)*(10**(-duck*a/20))[:,None]-mid*10**(level/20)*(10**(-duck*a/20)*.38*a)[:,None]; return v+m2
if __name__=="__main__":
    import librosa
    for k in INST:   # do the names match what is actually played?
        r=[]
        for m,v,_,f in index(k)[::max(1,len(index(k))//5)]:
            x=load(f)[:int(1.2*SR)].mean(1); y=soxr.resample(x,SR,16000); f0,vf,_=librosa.pyin(y,fmin=25,fmax=2500,sr=16000,frame_length=2048); q=np.nanmedian(f0); r.append(f"{m}:{(round(float(12*np.log2(q/440)+69),1) if q==q else None)}")
        print(k,len(index(k)),r)
