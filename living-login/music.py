# Composes the soundtrack. No samples: every sound is a sine wave or filtered noise.
# "python music.py" has a light beat, "python music.py piano" is only piano and pads.
# 14.5 s and 42.5 s, the two full turns of the arrow, both fall on the first beat of a bar.
import json,os,subprocess,sys,numpy as np
from scipy.signal import fftconvolve,butter,sosfilt
from scipy.io import wavfile
MODE=(sys.argv+['beat'])[1];SR=48000;D=54;N=SR*D;rng=np.random.default_rng(11);B=.7;BAR=2.8;T0=.5
ev=json.loads(subprocess.check_output(['node','-e',"eval(require('fs').readFileSync('film/plan.js','utf8'));console.log(JSON.stringify(EV))"]))
dry=np.zeros((N,2));wet=np.zeros((N,2))
f=lambda m:440*2**((m-69)/12)
T=lambda d:np.arange(int(d*SR))/SR
def put(x,t,g=1,pan=0,send=.3):
    i=int(t*SR)
    if i<0 or i>=N:return
    x=x[:N-i];s=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*g;dry[i:i+len(x)]+=s;wet[i:i+len(x)]+=s*send
def flt(x,lo=None,hi=None):
    if lo:x=sosfilt(butter(2,lo,'high',fs=SR,output='sos'),x)
    if hi:x=sosfilt(butter(2,hi,'low',fs=SR,output='sos'),x)
    return x
def ep(m,d,v=.6): # warm electric piano, slow tremolo
    t=T(d);mod=v*1.1*np.exp(-t*2.6);x=np.sin(2*np.pi*f(m)*t+mod*np.sin(2*np.pi*f(m)*t))+.10*v*np.sin(2*np.pi*f(m)*4*t)*np.exp(-t*9)
    return x*np.exp(-t*(.55+m*.006))*(1+.10*np.sin(2*np.pi*4.3*t))*np.minimum(t/.012,1)*np.minimum((d-t)/.25,1)
def piano(m,d,v=.6):
    t=T(d);x=0
    for h in range(1,7):x=x+np.sin(2*np.pi*f(m)*h*np.sqrt(1+.0004*h*h)*t+h)*np.exp(-t*(.9+.5*h+m*.006))*v**(h*.45)/h**1.8
    return x*np.minimum(t/.008,1)*np.minimum((d-t)/.25,1)
def pad(ms,d,cut):
    t=T(d);x=sum(np.sin(2*np.pi*f(m+e)*h*t+rng.random()*6)/h**1.4 for m in ms for e in(-.05,.05) for h in range(1,6))
    return flt(x,150,cut)*np.minimum(t/1.1,1)*np.minimum((d-t)/1.1,1)/len(ms)
