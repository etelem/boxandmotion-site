"""Sound for a styled Short: our own Courtside Breakbeat, muffled under the slow motion, plus made-from-scratch effects.
usage: sound.py <move> <quarters|comeback|streak> <bars> <out.wav> <count>"""
import os
MUSIC=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'music','courtside-breakbeat.mp3')
import numpy as np, sys
from scipy.signal import lfilter, butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR=44100; DUR=22.7; N=int(SR*DUR); rng=np.random.default_rng(4)
dry=np.zeros((N+SR*4,2)); wet=np.zeros_like(dry); mus=np.zeros_like(dry); mwet=np.zeros_like(dry)
def T(d): return np.arange(int(SR*d))/SR
def put(b,x,t,g=1,pan=0):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),len(b)-i); 
    if n<=0:return
    a=(pan+1)*np.pi/4
    b[i:i+n,0]+=x[:n]*g*np.cos(a)*1.3; b[i:i+n,1]+=x[:n]*g*np.sin(a)*1.3
def fx(x,t,g=1,pan=0,w=.15): put(dry,x,t,g,pan); put(wet,x,t,g*w,pan)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def nz(d): return rng.standard_normal(int(SR*d))
def ph(f): return 2*np.pi*np.cumsum(f)/SR
hz=lambda m:440*2**((m-69)/12)
# drums
def kick(g=1,f=48,d=.28,s=140): t=T(d*2.2); return np.tanh(1.6*np.sin(ph(f+s*np.exp(-t*38)))*np.exp(-t/d))*g
def clap(): 
    t=T(.3); e=sum(np.where(t>=k,np.exp(-(t-k)/.008),0) for k in(0,.011,.023))+np.where(t>.03,np.exp(-(t-.03)/.07),0); return bp(nz(.3),800,3500)*e*.7
def boom(d=1.6,f=34): t=T(d*2); return np.tanh(2*np.sin(ph(f+90*np.exp(-t*9)))*np.exp(-t/d*1.6))+lp(nz(d*2),300)*np.exp(-t/.25)*1.4
# synths
def saw(f,d,det=.004,n=3):
    t=T(d); return sum(2*((t*f*(1+det*(i-(n-1)/2))+rng.random())%1)-1 for i in range(n))/n
def pad(ms,d,cut=1500,a=.6):
    t=T(d); x=sum(saw(hz(m),d,.006,5) for m in ms)/len(ms); return lp(x,cut)*np.minimum(1,t/a)*np.minimum(1,(d-t)/a)
def bell(m,d=1.6): t=T(d); f=hz(m); return (np.sin(2*np.pi*f*t)*np.exp(-t/.5)+.4*np.sin(2*np.pi*f*3.0*t)*np.exp(-t/.15)+.2*np.sin(2*np.pi*f*5.4*t)*np.exp(-t/.06))*np.minimum(1,t/.002)
# sfx
def bounce(sz=1): t=T(.3*sz); f=95/sz**.7; return np.sin(ph(f+f*1.1*np.exp(-t*30/sz)))*np.exp(-t/.06/sz)*1.1+bp(nz(.3*sz),400,2200)*np.exp(-t/.012)*.7+np.sin(2*np.pi*640/sz*t)*np.exp(-t/.02)*.18
def swish(): t=T(.5); return bp(nz(.5),2200,9000)*(np.exp(-((t-.05)/.03)**2)+.8*np.exp(-((t-.16)/.07)**2))*.9
def whoosh(d=.4,a=400,b=3000,pk=.6):
    t=T(d); u=t/d; x=nz(d); y=0
    for i in range(6): c=a*(b/a)**(i/5); y=y+bp(x,c*.8,min(20000,c*1.3))*np.exp(-((u*1.0-(i+.5)/6)/.16)**2)
    return y*np.exp(-((u-pk)/.3)**2)*1.6
def riser(d,a=200,b=6000): t=T(d); u=t/d; return (lp(nz(d),7000)*u**2*.35+np.sin(ph(a*(b/a)**(u*.6)))*u**2*.18+saw(110,d)*0)*np.minimum(1,(d-t)/.02)
def glass(): 
    d=2.0;t=T(d);x=hp(nz(d),3500)*np.exp(-t/.12)*1.1
    for i in range(70):
        k=rng.random()**1.6*1.4; f=rng.uniform(2200,9500); n=int(k*SR); u=T(d-k)[:len(t)-n]; x[n:n+len(u)]+=np.sin(2*np.pi*f*u)*np.exp(-u/.05)*rng.uniform(.05,.28)
    return x
