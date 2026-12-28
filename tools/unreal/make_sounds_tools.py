"""Make the sounds for the hand tools. All synthesized. Usage: make_sounds_tools.py OUTPUT_FOLDER (needs numpy and scipy)."""
import numpy as np, sys, os
from scipy import signal
from scipy.io import wavfile
SR=48000; rng=np.random.default_rng(33); OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
def f(x,kind,hz,o=2): return signal.sosfilt(signal.butter(o,hz,kind,fs=SR,output="sos"),x)
def t(s): return np.arange(int(s*SR))/SR
def noise(s): return rng.standard_normal(int(s*SR))
def blank(s): return np.zeros(int(s*SR))
def at(y,x,s,g=1): i=int(s*SR); n=min(len(x),len(y)-i); y[i:i+n]+=x[:n]*g
def ring(fs,ds,s): return sum(np.sin(2*np.pi*q*t(s)+i)*np.exp(-t(s)/d)/(i+1)**.5 for i,(q,d) in enumerate(zip(fs,ds)))
def wrap(x,s): # blend the tail into the start so the loop has no seam
    k=int(s*SR); y=x[:-k].copy(); r=np.linspace(0,1,k); y[:k]=y[:k]*np.sqrt(r)+x[-k:]*np.sqrt(1-r); return y
def save(n,x,peak=.85):
    k=int(.01*SR); x=x/np.max(np.abs(x))*peak
    if "Loop" not in n: x[-k:]*=np.linspace(1,0,k)
    wavfile.write(f"{OUT}/{n}.wav",SR,(x*32767).astype(np.int16)); print(n,round(len(x)/SR,2))
# Fiberglass sections sliding out and locking
a=blank(.6)
for k in range(3): at(a,f(noise(.10),"band",[900,4200])*np.sin(np.pi*t(.10)/.10)*.3,.13*k); at(a,ring([620+90*k,1310+140*k,2500],[.03,.02,.012],.12),.10+.13*k,1)
save("S_Stick_Out",a,.5)
# The tester: five hard beeps for live, one soft low note for dead
b=blank(1.5)
for k in range(5): e=np.minimum(1,np.minimum(t(.13)/.004,(.13-t(.13))/.01)); at(b,(np.sign(np.sin(2*np.pi*2350*t(.13)))*.5+np.sin(2*np.pi*2350*t(.13)))*e,.24*k,1)
save("S_Tester_Live",f(b,"band",[900,7000]),.62)
d=blank(.7); at(d,np.sin(2*np.pi*620*t(.16))*np.sin(np.pi*t(.16)/.16),0,.8); at(d,np.sin(2*np.pi*465*t(.4))*np.exp(-t(.4)*9)*np.minimum(1,t(.4)/.01),.17,1); save("S_Tester_Dead",d,.4)
# Clamps going on: a clank, then the screw winding down tight
g=blank(1.3); at(g,ring([310,742,1290,2210],[.12,.09,.06,.03],.5),0,1); at(g,f(noise(.03),"high",1500)*np.exp(-t(.03)*150),0,.8)
for k in range(6): at(g,f(noise(.05),"band",[1400,5200])*np.sin(np.pi*t(.05)/.05),.32+.09*k,.35); at(g,ring([1900+70*k],[.015],.05),.35+.09*k,.35)
at(g,ring([260,610,1120],[.10,.07,.04],.4),.90,.9); save("S_Ground_On",g,.7)
h=blank(1.1)
for k in range(4): at(h,f(noise(.05),"band",[1400,5200])*np.sin(np.pi*t(.05)/.05),.08*k,.35)
at(h,ring([350,820,1400],[.09,.06,.04],.4),.34,1)
for k in range(9): at(h,f(noise(.05),"band",[250,1600])*np.exp(-t(.05)*60),.42+.055*k+rng.uniform(0,.02),.5) # cable landing in a heap
save("S_Ground_Off",h,.6)
# Chainsaw in wood. The engine sags and recovers as it bites.
L=2.4; x=t(L); hz=118+9*np.sin(2*np.pi*x*1.25)+4*np.sin(2*np.pi*x*3.3); ph=2*np.pi*np.cumsum(hz)/SR
w=signal.sawtooth(ph)+.55*signal.sawtooth(2.01*ph+1)+.35*np.sign(np.sin(.5*ph)); w=f(w,"band",[95,3600])+.5*f(noise(L),"band",[1500,7000])*(.75+.25*np.sin(ph))+.25*np.sin(.5*ph)
save("S_Saw_Loop",wrap(np.tanh(w*.9),.3),.62)
s=blank(.7); x=t(.65); ph=2*np.pi*np.cumsum(np.interp(x,[0,.12,.3,.65],[45,70,150,128]))/SR; at(s,f(signal.sawtooth(ph)+.5*signal.sawtooth(2.01*ph)+.4*noise(.65),"band",[95,3800])*np.interp(x,[0,.05,.5,.65],[0,1,.9,.2]),0); save("S_Saw_Start",np.tanh(s),.6)
# Squeezing the splicer: ratchet clicks
q=blank(1.2)
for b0 in(.02,.62):
    for k in range(8): at(q,ring([1500+60*k,2900,4800],[.012,.01,.006],.05),b0+.055*k,.7); at(q,f(noise(.02),"high",2000)*np.exp(-t(.02)*300),b0+.055*k,.4)
save("S_Crimp_Loop",q,.5)
# The late generator: two pulls of the cord, then it catches. And the other ending, where it does not.
def putt(y,s,g=1,hz=78): at(y,(np.sin(2*np.pi*hz*t(.05))+.6*f(noise(.05),"band",[150,1900]))*np.exp(-t(.05)*75),s,g)
def pull(y,s): at(y,f(noise(.32),"band",[500,2600])*np.sin(np.pi*t(.32)/.32)*(.6+.4*np.sign(np.sin(2*np.pi*34*t(.32)))),s,.5); [putt(y,s+.2+.07*k,.5-.1*k,60) for k in range(4)]
c=blank(3.0); pull(c,0); pull(c,.85); p=1.4; gap=.09
while p<2.9: putt(c,p,min(1,.5+(p-1.4))); p+=gap; gap=max(1/26,gap*.93)
save("S_Generator_Start",c,.6)
v=blank(3.4); pull(v,0); pull(v,.85); p=1.4; gap=.075
while p<2.15: putt(v,p,.9,74); p+=gap; gap=max(.045,gap*.9)
gap=.09
while p<2.8: putt(v,p,.8,55); p+=gap; gap*=1.5
at(v,f(noise(.4),"low",500)*np.exp(-t(.4)*10),2.75,2.4); save("S_Generator_Stall",v,.65)
