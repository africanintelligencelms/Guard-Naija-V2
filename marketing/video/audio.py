import numpy as np, wave, sys
SR=44100; T=60.0; n=int(SR*T); t=np.arange(n)/SR; out=np.zeros(n)
def env(t0,dur,att=.005,rel=None):
    e=np.zeros(n); i0=int(t0*SR); i1=min(n,int((t0+dur)*SR)); k=np.arange(i1-i0)/SR
    a=np.minimum(1,k/att); r=np.exp(-k/(rel or dur/4)); e[i0:i1]=a*r; return e
def add(sig,t0,dur,gain):
    global out; i0=int(t0*SR); m=min(len(sig),n-i0); out[i0:i0+m]+=sig[:m]*gain
rng=np.random.default_rng(7)
# drone 0-15
dm=(np.clip(t/3,0,1))*(1-np.clip((t-14.2)/0.8,0,1))*(t<15)
out+=dm*(0.22*np.sin(2*np.pi*55*t)+0.12*np.sin(2*np.pi*82.4*t)+0.05*np.sin(2*np.pi*110*t+np.sin(2*np.pi*.2*t)))
# phone buzz
for b in (0.5,0.85):
    k=np.arange(int(.28*SR))/SR; add(np.sign(np.sin(2*np.pi*150*k))*0.5*np.sin(np.pi*k/.28),b,.28,.18)
# ticks 9.5-13.8 accelerating
tt=9.5;step=.5
while tt<13.8:
    k=np.arange(int(.04*SR))/SR; add(np.sin(2*np.pi*2200*k)*np.exp(-k/.006),tt,.04,.25); tt+=step; step=max(.18,step*.9)
def boom(t0,g=1):
    k=np.arange(int(1.6*SR))/SR; f=40+60*np.exp(-k/.08); ph=2*np.pi*np.cumsum(f)/SR
    add(np.sin(ph)*np.exp(-k/.45)+rng.normal(0,1,len(k))*np.exp(-k/.03)*.3,t0,1.6,.75*g)
boom(15.2); boom(16.4)
# riser 19.2-20.3
k=np.arange(int(1.1*SR))/SR; f=200+1200*(k/1.1)**2; add(np.sin(2*np.pi*np.cumsum(f)/SR)*(k/1.1)**2*.5,19.2,1.1,.25)
boom(20.3,.9)
# talking drum 20.6-45
beat=.6; tt=20.6; i=0
while tt<45:
    acc=1 if i%4==0 else .65
    k=np.arange(int(.45*SR))/SR; f=(190 if i%4!=2 else 230)*(1-.35*(1-np.exp(-k/.12)))
    add(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-k/.13),tt,.45,.33*acc*min(1,(tt-20.6)/6+.5))
    if i%2==1: add(np.sin(2*np.pi*np.cumsum(f*1.5)/SR)*np.exp(-k/.07),tt+beat/2,.45,.12)
    tt+=beat; i+=1
# strings pad 21-46 (A minor), saw-ish softened
pad=np.zeros(n)
for fr in (110,130.81,164.81,220):
    pad+=sum(np.sin(2*np.pi*fr*h*t+h)/h for h in (1,2,3))*.06
pm=np.clip((t-21)/8,0,1)*(1-np.clip((t-45)/1.5,0,1))*(t<47)
out+=pad*pm*.9
# UI blips
def blip(t0,f=1320,g=.25):
    k=np.arange(int(.18*SR))/SR; add(np.sin(2*np.pi*f*k)*np.exp(-k/.05),t0,.18,g)
blip(30.2,880,.35); blip(31.6,1320); blip(35.4,660); blip(36.8,990); blip(40.8,1320); blip(46.1,1175)
for x in (46.4,46.7,47.0): blip(x,1568,.2)
# resolution 45-60 C major swell
ch=np.zeros(n)
for fr in (130.81,164.81,196.0,261.63,329.63):
    ch+=sum(np.sin(2*np.pi*fr*h*t+h*.7)/h**1.5 for h in (1,2,3))*.07
cm=np.clip((t-45)/5,0,1)*(1-np.clip((t-58.6)/1.4,0,1))
out+=ch*cm
k=np.arange(int(.3*SR))/SR; boom(57.0,.6)
out=np.tanh(out*1.1); out/=np.max(np.abs(out))*1.12
with wave.open(sys.argv[1],'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype(np.int16).tobytes())