def clunk(): t=T(.8); return (np.sin(2*np.pi*70*t)*np.exp(-t/.12)*1.3+bp(nz(.8),700,3500)*np.exp(-t/.03)*1.2+np.sin(2*np.pi*523*t)*np.exp(-t/.2)*.12)
MOVE,ARC,BARS,OUT,CNT=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4],int(sys.argv[5])
S={'drive':dict(t0=19/30,bounce=[.80],step=[(.70,.5),(1.16,.7),(1.72,1)],squeak=[(.70,.95),(1.16,1.15),(1.73,.9)],hands=1.08),
   'pullup':dict(t0=19/30,bounce=[.80],step=[(.70,.5),(1.16,.7),(1.62,.9),(1.80,.7)],squeak=[(.70,.95),(1.62,1.15),(1.80,.9)],hands=1.08),
   'catch':dict(t0=19/30,bounce=[],step=[(.92,.8)],squeak=[(.93,1.05),(1.7,.9)],hands=1.22),
   'stepback':dict(t0=0,bounce=[.15,.86],step=[(1.74,.8)],squeak=[(.34,1),(.62,.9),(1.16,1.15),(1.74,.85),(1.8,1.1)],hands=1.42),
   'fadeaway':dict(t0=19/30,bounce=[.85],step=[(1.2,.8),(1.62,.9)],squeak=[(1.2,1.1),(1.45,.85),(1.64,1.2)],hands=1.12)}
CUT=MOVE.endswith('+cut'); MOVE=MOVE.replace('+cut','')
S['eurostep']={**S['drive'],'step':[(.70,.5),(1.16,1.2),(1.78,1.1)],'squeak':[(1.17,1.3),(1.42,.8),(1.79,.95)]}
STAY=MOVE in('drive','fingerroll','eurostep','floater','reverse')
S=dict(S.get(MOVE,S['drive']))   # every finish at the rim shares the drive's footwork
if CUT: S['bounce']=[]
import subprocess
B=.625; MK=6.25; OFF=17.07-MK
raw=subprocess.run(f"ffmpeg -loglevel error -ss {OFF} -t {DUR} -i '{MUSIC}' -ac 2 -ar {SR} -f f32le -",shell=True,capture_output=True).stdout
m=np.frombuffer(raw,np.float32).reshape(-1,2).astype(float)[:N]; m=np.pad(m,((0,N-len(m)),(0,0))); t=np.arange(N)/SR
muf=np.stack([lp(m[:,k],380) for k in(0,1)],1); w=np.interp(t,[0,2.45,2.57,4.95,6.15,6.24,6.25,9.3,9.42,11.7,11.86,11.875,30],[0,0,1,1,.7,.6,0,0,.85,.7,.5,0,0])[:,None]
music=(m*(1-w)+muf*1.1*w)*np.interp(t,[0,2.5,2.55,5.95,6.05,6.23,6.25,9.3,9.45,11.55,11.65,11.86,11.875,19.3,22.4,22.7],[1.4,1.4,1.0,1.0,.15,.05,1.35,1.3,1.1,1.1,.3,.15,1.35,1.25,.9,.5])[:,None]
def squeak(p=1): u=T(.13); return np.sin(ph(2100*p+800*np.sin(2*np.pi*u*8)))*np.exp(-u/.05)*.35
for a in S['bounce']: fx(bounce(1.1),a,1.15)
for a,p in S['squeak']: fx(squeak(p),a,.4,-.1)
for a,g in S['step']: fx(lp(kick(.8,60,.08,60),900),a,g)
fx(clap(),S['hands'],.32); fx(whoosh(.5,300,2400,.5),S['hands']-.25,.55,-.2); fx(whoosh(.4,200,1800,.5),2.1,.5)
X=2.5; R_=4.375; C=5.0
fx(whoosh(.55,250,6000,.5),X-.05,.9,0,.4); fx(boom(1.1,42),X,.8,0,.4); u=T(.5); fx(np.sin(ph(300*(9)**(u/.5)))*np.sin(np.pi*u/.5)*.12,X-.03,.9,0,.6)
fx(pad([31,43,50,55],3.9,500,.4),X,.5,0,.5)
for k in range(4): fx(kick(1,42,.16,30),X+k*B,.9*(k>0)); fx(kick(.7,42,.12,30),X+.175+k*B,.7*(k>0))
u=T(1.47); fx(np.sin(ph(140*(7.5)**(u/1.47)))*(u/1.47)**1.6*.16*(1+.4*np.sin(2*np.pi*18*u)),2.9,1,-.2,.5); fx(riser(1.47,200,5000),2.9,.45)
fx(bell(91,1.4),R_-.01,.4,.1,.8); fx(bp(nz(.12),2500,8000)*np.exp(-T(.12)/.03),R_,.6); fx(whoosh(.7,400,3500,.35),R_,.7,.2,.4)
fx(whoosh(1.25,200,1800,.8),C,.9,0,.3); fx(riser(1.25,250,5200),C,.7)
for k in range(2): fx(kick(.9,42,.16,30),C+k*B,.8)
if MOVE in('drive','reverse','eurostep'): fx(bounce(.62),MK-.625,.75); fx(bell(84,.5),MK-.62,.14,0,.4)   # off the glass
if MOVE=='dunk': fx(clunk(),MK-.02,1.5,0,.4); fx(boom(1.2,48),MK-.01,.9,0,.3)
fx(swish(),MK-.04,.8 if MOVE=='dunk' else 1.7,0,.35); fx(boom(1.6),MK,1.2,0,.35); fx(whoosh(.9,5000,300,.15),MK,.7)
hit=lambda a,g=1:(fx(kick(1.1,46,.2),a+.06,.8*g),fx(clap(),a+.06,.5*g))
SC=ARC=='scout'
for a in((MK+.12,MK+.43,7.56,9.44,11.31,14.6,15.22,15.84) if SC else (MK+.12,MK+.43,7.62,8.16,15-1.25,14.0625,14.375)): hit(a)
fx(whoosh(.3,300,3000),7.35,.6); LD=6.4 if MOVE=='floater' else 6.68; fx(bounce(1.3),LD if STAY else 7.52,.6);
if STAY: fx(lp(kick(.8,60,.08,60),900),LD,1.1); fx(squeak(.9),LD+.04,.3,-.1)   # he lands under the rim
if MOVE=='reverse': fx(whoosh(.5,250,4200,.5),3.7,.7,.2,.3)   # the cut to behind the glass
if MOVE=='dunk': fx(whoosh(.42,350,5200,.8),MK+.14,1.,0,.2)   # the ball coming at the lens
fx(whoosh(.4,2500,300),9.2,.6)
if SC:   # scouting report: the three steps, then his week
    fx(bell(79,1.),10.4,.3,.2,.4); fx(bell(88,1.4),13.74,.4,.1,.8); fx(whoosh(.7,400,3500,.35),13.75,.6,.2,.4); fx(whoosh(.35,300,3000),11.0,.5); fx(whoosh(.35,300,3000),14.1,.6)
