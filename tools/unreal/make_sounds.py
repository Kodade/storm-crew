"""Make Storm Crew's M1 sounds. Rain and the air conditioner start from public domain and CC0 recordings (see docs/ASSETS.md). Everything else is synthesized."""
import numpy as np, subprocess, sys, os
from scipy import signal
from scipy.io import wavfile
SR=48000; rng=np.random.default_rng(7); IN=sys.argv[1]; OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True)
def rec(f):
    b=subprocess.run(["ffmpeg","-loglevel","error","-i",f"{IN}/{f}","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(b,np.float32).astype(float)
def bp(x,lo,hi,o=2): return signal.sosfilt(signal.butter(o,[lo,hi],"band",fs=SR,output="sos"),x)
def lp(x,f,o=2): return signal.sosfilt(signal.butter(o,f,"low",fs=SR,output="sos"),x)
def hp(x,f,o=2): return signal.sosfilt(signal.butter(o,f,"high",fs=SR,output="sos"),x)
def t(s): return np.arange(int(s*SR))/SR
def loop(x,f=1.5):
    n=int(f*SR); w=np.sqrt(np.linspace(0,1,n)); w=w.reshape(-1,*([1]*(x.ndim-1))); y=x[:-n].copy(); y[:n]=x[:n]*w+x[-n:]*w[::-1]; return y
def save(n,x,peak=.8):
    x=x/np.max(np.abs(x))*peak; wavfile.write(f"{OUT}/{n}.wav",SR,(x*32767).astype(np.int16)); print(n,x.shape,round(len(x)/SR,2),"rms",round(20*np.log10(np.sqrt(np.mean(x**2))),1))
def noise(s): return rng.standard_normal(int(s*SR))
def pad(x,s): y=np.zeros(int(s*SR)); y[:min(len(x),len(y))]=x[:len(y)]; return y
def at(y,x,s,g=1): i=int(s*SR); n=min(len(x),len(y)-i); y[i:i+n]+=x[:n]*g
# Rain: two offset takes of the recording for width, plus low body and close drops on the hard hat
r=hp(rec("rain1.ogg"),60); n=20*SR; L=r[2*SR:2*SR+n]; R=r[23*SR:23*SR+n]
rain=np.stack([L/np.std(L),R/np.std(R)],1)
body=np.stack([lp(noise(20),400)+.0,lp(noise(20),400)],1); hiss=np.stack([bp(noise(20),1500,9000),bp(noise(20),1500,9000)],1)
rain=rain+.35*body/np.std(body)+.45*hiss/np.std(hiss)
for _ in range(420):
    d=np.exp(-t(.03)/rng.uniform(.002,.007))*np.sin(2*np.pi*rng.uniform(900,3800)*t(.03)); i=rng.integers(0,n-len(d)); p=rng.uniform(.2,.8); g=rng.uniform(.5,2.2); rain[i:i+len(d),0]+=d*g*(1-p); rain[i:i+len(d),1]+=d*g*p
save("S_Rain_Loop",loop(rain),.6)
# Wind: slow gusts
def gust(seed):
    q=np.random.default_rng(seed); x=q.standard_normal(26*SR); env=np.interp(np.arange(26*SR),np.linspace(0,26*SR,14),q.uniform(.25,1,14)); a=bp(x,90,420); b=bp(x,420,1100)*env**2*.5; return (a+b)*env
save("S_Wind_Loop",loop(np.stack([gust(1),gust(2)],1),3),.6)
# Thunder: rolling low rumble built from many delayed cracks
th=np.zeros(int(9*SR))
for _ in range(90):
    s=rng.gamma(2,1.0); 
    if s<8: at(th,lp(noise(.9),rng.uniform(60,240))*np.exp(-t(.9)*rng.uniform(3,8)),s,np.exp(-s*.45)*rng.uniform(.3,1))
th=th*np.minimum(1,t(9)/.08)*np.minimum(1,(9-t(9))/2); save("S_Thunder_Far",np.tanh(th/np.std(th)*.5),.85)
# Lever: ratchet creak on the way, then a heavy clunk with metal ring
def ring(fs,ds,s): return sum(np.sin(2*np.pi*f*t(s)+i)*np.exp(-t(s)/d)/(i+1)**.5 for i,(f,d) in enumerate(zip(fs,ds)))
cl=np.zeros(int(1.6*SR)); at(cl,np.sin(2*np.pi*(52*t(.5)+18*(1-np.exp(-t(.5)*22))))*np.exp(-t(.5)*9),0,1.6); at(cl,lp(noise(.12),1800)*np.exp(-t(.12)*45),0,1.0)
at(cl,ring([211,347,583,911,1423,2210],[.35,.28,.2,.14,.09,.05],1.4),0,.34); at(cl,ring([260,420,770,1300],[.12,.1,.07,.05],.6),.055,.3); at(cl,bp(noise(.05),900,5000)*np.exp(-t(.05)*90),.055,.5)
save("S_Lever_Slam",np.tanh(cl*1.5),.95)
cr=np.zeros(int(.7*SR))
for i,s in enumerate(np.linspace(.02,.62,13)): at(cr,ring([640+20*i,1180,2350,4100],[.012,.01,.007,.004],.06)+bp(noise(.06),1200,6000)*np.exp(-t(.06)*160),s,rng.uniform(.6,1))
at(cr,bp(noise(.7),180,700)*.25*np.sin(np.pi*t(.7)/.7),0); save("S_Lever_Ratchet",cr,.6)
# Arc: crackle as the blades meet
ar=np.zeros(int(.9*SR))
for _ in range(170):
    s=rng.exponential(.13)
    if s<.8: at(ar,hp(noise(.012),1500)*np.exp(-t(.012)*rng.uniform(200,700)),s,rng.uniform(.3,1.5)*np.exp(-s*3))
b=np.sign(np.sin(2*np.pi*120*t(.9)))*hp(noise(.9),800)*np.exp(-t(.9)*6)*.5; save("S_Arc",np.tanh(ar+b),.8)
# Surge: the line takes load, hum swelling up from nothing
T=t(4.0); f=60*(1-.35*np.exp(-T*2.2)); ph=2*np.pi*np.cumsum(f)/SR; su=sum(a*np.sin(k*ph+k) for k,a in((1,.8),(2,1),(3,.35),(4,.45),(6,.25),(8,.12),(10,.08)))
su*=np.minimum(1,T/.35)**1.5*np.exp(-np.maximum(0,T-1.0)*1.1); save("S_Power_Surge",np.tanh(su*.9),.8)
T=t(4.5); hu=sum(a*np.sin(2*np.pi*60*k*T+k) for k,a in((1,.5),(2,1),(3,.15),(4,.4),(6,.2),(8,.1),(12,.05)))*(1+.04*np.sin(2*np.pi*.5*T))+.05*bp(noise(4.5),100,900); save("S_Hum_Loop",loop(hu,.5),.5)
# Street light strike: tick, buzz, ping
sl=np.zeros(int(1.3*SR)); at(sl,ring([2900,4700,6900],[.03,.02,.01],.2),0,.8)
for s in(.0,.09,.16,.33,.40): at(sl,np.sign(np.sin(2*np.pi*120*t(.05)))*hp(noise(.05),2000)*.5+ring([3100,5200],[.01,.01],.05),s,.8)
at(sl,bp(np.sign(np.sin(2*np.pi*120*t(.9))),400,4000)*np.exp(-t(.9)*3.5),.40,.45); save("S_Lamp_Strike",sl,.6)
# House: relay thunk, then the fridge and TV coming alive
ho=np.zeros(int(1.4*SR)); at(ho,np.sin(2*np.pi*(80*t(.25)+12*(1-np.exp(-t(.25)*40))))*np.exp(-t(.25)*22),0,1.2); at(ho,bp(noise(.03),800,4000)*np.exp(-t(.03)*200),0,.7)
at(ho,ring([1318.5,1975.5],[.25,.3],1.0),.35,.10); at(ho,ring([1760,2637],[.3,.3],.8),.50,.10); save("S_House_On",ho,.7)
of=np.zeros(int(2.2*SR)); T=t(2.0); ph=2*np.pi*np.cumsum(120*np.exp(-T*.9))/SR; at(of,(np.sin(ph)+.5*np.sin(2*ph)+.3*np.sin(3*ph))*np.exp(-T*2.0),0,1); save("S_Power_Down",of,.8)
# Air conditioner: compressor start, from the recording
a=rec("ac.ogg"); s=a[4*SR:18*SR]/np.std(a[4*SR:18*SR]); save("S_AC_Loop",loop(s,2),.5)
# Neighbors cheering is not faked. Steps on wet road:
for k in range(4):
    st=np.zeros(int(.35*SR)); at(st,lp(noise(.08),500)*np.exp(-t(.08)*60),0,1.2); at(st,bp(noise(.22),1800,8000)*np.exp(-((t(.22)-.05)/.05)**2),.02,.35); at(st,bp(noise(.1),700,2500)*np.exp(-t(.1)*50),0,.5); save(f"S_Step_Wet_{k+1}",st,.5)