def bass(m,d):t=T(d);return (np.sin(2*np.pi*f(m)*t)+.18*np.sin(4*np.pi*f(m)*t))*np.minimum(t/.03,1)*np.exp(-t*.5)*np.minimum((d-t)/.12,1)
def kick():t=T(.35);return np.sin(2*np.pi*(50*t+2*(1-np.exp(-t*28))))*np.exp(-t*10)*np.minimum(t/.003,1)
def rim():t=T(.16);return (flt(rng.normal(size=len(t)),700,3200)*.8+.4*np.sin(2*np.pi*420*t))*np.exp(-t*38)*np.minimum(t/.002,1)
def shaker():t=T(.1);return flt(rng.normal(size=len(t)),4500,9000)*np.minimum(t/.025,1)*np.exp(-t*45)
def tap(p):t=T(.05);return np.sin(2*np.pi*p*t)*np.exp(-t*120)*np.minimum(t/.002,1)+.25*flt(rng.normal(size=len(t)),800,3000)*np.exp(-t*150)
key=ep if MODE=='beat' else piano
# root, chord. Eight bars before anything repeats; the second time the top voice moves.
CH=[(41,[57,60,64,67]),(40,[55,59,62,67]),(38,[57,60,64,65]),(36,[55,59,62,64]),(41,[57,60,64,69]),(43,[59,62,64,69]),(45,[55,60,64,71]),(45,[57,60,64,67])]
MEL={1:[(1,76,2),(3,74,1)],3:[(1.5,72,1),(2.5,71,1.5)],5:[(0,76,1),(1,79,1),(2,81,2)],6:[(1,79,1),(2.5,76,1.5)],7:[(1,74,1),(2,72,2)],9:[(1,71,1),(2,74,2)],10:[(.5,77,1),(1.5,76,1),(2.5,72,1.5)],12:[(1,76,3)],13:[(2,74,1),(3,71,1)],14:[(0,72,3)],15:[(0,79,1),(1,83,1),(2,84,2)],16:[(.5,83,1),(1.5,79,2)],17:[(0,84,4)]}
bars=int(np.ceil((D-T0)/BAR))
for b in range(bars):
    t=T0+b*BAR;r,c=CH[b%8]
    if t>50.5:r,c=36,[55,59,64,67]                       # rest at the end
    full=14.4<t<30 or 42.4<t<48;last=t>50.5;left=D-t
    put(pad(c,min(BAR+1.2,left),900 if not full else 1400),max(t-.4,0),.05,0,.5)
    for i,m in enumerate(c):put(key(m,min(BAR+.6,left),.55),t+i*.022+rng.normal()*.004,.085,(i-1.5)*.28,.4)
    if not last and b%2:                                   # a light answer, only every other bar
        for i,m in enumerate((c[1],c[3])):put(key(m,1.6,.4),t+2.5*B+i*.02,.045,(i-.5)*.5,.45)
    if b>0:put(bass(r,min(BAR if not full else 1.9,left)),t,.12 if MODE=='beat' else .06,0,.05)
    if full and MODE=='beat':put(bass(r,.8),t+2.5*B,.08,0,.05)
    for bt,m,ln in MEL.get(b,[]):put(key(m,min(ln*B+1.6,D-t-bt*B),.5)+.25*piano(m,min(ln*B+1.6,D-t-bt*B),.4),t+bt*B,.085,.12,.6)
    if MODE=='beat' and 3<t<48 and not 31<t<36:
        for s in range(8):
            tt=t+s*B/2+(.045 if s%2 else 0)                # a little swing
            if s in((0,5) if full else (0,)):put(kick(),tt,.34,0,.03)
            if s in(2,6) and t>8:put(rim(),tt,.075 if s==2 else .06,.12,.35)
            if full:put(shaker(),tt,.028 if s%2 else .016,-.3,.15)
# the picture, kept far back
cnt={};P=[72,76,79,83,84,88]
for t,k,*a in ev:
    if k=='type':
        if 'code' in a[0]:
            cnt[a[0]]=cnt.get(a[0],-1)+1;put(ep(P[cnt[a[0]]],1.5,.35),t,.045,-.35+cnt[a[0]]*.14,.7)
        else:put(tap(420+rng.random()*160),t,.030,rng.random()*.6-.3,.15)
for h in(14.5,42.5):
    for i,m in enumerate((60,67,72,76,83)):put(ep(m,4,.45),h+i*.05,.06,(i-2)*.25,.8)
rt=T(2.6);ir=np.stack([flt(rng.normal(size=len(rt)),220,4200)*np.exp(-rt*2.5)*np.minimum(rt/.01,1) for _ in 'LR'],1);ir/=np.sqrt((ir**2).sum(0))
out=dry+.7*np.stack([fftconvolve(wet[:,k],ir[:,k])[:N] for k in(0,1)],1)
out=np.stack([flt(out[:,k],30,9500) for k in(0,1)],1);out=out+1.3*np.stack([flt(out[:,k],1100) for k in(0,1)],1);out=np.tanh(out/np.abs(out).max()*1.15)
fd=np.ones(N);k=int(2.4*SR);fd[-k:]=np.cos(np.linspace(0,np.pi/2,k))**2;fd[:4800]=np.linspace(0,1,4800)
out=out*fd[:,None]*.8;os.makedirs('output',exist_ok=True);wavfile.write('output/music.wav',SR,(out*32767).astype(np.int16))
