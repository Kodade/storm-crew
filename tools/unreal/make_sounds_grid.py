"""Make the sounds for faults and repairs. All synthesized. Usage: make_sounds_grid.py OUTPUT_FOLDER (needs numpy and scipy)."""
import numpy as np, sys, os
from scipy import signal
from scipy.io import wavfile
SR=48000; rng=np.random.default_rng(21); OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
def f(x,kind,hz,o=2): return signal.sosfilt(signal.butter(o,hz,kind,fs=SR,output="sos"),x)
def t(s): return np.arange(int(s*SR))/SR
def noise(s): return rng.standard_normal(int(s*SR))
def blank(s): return np.zeros(int(s*SR))
def at(y,x,s,g=1): i=int(s*SR); n=min(len(x),len(y)-i); y[i:i+n]+=x[:n]*g
def ring(fs,ds,s): return sum(np.sin(2*np.pi*q*t(s)+i)*np.exp(-t(s)/d)/(i+1)**.5 for i,(q,d) in enumerate(zip(fs,ds)))
def save(n,x,peak=.85):
    k=int(.01*SR); x=x/np.max(np.abs(x))*peak
    if "Loop" not in n: x[-k:]*=np.linspace(1,0,k)
    wavfile.write(f"{OUT}/{n}.wav",SR,(x*32767).astype(np.int16)); print(n,round(len(x)/SR,2))
def buzz(s,hz=120): return np.sign(np.sin(2*np.pi*hz*t(s)))*f(noise(s),"high",900)
# A short on the main line: a crack, a deep boom that rolls away, and the buzz of the arc
b=blank(3.2); at(b,f(noise(.05),"high",800)*np.exp(-t(.05)*70),0,3); at(b,np.sin(2*np.pi*(38*t(1.6)+14*(1-np.exp(-t(1.6)*16))))*np.exp(-t(1.6)*3),.01,2.6)
at(b,f(noise(3),"low",420)*np.exp(-t(3)*1.9),.02,2.2); at(b,buzz(.45)*np.exp(-t(.45)*5),.02,.7); save("S_Line_Boom",np.tanh(b*.8),.95)
# A fuse going: gunshot-sharp, then the tube swinging down and clacking
p=blank(1.5); at(p,f(noise(.09),"high",500)*np.exp(-t(.09)*48),0,2.6); at(p,np.sin(2*np.pi*(85*t(.3)+16*(1-np.exp(-t(.3)*40))))*np.exp(-t(.3)*15),0,1.8); at(p,f(noise(.9),"band",[200,1400])*np.exp(-t(.9)*6),.02,.6)
for s,g in((.52,.35),(.68,.2),(.80,.12)): at(p,ring([900,1530,2700],[.05,.04,.02],.2),s,g)
save("S_Fuse_Pop",np.tanh(p),.9)
# A new fuse snapping home: slide, then a hard porcelain-and-brass clack
c=blank(.9); at(c,f(noise(.28),"band",[1200,5000])*np.sin(np.pi*t(.28)/.28)*.35,0); at(c,ring([1250,2140,3650,5200],[.07,.05,.03,.02],.4),.28,1); at(c,np.sin(2*np.pi*130*t(.12))*np.exp(-t(.12)*40),.28,1.1); at(c,f(noise(.03),"high",1500)*np.exp(-t(.03)*150),.28,.8); save("S_Fuse_In",c,.75)
# Chainsaw bite, wood cracking, then a palm hitting wet ground
w=blank(4.6); ph=2*np.pi*np.cumsum(np.interp(t(1.35),[0,.25,1.1,1.35],[70,135,118,60]))/SR; saw=signal.sawtooth(ph)+.6*signal.sawtooth(2.01*ph)+.5*noise(1.35); at(w,f(saw,"band",[110,4200])*np.interp(t(1.35),[0,.08,1.2,1.35],[0,1,.9,0]),0,.55)
for _ in range(34): s=1.15+rng.beta(1.6,2)*1.3; at(w,f(noise(.05),"band",[300,3200])*np.exp(-t(.05)*rng.uniform(70,160)),s,rng.uniform(.5,1.6))
at(w,f(noise(1.0),"band",[700,6000])*t(1.0)**2,1.7,.5); at(w,np.sin(2*np.pi*(44*t(.7)+8*(1-np.exp(-t(.7)*20))))*np.exp(-t(.7)*7),2.72,3); at(w,f(noise(1.4),"low",700)*np.exp(-t(1.4)*5),2.72,1.8); at(w,f(noise(1.2),"band",[1800,8000])*np.exp(-((t(1.2)-.12)/.2)**2),2.75,.7); save("S_Palm_Fall",np.tanh(w*.8),.9)
# A trampoline coming down. It is allowed to be funny.
m=blank(4.2); at(m,f(noise(.5),"band",[300,2500])*np.sin(np.pi*t(.5)/.5),0,.35)
def boing(hz,s,d): x=t(s); return (np.sin(2*np.pi*np.cumsum(hz*(1+.35*np.exp(-x*9)*np.sin(2*np.pi*11*x)))/SR)+.4*np.sin(2*np.pi*np.cumsum(2.7*hz*(1+.2*np.exp(-x*7)*np.sin(2*np.pi*13*x)))/SR))*np.exp(-x/d)
for s,g,h in((.98,1,92),(1.95,.62,110),(2.55,.35,128),(2.9,.2,140)): at(m,ring([173,291,466,812,1377,2290],[.5,.42,.3,.2,.12,.07],1.5),s,.6*g); at(m,boing(h,1.2,.42),s,.8*g); at(m,f(noise(.2),"low",600)*np.exp(-t(.2)*28),s,1.6*g)
save("S_Trampoline_Fall",np.tanh(m*.8),.85)
# Splicing a wire: two ratchet squeezes and a snap
q=blank(1.7)
for b0 in(.0,.6):
    for k in range(7): at(q,ring([1500+60*k,2900,4800],[.012,.01,.006],.05),b0+.055*k,.7)