elif ARC=='quarters':
    for i in range(BARS-1): z=9.375+.15+i*2.1/(BARS-1); fx(kick(.9,46,.14),z,.7); fx(clap(),z,.35); fx(bell(67+i*3,.9),z,.32,-.4+.8*i/max(1,BARS-2),.4)
elif ARC=='comeback':
    for i in range(CNT): fx(kick(.6,55,.08,40),9.475+i*.08,.45); fx(bell(55-i,.4),9.475+i*.08,.2,-.5+(i%3)*.5,.4)
    for k,(z,n) in enumerate(((.9375,72),(1.5625,76),(2.1,79))): fx(bell(n,1.),9.375+z,.4,0,.5); fx(kick(.9,46,.14),9.375+z,.7); fx(clap(),9.375+z,.4)
elif CNT:
    for i in range(CNT): z=9.475+i*1.9/CNT; fx(bell(60-i,.5),z,.3,-.5+(i%3)*.5,.4); fx(kick(.6,55,.08,40),z,.5)
fx(riser(.6,200,5000),11.27,.8); fx(boom(1.6),11.875,1.2,0,.4); hit(12.25,.8); fx(bell(86,1.6),11.875,.35,0,.6)
SC or fx(whoosh(.5,250,6000,.5),13.2,.8,0,.4); fx(boom(.7,46),16.875,.9); fx(clap(),16.95,.5); fx(clap(),17.2,.45); hit(17.5,.7); hit(17.78,.9)
fx(whoosh(.4,2500,300),19.2,.5); fx(whoosh(.4,300,2500,.8),22.25,.4)
n=int(SR*2.4); q=np.arange(n)/SR; I=np.stack([lp(rng.standard_normal(n),5000) for _ in range(2)],1)*np.exp(-q/.5)[:,None]; I/=np.sqrt((I**2).sum(0)); rv=np.stack([fftconvolve(wet[:,k],I[:,k])[:len(wet)] for k in(0,1)],1)
n0=int(S['t0']*SR); mx=np.tanh((music+(dry+rv)[:N]*.55)*.95); mx*=.9/np.max(np.abs(mx)); wavfile.write(OUT,SR,(mx[n0:]*np.minimum(1,np.arange(len(mx)-n0)/400)[:,None]*32767).astype(np.int16))
