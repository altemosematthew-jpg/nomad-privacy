"""A modern beat at 96, played on recorded congas, marimba, snare, shakers and strings, with a little synthesised low end and the sounds of paper."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import sys
from score import *
INST["mar"]=("Percussion/Marimba",r"Outrigger_([A-G]#?\d)_loud_()(\d+)")
W1="VSCO 1 Percussion/varWood/"; P1="Percussion/"
PERC.update(snr=[P1+f"Snare2-HitSN_v7_rr{i}_Sum.wav" for i in (1,2)],snrs=[P1+f"Snare2-HitSN_v3_rr{i}_Sum.wav" for i in (1,2)],rim=[W1+"slapstick_quiet1.wav",W1+"slapstick_quiet2.wav"],shk=[W1+f"maraca{i}.wav" for i in (1,2,3,4,5)],tbd=[W1+f"tambourine_down_{i}.wav" for i in (2,3,4,6)],qui=[P1+f"Quinto-HitN_v3_rr{i}_Sum.wav" for i in (1,2)],con=[P1+f"Conga-HitN_v3_rr{i}_Sum.wav" for i in (1,2)],tum=[P1+f"Tumba-HitN_v3_rr{i}_Sum.wav" for i in (1,2)],tap=[P1+f"Conga-Tap1_v1_rr{i}_Sum.wav" for i in (1,2)],
 slg=[P1+f"Sleighbells_Hit_v1_rr{i}_Mid.wav" for i in (1,2)],rat=[P1+"Ratchet1-Fast_v1_rr1_Sum.wav"],cow=[P1+f"Cowbell1_Hit_v2_rr{i}_Sum.wav" for i in (1,2)],crash=["Percussion/cymbal-crash1_mf_rr1.wav"],cym=["Percussion/susCymb1-cresc-Short_v1.wav"],srol=[P1+"Snare2-rollSN_v3_rr1_Sum.wav"],bell=[P1+"BellTree_Stroke2_v1_Sum.wav"],vib=[W1+"vibraslap1.wav"])
def st(x): return np.stack([x,x],1)
def kick(v=1.):
    n=int(.42*SR); t=np.arange(n)/SR; f=47+95*np.exp(-t/.028)+30*np.exp(-t/.09); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.145)*np.minimum(1,t/.0015); c=sosfilt(butter(2,[1800,6500],"bp",fs=SR,output="sos"),rng.standard_normal(n))*np.exp(-t/.0035)*.35; return st(np.tanh(1.6*x)*.8+c)*v
def snap(v=1.):
    n=int(.20*SR); t=np.arange(n)/SR; w=rng.standard_normal((n,2)); y=np.zeros((n,2))
    for d,g in ((0,.55),(.011,.7),(.021,1.)): k=int(d*SR); e=np.exp(-np.maximum(0,t-d)/.032)*(t>=d); y+=w*(e*g)[:,None]
    return sosfilt(butter(2,[900,5200],"bp",fs=SR,output="sos"),y,axis=0)*v*.55
def hat(v=1.,o=False):
    n=int((.22 if o else .055)*SR); t=np.arange(n)/SR; return sosfilt(butter(3,7000,"hp",fs=SR,output="sos"),rng.standard_normal((n,2)),axis=0)*np.exp(-t/(.07 if o else .013))[:,None]*v*.32
def sub(m,dur,v=1.):
    n=int((dur+.08)*SR); t=np.arange(n)/SR; f=440*2**((m-69)/12); e=np.minimum(1,t/.008)*np.where(t<dur,1,np.clip(1-(t-dur)/.08,0,1))*(.55+.45*np.exp(-t/.25)); x=np.sin(2*np.pi*f*t)+.30*np.sin(4*np.pi*f*t)+.10*np.sin(6*np.pi*f*t); return st(np.tanh(1.3*x)*.6*e)*v
BASSN=dict(Dm=38,Bb=34,Gm=31,A=33,F=29,C=36,Am=33,Eb=39)
SW=.045   # late sixteenths, in beats
def sx(b): f=round((b%1)*4)%4; return b+(SW if f in (1,3) else 0)
def beat(M,b0,b1,lv=0.,full=True,cong=True,hats=True):
    """Two-beat cell locked to the whole reel, so the backbeat never flips: kick, snap on two, congas answering in the gaps."""
    b=int(b0//2)*2; on=lambda x: b0-1e-6<=x<b1
    while b<b1:
        odd=((b//2)%2)==1; L=[("k",0,0),("s",1,0)]+([("k",.5,-5),("k",1.5,-3)] if odd else [("k",1.75,-6)]) if full else [("s",1,-4)]
        for k,o,g in L:
            if not on(b+o): continue
            if k=="k": M.add(kick(),sx(b+o),-13+lv+g,0,-30)
            else: M.add(snap(),b+o,-11+lv+g,.05,-13); hit(M,b+o,"snrs",-16.5+lv+g,-.05,-13)
        if hats:
            for i in range(8):
                if on(b+i/4): hit(M,0,"shk",(-21 if i%4==2 else -26)+lv+rng.uniform(-1,1),.38,-16,t=max(0,(sx(b+i/4)+rng.uniform(-.008,.008))*BEAT),cut=.12)
        if cong:
            for o,k,g in (((.75,"con",-1),(1.5,"tum",0),(1.75,"con",-3)) if not odd else ((.25,"qui",-4),(.75,"con",0),(1.25,"qui",-5),(1.75,"tum",-1))):
                if on(b+o): hit(M,0,k,-15.5+lv+g,-.32 if k!="qui" else -.12,-14,t=sx(b+o)*BEAT,cut=.4)
        b+=2
def bass(M,b0,b1,ch,lv=0.,busy=True):
    r=BASSN[ch]; b=b0; pat=((0,0,.55),(.75,0,.2),(1.5,12,.25),(2.5,7,.4),(3.25,0,.3),(3.75,-2 if ch!="A" else -1,.2)) if busy else ((0,0,1.6),(2.5,0,.9))
    while b<b1:
        for o,i,d in pat:
            if b+o<b1: d_=min(d,(b1-b-o))*BEAT; M.add(sub(r+i,d_),sx(b+o),-19+lv,0,-40); M.add(note("cbs",max(28,r+i),.62),sx(b+o),-11+lv,.06,-18)
        b+=4
SC_={"Dm":(62,65,69,72,74,77),"Bb":(58,62,65,69,70,74),"Gm":(58,62,67,70,74,79),"A":(57,61,64,69,73,76),"F":(57,60,65,69,72,77),"C":(60,64,67,72,76,79)}
def riff(M,b0,b1,ch,lv=0.,pat=(0,2,4,2,None,3,1,None,0,2,5,None,4,3,None,1),k="mar",tr=0,pan=.28):
    """A marimba figure in sixteenths with holes in it."""
    S=SC_[ch]; n=int((b1-b0)*4+1e-6)
    for i in range(n):
        q=pat[i%len(pat)]
        if q is None: continue
        M.add(note(k,S[q]+tr,.50+.16*(i%4==0)+rng.uniform(-.05,.05),.5),0,-10.5+lv,pan+.12*np.sin(i*1.9),-9,t=(sx(b0+i/4)+rng.uniform(-.006,.006))*BEAT)
def stab(M,b,ch,lv=0.,ins=("vln","vla","cel"),v=.75):
    r,f,t,_=CH[ch]; 
    for k,n,p in (("vln",n2m(r+"5"),-.4),("vln",n2m(t+"5"),-.35),("vla",n2m(f+"4"),.3),("cel",n2m(r+"3"),-.1)):
        if k in ins: M.add(note(k,n,v),b,-9.5+lv,p,-10)
def chop(M,b0,b1,ch,lv=0.):
    b=b0
    while b<b1: stab(M,sx(b+.5),ch,lv-4,v=.5) if b+.5<b1 else None; b+=1
# ---------- the sounds of paper, camera and air ----------
def whoosh(d=.45,f0=500,f1=3200,v=1.,pk=.62):
    n=int(d*SR); t=np.linspace(0,1,n); w=rng.standard_normal((n,2)); o=np.zeros((n,2)); K=10; fc=f0*(f1/f0)**t
    for i in range(K): c_=f0*(f1/f0)**((i+.5)/K); g=np.exp(-((np.log(fc/c_))/(np.log(f1/f0)/K*1.3+1e-9))**2); o+=sosfilt(butter(2,[c_*.72,min(c_*1.38,SR*.45)],"bp",fs=SR,output="sos"),w,axis=0)*g[:,None]
    e=np.where(t<pk,(t/pk)**2.2,((1-t)/(1-pk))**1.4); return o*e[:,None]*v*.8
def rip(d=.34,v=1.):
    n=int(d*SR); t=np.linspace(0,1,n); w=sosfilt(butter(2,[1300,9000],"bp",fs=SR,output="sos"),rng.standard_normal((n,2)),axis=0); g=np.repeat(rng.random(n//90+2)**2.2,90)[:n]; g=np.convolve(g,np.ones(60)/60,"same"); return w*(g*(np.minimum(1,t/.06)*(1-t)**.7))[:,None]*v*1.5
def flip(v=1.):
    n=int(.085*SR); t=np.linspace(0,1,n); return sosfilt(butter(2,[1800,8500],"bp",fs=SR,output="sos"),rng.standard_normal((n,2)),axis=0)*(np.sin(np.pi*t)**1.5)[:,None]*v*.8
def shutter(v=1.):
    n=int(.16*SR); y=np.zeros((n,2)); t=np.arange(n)/SR
    for d,g,f in ((0,1.,3400),(.055,.75,2500),(.062,.5,5200)): e=np.exp(-np.maximum(0,t-d)/.0055)*(t>=d); y+=sosfilt(butter(2,[f*.6,f*1.6],"bp",fs=SR,output="sos"),rng.standard_normal((n,2)),axis=0)*(e*g)[:,None]
    return y*v
def pop(v=1.,f=420):
    n=int(.07*SR); t=np.arange(n)/SR; return st(np.sin(2*np.pi*np.cumsum(f*(1+1.1*np.exp(-t/.010)))/SR)*np.exp(-t/.016)*np.minimum(1,t/.001))*v*.6
def drop(v=1.,f0=110,f1=34,d=1.3): n=int(d*SR); t=np.arange(n)/SR; f=f1+(f0-f1)*np.exp(-t/.16); return st(np.tanh(1.5*np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-t/.42)*np.minimum(1,t/.004))*v*.7
if __name__=="__main__":
    for n in ("B2","C4","F3"):
        x,sr=sf.read(f"{V}/Percussion/Marimba/Marimba_hit_Outrigger_{n}_loud_01.wav",always_2d=True); x=x.mean(1)[int(.03*sr):int(.5*sr)]; X=np.abs(np.fft.rfft(x*np.hanning(len(x)),1<<18)); f=np.fft.rfftfreq(1<<18,1/sr); print(n,"strongest",round(f[np.argmax(X)],1),"Hz; C3-convention says",round(440*2**((nm(n)-69)/12),1))