at(q,ring([420,980,1760],[.08,.06,.04],.3),1.25,1); at(q,np.sin(2*np.pi*95*t(.15))*np.exp(-t(.15)*30),1.25,1.2); save("S_Splice",q,.7)
# A small generator: one-cylinder putter
L=4.0; g=blank(L); n=int(L*26)
for k in range(n): at(g,(np.sin(2*np.pi*78*t(.05))+.6*f(noise(.05),"band",[150,1900]))*np.exp(-t(.05)*75),k/26,1+.18*np.sin(2*np.pi*k/n*6)+.12*(k%2))
g+=.12*f(noise(L),"band",[200,2500]); save("S_Generator_Loop",g,.6)
# The generator dying: slower and slower, one last cough
e=blank(2.6); s=0; gap=1/26
while s<1.7: at(e,(np.sin(2*np.pi*74*t(.06))+.6*f(noise(.06),"band",[130,1600]))*np.exp(-t(.06)*60),s,1-s*.35); s+=gap; gap*=1.13
at(e,f(noise(.35),"low",500)*np.exp(-t(.35)*11),2.05,2.0); save("S_Generator_Stop",e,.7)
# Getting shocked: mains buzz through the chest, then ears ringing
z=blank(3.4); at(z,buzz(.38,60)*.9+np.sin(2*np.pi*60*t(.38))*1.8,0,1); at(z,np.sin(2*np.pi*42*t(.9))*np.exp(-t(.9)*5),.36,2.2); at(z,np.sin(2*np.pi*3400*t(3))*np.exp(-t(3)*1.3)*np.minimum(1,t(3)/.1),.38,.16); save("S_Shock",np.tanh(z),.9)
# Radio: key-up click and a breath of static before someone talks
r=blank(.34); at(r,f(noise(.26),"band",[500,3000])*np.exp(-t(.26)*9),.02,.5); at(r,ring([1400],[.012],.05),0,1); at(r,ring([1100],[.012],.05),.27,.7); save("S_Radio",r,.35)
