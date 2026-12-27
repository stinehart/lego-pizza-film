"""Builds the whole soundtrack from scratch: score, jingle, sound effects, voices."""
import numpy as np, soundfile as sf, os, re, sys
from scipy.signal import fftconvolve, butter, sosfilt, resample_poly
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A=ROOT+'/audio/'; SR=44100; rng=np.random.default_rng(7)
SH=[(n,float(d)) for n,d in re.findall(r"@shot\('([^']+)',([\d.]+)",open(ROOT+'/src/film.py').read())]
T0={};t=0
for n,d in SH: T0[n[:2]]=t; t+=round(d*12)/12
FILM=t; BLACK=2.0; CRED=84.0; TOTAL=FILM+BLACK+CRED
N=int(TOTAL*SR); mix=np.zeros((N,2),np.float32); wet=np.zeros((N,2),np.float32)
def put(x,at,g=1,pan=0,rev=.0):
    i=int(at*SR); 
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; l=np.cos((pan+1)*np.pi/4)*1.2; r=np.sin((pan+1)*np.pi/4)*1.2
    s=(x[:,None]*np.array([l,r]) if x.ndim==1 else x)*g; mix[i:i+len(x)]+=s; 
    if rev: wet[i:i+len(x)]+=s*rev
tt=lambda d:np.arange(int(d*SR))/SR
def env(n,a=.005,r=.05,curve=1):
    e=np.ones(n); a=min(int(a*SR),n//2); r=min(int(r*SR),n//2)
    if a: e[:a]=np.linspace(0,1,a)
    if r: e[-r:]*=np.linspace(1,0,r)**curve
    return e
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,min(hi,SR*.49)],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
noise=lambda d:rng.standard_normal(int(d*SR))
mf=lambda m:440*2**((m-69)/12)
def saw(f,d,det=(0,),k=None):
    t_=tt(d); out=0
    for c in det:
        ff=f*2**(c/1200); ph=(np.cumsum(ff*np.ones(len(t_)))/SR+rng.random())%1; out=out+2*ph-1
    return out/len(det)
def voice(n): 
    x,sr=sf.read(A+n+'.wav'); return resample_poly(x,147,80)
def speed(x,s): return np.interp(np.arange(0,len(x)-1,s),np.arange(len(x)),x)
def sweep(f0,f1,d,p=1): t_=tt(d); f=f0*(f1/f0)**((t_/d)**p); return np.sin(2*np.pi*np.cumsum(f)/SR)
# ----- instruments
def pluck(m,d,br=.5,dec=.996):
    f=mf(m); L=int(SR/f); b=lp(rng.uniform(-1,1,L),2000+6000*br,1); out=np.empty(int(d*SR)); n=len(out); i=0; cur=b
    while i<n: e=min(L,n-i); out[i:i+e]=cur[:e]; i+=e; cur=dec*(.5*cur+.5*np.roll(cur,1))
    return out*env(n,.001,.05)
def strings(m,d,a=.25,r=.5,br=1800): x=saw(mf(m),d+r,(-9,-4,0,5,10)); return lp(x,br)*env(len(x),a,r)*.35
def brass(m,d,a=.06,r=.25):
    x=saw(mf(m),d+r,(-5,0,6)); e=env(len(x),a,r); return (lp(x,900)+.6*lp(x,2600)*e)*e*.4
def piano(m,d,v=.5):
    t_=tt(d+1.2); f=mf(m); x=sum(np.sin(2*np.pi*f*h*(1+.0004*h*h)*t_)*np.exp(-t_*(1.1+.55*h)*(f/260)**.4)/h**(1.7-.6*v) for h in range(1,9)); return x*env(len(t_),.003,.3)*v*.5
def choir(m,d,a=.6,r=.9):
    t_=tt(d+r); x=saw(mf(m)*(1+.004*np.sin(2*np.pi*5.1*t_)),d+r,(-8,0,7)); return (bp(x,500,900)+.7*bp(x,950,1300)+.3*bp(x,2400,3000))*env(len(t_),a,r)*.7
def kick(p=1): t_=tt(.3); return np.sin(2*np.pi*(48*t_+ 9*(1-np.exp(-t_*32))))*np.exp(-t_*11)*p
def boom(d=2.5,f=38): t_=tt(d); return (np.sin(2*np.pi*(f*t_+4*(1-np.exp(-t_*12))))*np.exp(-t_*2.2)+.35*lp(noise(d),180)*np.exp(-t_*3)*3)
def hat(d=.05): return hp(noise(d),7000)*np.exp(-tt(d)*70)*.4
def snare(): t_=tt(.2); return (bp(noise(.2),900,6000)*np.exp(-t_*22)+.5*np.sin(2*np.pi*190*t_)*np.exp(-t_*28))*.6
def sax(notes,g=1):
    """notes: (midi, beats start s, dur s); legato with scoops, vibrato, growl and breath"""
    end=max(s+d for _,s,d in notes)+.3; n=int(end*SR); f=np.zeros(n); e=np.zeros(n)
    for m,s,d in notes:
        i=int(s*SR); k=int(d*SR); t_=np.arange(k)/SR; f[i:i+k]=mf(m)*2**((-1.6*np.exp(-t_*16)+.28*np.sin(2*np.pi*5.2*t_)*np.clip((t_-.22)*3,0,1))/12); e[i:i+k]=np.maximum(e[i:i+k],env(k,.035,.09)*(1-.25*t_/max(d,.1)))
    f[f==0]=200; ph=np.cumsum(f)/SR; x=(2*(ph%1)-1)*.7+.3*np.sign(np.sin(2*np.pi*ph)); x=x*(1+.12*np.sin(2*np.pi*31*np.arange(n)/SR))
    y=lp(x,650)*.7+bp(x,900,1700)*.9+bp(x,2300,3300)*.35+bp(rng.standard_normal(n),1500,6000)*.05; e=lp(e,30,1); return y*e*g
def click(f=2600,d=.03): t_=tt(d); return (np.sin(2*np.pi*f*t_)+.6*np.sin(2*np.pi*f*1.51*t_)+rng.standard_normal(len(t_))*.5)*np.exp(-t_*200)
def snap(): x=np.zeros(int(.09*SR)); a=click(rng.uniform(1800,3200)); x[:len(a)]+=a; b=click(rng.uniform(900,1500),.05); x[900:900+len(b)]+=b*.8; return x
def step(p=1): t_=tt(.07); return (np.sin(2*np.pi*rng.uniform(150,210)*t_)*np.exp(-t_*60)+.6*bp(noise(.07),900,4000)*np.exp(-t_*110))*p
def ting(f=3000,d=.8): t_=tt(d); return sum(np.sin(2*np.pi*f*h*t_)*np.exp(-t_*(6+4*h))/h for h in(1,2.76,5.4))*.5
def whoosh(d,lo=300,hi=3000,peak=.5):
    n=noise(d); t_=tt(d)/d; e=np.exp(-((t_-peak)/.2)**2); return (lp(n,lo)*(1-e)+bp(n,lo,hi)*e)*e
def engine(d,rpm,load=.5):
    f=np.broadcast_to(rpm,(int(d*SR),)); ph=np.cumsum(f)/SR; x=((ph%1)**3*2-1)+.6*((ph*.5%1)**2*2-1)+.25*rng.standard_normal(len(f))*(np.sin(2*np.pi*ph)>.4); return np.tanh(lp(x,900)*1.6+bp(x,900,3200)*load)*.5
def screech(d): t_=tt(d); f=900+260*np.sin(2*np.pi*7*t_)*.2-300*t_/d; ph=np.cumsum(f+rng.standard_normal(len(t_))*160)/SR; return (np.sign(np.sin(2*np.pi*ph))*.3+bp(noise(d),900,2600)*.6)*env(len(t_),.03,.25)
def door_creak(d):
    t_=tt(d); r=18+26*np.sin(np.pi*t_/d)**2; p=np.cumsum(r)/SR; imp=(np.diff(np.floor(p),prepend=0)>0).astype(float); return (bp(imp,500,900,1)*14+bp(imp,1400,2100,1)*10)*env(len(t_),.05,.1)
def slam(): t_=tt(.7); return np.sin(2*np.pi*(70*t_+2*(1-np.exp(-t_*40))))*np.exp(-t_*12)*1.1+bp(noise(.7),200,2500)*np.exp(-t_*26)*1.2
def pant(k,rate=.42,g=1):
    out=np.zeros(int((k*rate+.4)*SR))
    for i in range(k):
        d=rate*.8; n=noise(d); x=(bp(n,500,1100)+.7*bp(n,1300,2400))*np.sin(np.pi*tt(d)/d)**1.5*(1 if i%2 else .7); j=int(i*rate*SR); out[j:j+len(x)]+=x
    return out*g
# ----- the jingle: "I love pizza pizza" rave, 140 bpm
def pitchto(x,m,d):
    """robot-rave vocal: excite the spoken word's spectrum envelope with a saw at the sung pitch"""
    n=int(d*SR); x=np.interp(np.linspace(0,len(x)-1,n),np.arange(len(x)),x); c=saw(mf(m),d,(-6,0,6))[:n]+.12*rng.standard_normal(n); y=0
    ed=np.geomspace(110,9000,19)
    for a,b in zip(ed,ed[1:]): e=lp(np.abs(bp(x,a,b)),35,1); y=y+bp(c,a,b)*e*(1+ (a>2500)*2)
    return y/np.abs(y).max()*.8+.35*x/np.abs(x).max()
def jingle(d):
    b=60/140; n=int((d+1)*SR); o=np.zeros(n)
    def P(x,t,g=1):
        i=int(t*SR); x=x[:max(0,n-i)]; o[i:i+len(x)]+=x*g
    nb=int(d/b)+1; ch=[57,53,60,55]; mel=[69,72,76,72,69,72,77,76,72,76,79,76,74,71,74,79]
    v1,v2,v3,v4=[voice('s'+c) for c in'1234']
    for k in range(nb):
        P(kick(),k*b,.95); P(hat(.07),k*b+b/2,.9); P(hat(),k*b+b/4,.4);P(hat(),k*b+3*b/4,.4)
        if k%2: P(snare(),k*b,.5)
        c=ch[(k//4)%4]
        for q in(.5,.75): P(lp(saw(mf(c-24),b*.22,(-5,5)),700)*env(int(b*.22*SR),.004,.03),k*b+q*b,.75)
        P(sum(lp(saw(mf(c+z),b*.4,(-12,0,12)),4200) for z in(0,3 if c==57 else 4,7,12))*env(int(b*.4*SR),.004,.1),k*b+b/2,.16)
        for q in range(4): P(lp(saw(mf(mel[(k*4+q)%16]+12),b*.2,(-7,7)),5200)*env(int(b*.2*SR),.003,.04),k*b+q*b/4,.2)
    for k in range(0,nb,8):
        for x,m,q,l in((v1,69,0,3),(v2,72,3.5,2.2),(v3,76,6,1.9)): P(pitchto(x,m,l*b),(k+q)*b,.75)
    return np.tanh(o*1.1)[:int(d*SR)]
# =============================================== score to picture
G=lambda s,o=0:T0[s]+o
# evening ambience under everything
amb=lp(noise(FILM),500)*.012; put(amb,0,1)
for k in range(int((FILM-T0['01'])/.62)):
    if rng.random()<.6:
        t_=tt(.34); x=np.sin(2*np.pi*4300*t_)*(np.sin(2*np.pi*27*t_)>0)*env(len(t_),.03,.1); put(x,T0['01']+k*.62+rng.random()*.1,.012,rng.uniform(-.8,.8),.4)
# 00 logo
for k in range(38): put(snap(),G('00',.15+k/38*2.6+.40),.22+.1*rng.random(),rng.uniform(-.6,.6),.3)
put(boom(3.2,34),G('00',3.15),.8,0,.5)
for m in(38,45,50,57,62,66): put(brass(m,1.7,.03,.7),G('00',3.15),.23,(m-52)/20,.6)
put(ting(2600,1.6),G('00',3.5),.12,.3,.9); put(lp(noise(3),900)*np.linspace(0,1,3*SR)**2,G('00',.15),.12)
# 01 wide + jingle far away
eng=engine(4,70+20*np.sin(tt(4)*.8)); put(lp(eng,350),G('01'),.10,-.7,.4)
for k,m in enumerate((45,52,57,60)): put(pluck(m,2.4,.4),G('01',.5+k*.55),.22,-.2+.1*k,.5)
# 02 radio
d2=6.5; put(lp(engine(d2,34+1.5*np.sin(tt(d2)*3)),260),G('02'),.30,0,.05)
def static(d): return bp(noise(d),500,5000)*(.6+.4*np.sin(tt(d)*37))*env(int(d*SR),.02,.05)
put(static(1.5),G('02'),.10); 
op=[(76,0,.45),(81,.45,.75)]
for m,s,dd in op: t_=tt(dd); f=mf(m)*2**(.6*np.sin(2*np.pi*6*t_)/12); ph=np.cumsum(f)/SR; x=2*(ph%1)-1; put((bp(x,700,1200)+.6*bp(x,2600,3300))*env(len(t_),.06,.1),G('02',1.5+s),.36)
for m in(57,61,64): put(bp(strings(m,1.0),300,3000),G('02',1.5),.2)
put(static(.22),G('02',2.68),.16); nw=voice('news'); put(bp(nw[:int(.92*SR)],350,3400),G('02',2.86),1.0); put(static(.85),G('02',3.78),.13); put(sweep(400,2600,.7),G('02',3.85),.03)
for a in(1.45,2.75,3.75,4.58): put(click(1500),G('02',a),.3)
# jingle continues over the arrival and dies when the boot lands
jend=G('04',.62); jl=jend-G('02',4.62); J=jingle(jl); radio=bp(J,300,5200); k1=int((G('03')-G('02',4.62))*SR); full=J.copy(); full[:k1]=radio[:k1]*1.1
n_=len(full); far=np.ones(n_); a0=k1; a1=k1+int(1.7*SR); far[a0:a1]=np.linspace(.22,.95,a1-a0); lo=lp(full,900); mixf=np.ones(n_); mixf[a0:a1]=np.linspace(.15,1,a1-a0); full=(full*mixf+lo*(1-mixf))*far
put(full,G('02',4.62),.52,0,.08)
st=J[-int(.35*SR):]; sl=np.interp(np.cumsum(np.linspace(1,0.02,int(.7*SR))),np.arange(len(st)),st); put(sl*env(len(sl),.001,.15),jend,.5)
# 03 arrival
r=np.interp(tt(3.2),[0,1.4,2.0,2.6,3.2],[95,170,120,60,36]); put(engine(3.2,r,.9)*np.interp(tt(3.2),[0,1.5,2.6,3.2],[.15,1,.9,.5]),G('03'),.42,.1,.1); put(screech(.95),G('03',1.85),.42,.15,.2); put(whoosh(.5),G('03',2.1),.4)
for k in range(9): put(snap(),G('03',2.05+k*.07),.2,rng.uniform(-.5,.5),.2)
put(lp(engine(1.3,36+2*np.sin(tt(1.3)*9)),500),G('03',3.2),.3); put(lp(engine(1.0,36),500)*np.linspace(1,.5,SR),G('04'),.25); put(np.sin(tt(.6)*2*np.pi*np.linspace(60,20,int(.6*SR)))*env(int(.6*SR),.01,.4),G('04',1.0),.2)
put(step(1.4),G('04',.73),.9,0,.2); put(boom(.8,55),G('04',.74),.35); put(step(),G('04',1.75),.4); put(step(),G('04',2.08),.5)
for k in range(5): put(ting(4200+300*k,.25),G('04',.76+k*.05),.05,.3)
# 05-10 lazy spaghetti surf guitar
def twang(m,d): x=pluck(m,d,.9,.9975); t_=tt(d); return x[:len(t_)]*(1+.45*np.sin(2*np.pi*6.5*t_))
g0=G('05'); riff=[(40,0,1.2),(47,.6,1),(52,1.2,1.4),(55,1.8,.8),(54,2.1,.8),(52,2.4,1.6),(47,3.3,.8),(50,3.6,1),(52,4.2,1.8)]
for m,s,d in riff: put(twang(m,d),g0+s,.5,-.15,.55)
for k in range(5): put(lp(kick(.8),200),g0+k*1.2,.35); put(ting(5200,.3),g0+.6+k*1.2,.05,.4,.4)
put(whoosh(.35,400,2500),G('05',.6),.12); put(snap(),G('05',2.0),.2); put(click(3500),G('05',4.55),.5); put(whoosh(.45,600,6000,.3),G('05',4.55),.6,.4,.3)
put(sweep(500,2600,1.5,.7)*env(int(1.5*SR),.05,.5),G('06',.1),.10,.4,.6); put(whoosh(1.5,500,5000,.2),G('06',.05),.5,.3,.3); put(ting(3600,.7),G('06',1.5),.22,.5,.9); put(lp(boom(1.6,50),160),G('06',1.62),.6,.4,.6)
put(ting(1500,.12),G('07',.45),.10); put(bp(noise(.4),1500,5000)*env(int(.4*SR),.1,.2),G('07',.42),.12); put(voice('mar_hm'),G('07',2.25),.8,0,.1); put(bp(noise(.25),1500,5000)*env(int(.25*SR),.05,.1),G('07',2.95),.14)
for k,m in enumerate((40,43,47,46)): put(pluck(m,.5,.3),G('07',.3+k*.42),.35,.1,.3)
for n,a in(('mar_c1',.02),('mar_c2',1.12),('mar_c3',1.98),('mar_c4',2.95),('mar_tip',4.02)): put(voice(n),G('08',a),.85,0,.08)
for k in range(6): put(bp(noise(.13),2500,9000)*env(int(.13*SR),.02,.08),G('08',k*.75+.05),.16,-.2); put(step(.4),G('08',k*.75+.7),.25,.1)
for k in range(17): put(ting(rng.uniform(2800,5200),.3),G('09',.08+k*.145+rng.random()*.04),.12+.06*rng.random(),.2+.2*rng.random(),.2)
for k in range(8): put(pluck((40,47,45,47)[k%4],.5,.5),G('09',k*.42) if k<6 else G('10',(k-6)*.42),.3,-.2,.3)
put(lp(engine(2.6,33),320),G('09'),.12,.4); put(lp(engine(4,33),260),G('10'),.10,.5)
for k in range(9): put(step(1.15 if k%2 else .7),G('10',.12+k*.4247+(.09 if k%2 else 0)),.4,.5-k*.1,.12)
wh=[(64,.3,.3),(67,.6,.25),(71,.85,.5),(69,1.5,.25),(67,1.75,.25),(64,2,.6),(67,2.8,.3),(69,3.1,.7)]
for m,s,d in wh: t_=tt(d); put(np.sin(2*np.pi*np.cumsum(mf(m+12)*(1+.008*np.sin(2*np.pi*6*t_)))/SR)*env(len(t_),.04,.08)+.03*noise(d)[:len(t_)],G('10',s),.09,.3-s*.1,.3)
# 11-14 the slow jam, cut dead by the pizza
sx=G('11'); hit=G('14',2.7); b=60/72
sn=[(62,.1,.35),(65,.45,.35),(67,.8,.3),(69,1.1,1.5),(72,2.75,.3),(74,3.05,.9),(72,4.0,.35),(69,4.35,1.2),(67,5.7,.3),(69,6.0,.25),(67,6.25,.3),(65,6.55,.4),(62,6.95,1.5),(69,8.6,.3),(72,8.9,.3),(74,9.2,.4),(77,9.6,1.7),(76,11.4,.3),(74,11.7,.35),(72,12.05,.35),(74,12.4,2.4),(77,14.9,.25),(79,15.15,.25),(81,15.4,1.6)]
L=hit-sx; S=sax([(m,s,min(d,L-s)) for m,s,d in sn if s<L]); put(S[:int(L*SR)],sx,.55,-.05,.5)
ch=[(50,53,57,60),(43,53,59,62),(48,52,55,59),(45,49,55,59)]
for k in range(int(L/(b*4))+1):
    c=ch[k%4]
    for m in c[1:]:
        d=min(b*4,L-k*b*4); 
        if d>.2: x=strings(m,d,.3,.05,1300); put(x,sx+k*b*4,.22,(m-57)/8,.4)
    for q,mm in((0,c[0]-12),(1.5,c[0]-12),(2,c[0]-5),(3.5,c[0]-1)):
        s=(k*4+q)*b
        if s<L-.1: t_=tt(min(.8,L-s)); put(np.sin(2*np.pi*mf(mm)*t_)*np.exp(-t_*2)*env(len(t_),.01,.05)+.3*np.sin(4*np.pi*mf(mm)*t_)*np.exp(-t_*4),sx+s,.5)
for k in range(int(L/b*2)):
    s=k*b/2+(b*.08 if k%2 else 0)
    if s<L: put(hat(.09),sx+s,.16,.3,.1); 
    if k%4==2 and s<L: put(snare(),sx+s,.22,0,.5)
    if k%4==0 and s<L: put(kick(.8),sx+s,.45)
for k in range(9): put(ting(2200*2**(k*2/12),1.),G('12',.2)+k*.045,.035,k/9-.5,.8)
for k in range(4): put(step(.8),G('11',.3+k*.85),.35,-.4+k*.25,.3)
put(speed(voice('bob_wow'),.62),G('13',1.3),.7,0,.35); put(whoosh(2.6,120,700,.6),G('14'),.35)
t_=tt(.45); scr=bp(noise(.45),600,4200)*np.abs(np.sin(2*np.pi*(3+9*t_)*t_))*env(len(t_),.01,.1); put(scr,hit-.05,.5); put(slam(),hit,.7,0,.2)
for k in range(10): put(snap(),hit+.02+k*.03,.3,rng.uniform(-.7,.7),.2)
put(step(1.2),hit+.6,.4); put(step(.8),hit+.95,.25)
# 15-18
put(click(1200),G('15',.28),.5); put(door_creak(.9),G('15',.32),.5,0,.3)
for k in range(5): put(step(.6),G('15',.75+k*.17),.25)
for m,s in((52,1.7),(53,2.2),(52,2.7)): put(pluck(m,.5,.3),G('15',s),.4,0,.4)
for k in range(10): put(step(.9 if k%2 else .6),G('16',.1+k*.392+(.08 if k%2 else 0)),.28,.1+k*.03,.15)
for k,m in enumerate((40,43,45,46,47,43,40)): put(pluck(m,.6,.4),G('16',.1+k*.5),.3,-.2,.35)
put(voice('mar_whoa'),G('17',.12),1.0,0,.12)
for k in range(17): put(step(1),G('18',.27+k*.064),.35,-.6+k*.07,.1); put(pluck(52+k%2*3,.09,.9),G('18',.27+k*.064),.25)
put(screech(.35),G('18',1.33),.28,.1); put(whoosh(1.2,300,2500,.7),G('18',.2),.35)
# 19 hey baby
for m,s in((45,0),(52,.35),(57,.7),(61,1.05)): put(pluck(m,1.8,.5),G('19',s),.3,-.2,.4)
put(voice('bob_hey'),G('19',1.42),1.25,-.05,.12); put(ting(3400,.8),G('19',3.3),.14,-.1,.7); put(click(2400),G('19',2.95),.5)
# 20 turn: drone, music box, slowing down
D=G('24')-G('20'); t_=tt(D); dr=sum(np.sin(2*np.pi*f*t_+3*np.sin(2*np.pi*.11*t_*k))/k for k,f in enumerate((49,51.9,73.6,98.6),1)); put(lp(dr+saw(36.7,D,(-14,9))*.8,260)*np.linspace(.15,1,len(t_))*env(len(t_),.8,.02),G('20'),.30,0,.3)
for k,(m,s) in enumerate(((81,.5),(80,1.0),(76,1.55),(72,2.15),(81,2.9),(80,3.7),(75,4.6),(74,5.6))): put(ting(mf(m)*1.0,1.6)*.8+ting(mf(m)*1.01,1.6)*.4,G('20',s),.20,(-1)**k*.35,.8)
for k in range(5): put(door_creak(.4),G('20',1.3+k*.85),.10,.2,.5); put(step(.5),G('20',1.5+k*.8),.2,.2,.3)
def clus(at,d,g,ms=(74,75,77,78,81)):
    for m in ms: x=strings(m,d,.02,.4,4200); put(x*(1+.5*np.sin(2*np.pi*13*np.arange(len(x))/SR)),at,g,(m-78)/5,.5)
clus(G('20',5.55),1.3,.10); put(boom(2,42),G('20',5.5),.5,0,.4)
put(voice('bob_uh'),G('21',.95),1.0,-.05,.1); put(ting(900,.2),G('21',.72),.08)
# 22 head spin
for a,bb in((.5,1.1),(1.4,2.2),(2.35,2.6),(2.6,3.4),(3.6,4.0),(4.1,4.9)):
    d=bb-a; put(door_creak(d),G('22',a),.45,0,.35)
    for k in range(int(d/.055)): put(click(rng.uniform(1200,1900)),G('22',a+k*.055),.22,.1,.2)
th=np.interp(tt(4.6),[0,1,2,3,4,4.6],[330,392,349,466,440,622]); f=th*(1+.022*np.sin(2*np.pi*6.2*tt(4.6))); put(np.sin(2*np.pi*np.cumsum(f)/SR)*env(int(4.6*SR),.6,.1),G('22',.4),.13,.2,.7)
for k in(0,2,5): put(np.sign(np.sin(2*np.pi*120*tt(.07)))*env(int(.07*SR),.002,.02)+hp(noise(.07),3000)*.5,G('22',5.25+k/12),.28,0,.3)
put(np.sin(2*np.pi*60*tt(1.7))*.5+lp(saw(60,1.7,(0,7)),700)*np.linspace(.2,1,int(1.7*SR)),G('22',5.67),.35); clus(G('22',5.67),1.0,.12,(62,63,68,69,74)); put(boom(2,40),G('22',5.67),.7,0,.4)
put(voice('mar_ah'),G('23',.4),.95,0,.2); clus(G('23',.4),1.0,.09,(80,81,83,84))
# 24 gobble
g=G('24'); ro=np.tanh((lp(saw(1,1,(0,)),100)*0+lp(noise(1.0),700)*2+saw(np.interp(tt(1.0),[0,.3,.6,1],[60,110,85,45]),1.0,(-30,0,40)))*2.4)*env(SR,.15,.2); put(ro,g+.55,.55,.1,.25); put(whoosh(.5,200,3000,.7),g+.65,.8); put(voice('bob_ah'),g+.62,1.0,-.2,.1)
hush=int((g+1.17)*SR); mix[hush-60:hush+int(.02*SR)]*=.2
put(slam(),g+1.17,1.2,0,.2); put(snap(),g+1.17,1.2); put(boom(1.4,36),g+1.18,.9)
for a in(1.42,1.58,1.72): put(snap(),g+a,.5); put(step(1.3),g+a,.5)
put(sweep(300,70,.35)*env(int(.35*SR),.02,.1),g+1.95,.5); put(sweep(180,420,.16)*env(int(.16*SR),.01,.05),g+2.28,.3)
for k in range(14): put(step(.6),g+1.35+k*.09,.16,-.3-k*.04,.2)
# 25 blank again
put(sweep(900,60,.7)*env(int(.7*SR),.01,.2),G('25',.5),.16,0,.3)
t_=tt(.55); bf=np.interp(t_,[0,.12,.4,.55],[85,120,78,60]); p=np.cumsum(bf*(1+.08*rng.standard_normal(len(t_))))/SR; bu=((p%1)*2-1); put((bp(bu,250,700)+.8*bp(bu,900,1400))*env(len(t_),.02,.12),G('25',1.48),1.0,0,.15)
put(ting(4300,1.0),G('25',2.35),.3,-.3,.4); put(ting(4000,.6),G('25',2.58),.18,-.4,.4); put(voice('amy_oops'),G('25',2.05),.95,0,.15)
s2=sax([(62,.1,.35),(65,.45,.35),(67,.8,.3),(69,1.1,1.3),(72,2.5,.3),(74,2.8,1.4)]); put(s2,G('26'),.42,.1,.6)
for k in range(9): put(hat(.09),G('26',k*b/2),.12,.3); 
for k in range(5): put(step(.8),G('26',.2+k*.9*.67),.3,-.3+k*.15,.2); put(pluck((38,45,43,45,38)[k],.8,.3),G('26',k*b),.4)
# 27-28 Martin
for k in range(12): put(step(1),G('27',.05+k*.125),.35,-.9+k*.08,.15)
put(pant(6),G('27',1.65),.55,0,.05); put(voice('mar_pizza'),G('27',3.05),1.0,0,.08)
for k in range(9): put(step(1),G('27',3.72+k*.125),.35,0,.1)
for k in range(12): put(pluck(40+(k%4)*1,.13,.9),G('27',k*.125),.26,.2); 
for k in range(9): put(pluck(45+(k%4),.13,.9),G('27',3.72+k*.125),.26,.2)
put(snap(),G('28',.36),.5); put(whoosh(.4),G('28',.4),.25); put(pant(2),G('28',.5),.5); put(voice('mar_keep'),G('28',1.12),1.05,0,.1)
for k in range(16): put(ting(rng.uniform(3000,6000),.4),G('28',2.0+rng.random()*.9),.10,rng.uniform(-.2,.7),.25)
put(voice('mar_nope'),G('28',2.55),.9,-.1,.15)
for k in range(10): put(step(1),G('28',2.62+k*.12),.33,0,.15); put(pluck(47+(k%4),.12,.9),G('28',2.62+k*.12),.24)
put(slam(),G('28',3.93),1.1,-.1,.5)
# 29 hula, five locks, panting indoors
put(lp(engine(20,34+1.5*np.sin(tt(20)*2.1)),420)*np.interp(tt(20),[0,6,12,17],[1,1,.35,0]),G('29'),.36,0,.05)
for k in range(24): put(sweep(260 if k%2 else 330,420,.12)*env(int(.12*SR),.01,.08),G('29',k*.263),.07*(1 if k<20 else .6),.3*(-1)**k,.15)
def muff(x): return lp(x,1500)
put(muff(pant(12,.44)),G('29',.2),.5,-.35,.35)
for k,a in enumerate((.5,1.35,2.2,2.95,3.6)):
    put(click(900+200*k,.04),G('29',a),.8,-.35,.3); put(step(1.5),G('29',a+.12+.03*(k%2)),.8,-.35,.3)
    if k==2: 
        for q in range(7): put(ting(1700+100*q,.15),G('29',a-.35+q*.05),.13,-.35,.3)
    if k==4: put(slam(),G('29',a+.25),.35,-.35,.4)
# 30 crane, sunset, saucers
c=G('30'); 
for k,(s,ms) in enumerate(((1,(33,45,52)),(4,(29,41,53,57)),(7,(26,38,50,57,62)),(9.6,(28,40,52,56,59,64)))):
    d=(3.2,3.2,2.8,1.6)[k]
    for m in ms: put(strings(m,d,.8,.6,900+k*500),c+s,.13+.05*k,(m-48)/20,.5)
for m in(57,60,64,69): put(choir(m,4.2,1.8,.3),c+6.8,.12,(m-63)/8,.7)
hitt=c+11.0
for k,s in enumerate((0,.95,1.9)):
    ms=((28,40,47,52,55),(27,39,46,51,54),(26,38,45,50,53,57))[k]
    for m in ms: put(np.tanh(brass(m,.75,.02,.35)*3)*.6,hitt+s,.26,(m-44)/18,.4)
    put(boom(1.5,32),hitt+s,.9,0,.3)
for j in range(4):
    d=1.5+.12*j; f=np.interp(tt(d),[0,d*.5,d],[520+90*j,430+60*j,210]); x=np.sin(2*np.pi*np.cumsum(f*(1+.05*np.sin(2*np.pi*17*tt(d))))/SR); pn=1 if j%2 else -1; e=np.sin(np.pi*tt(d)/d)**2; L_=np.cos((1-tt(d)/d*2*1)*pn*np.pi/4+np.pi/4); put(np.stack([x*e*np.clip(L_,0,1),x*e*np.sqrt(np.clip(1-L_**2,0,1))],1),hitt+j*.42,.32,0,.5); put(whoosh(d,300,4000),hitt+j*.42,.5,-pn*.4,.3)
clus(hitt,2.6,.07,(74,75,80,81,86))
# hard cut to silence
end=int(FILM*SR)
ir_t=tt(1.9); ir=np.stack([rng.standard_normal(len(ir_t)),rng.standard_normal(len(ir_t))],1)*np.exp(-ir_t*3.4)[:,None]; ir=np.stack([lp(hp(ir[:,i],180),5200) for i in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
# =============================================== credits: 30 s of quiet, then the sky falls
z=FILM+BLACK; bt=60/72; prog=[(45,(57,60,64)),(41,(57,60,65)),(48,(55,60,64)),(43,(55,59,62)),(45,(57,60,64)),(38,(57,62,65)),(40,(56,59,64)),(40,(56,59,62))]; mel=[76,None,74,72,69,None,72,None,76,77,76,72,71,None,67,None,72,None,76,81,77,None,74,None,76,74,71,68,68,None,None,None]
bars=int(CRED/(bt*4)); arp=(0,1,2,1,2,1,2,1)
for q in range(bars-1):
    s=z+q*bt*4; bass,c=prog[q%8]; loud=q>=9; hv=0 if q<5 else min(1,(q-5)/4)
    fin=q>=bars-3
    if fin: continue
    for k in range(8): put(piano(c[arp[k]]+(12 if loud and k%2 else 0),.6,.22+.25*hv),s+k*bt/2,.42-(.2 if loud else 0),-.2+.05*k,.45)
    put(piano(bass-(12 if loud else 0),2.6,.35),s,.45,-.3,.4)
    for k in range(4):
        m=mel[(q*4+k)%32]
        if m and q>=2:
            if not loud: put(piano(m,1.4,.38),s+k*bt,.42,.2,.6)
            else:
                put(strings(m,bt,.05,.25,4200),s+k*bt,.42,-.3,.5); put(strings(m+12,bt,.05,.25,5200),s+k*bt,.22,.3,.5); put(brass(m-12,bt*.95),s+k*bt,.42,.2,.4)
    if q>=4:
        for m in c+(bass,): put(strings(m,bt*4,.7,.5,700+1500*hv),s,.08+.12*hv,(m-55)/12,.5)
    if q==8: put(lp(noise(bt*4),6000)*np.linspace(0,1,int(bt*4*SR))**3,s,.22,0,.4); [put(lp(boom(.4,70),300),s+bt*2+k*bt/8,.10+.03*k) for k in range(16)]
    if loud:
        put(boom(1.8,34),s,.6,0,.3); put(boom(1.0,46),s+bt*2.5,.4,0,.3)
        for m in(bass-12,bass,bass+7): put(np.tanh(brass(m,bt*1.6,.03)*2)*.5,s,.36,(m-40)/16,.4)
        for m in(c[0],c[2],c[1]+12): put(choir(m,bt*3.8,.2,.4),s,.17,(m-62)/10,.6)
        for k in range(16):      # cosmic ostinato
            m=(bass,c[0]-12,c[1]-12,c[2]-12)[k%4]; put(lp(saw(mf(m),.14,(-6,6)),1500)*env(int(.14*SR),.004,.05),s+k*bt/4,.22,.5*(-1)**k,.2)
        if q%4==1: f=np.interp(tt(bt*4),[0,bt*2,bt*4],[880,1320,990]); put(np.sin(2*np.pi*np.cumsum(f*(1+.02*np.sin(2*np.pi*6*tt(bt*4))))/SR)*env(int(bt*4*SR),.4,.6),s,.05,.3,.8)
s=z+(bars-3)*bt*4
for j,(o,ms) in enumerate(((0,(29,41,53,57,60,65)),(bt*2,(31,43,55,59,62,67)),(bt*4,(33,45,52,57,61,64,69,73,76)))):
    d=(bt*1.9,bt*1.9,5.0)[j]
    for m in ms: put(brass(m,d,.04,1.4 if j==2 else .2),s+o,.34,(m-52)/24,.5); put(strings(m+12,d,.1,1.5 if j==2 else .2,3600),s+o,.2,(52-m)/24,.5); put(choir(m+12 if m<50 else m,d,.1,1.5),s+o,.12,0,.6)
    put(boom(3,33),s+o,.9,0,.4)
rv=np.stack([fftconvolve(wet[:,i],ir[:,i])[:N] for i in(0,1)],1)*.55; rv[end:end+int(BLACK*SR)]*=np.exp(-np.arange(int(BLACK*SR))/SR*14)[:,None]; mix[end:end+int(BLACK*SR)]=0
out=mix+rv
# level: film loud, gentle glue
e=np.sqrt(lp((out**2).mean(1),6,1).clip(1e-9)); gr=np.minimum(1,(.20/np.maximum(e,1e-4))**.45); out=out*gr[:,None]; out=np.tanh(out*1.25)*.92
out[-int(1.5*SR):]*=np.linspace(1,0,int(1.5*SR))[:,None]
sf.write(ROOT+'/audio/mix.wav',out.astype(np.float32),SR,subtype='PCM_16')
print('film',FILM,'total',TOTAL,'peak',np.abs(out).max())
for n,d in SH: a=int(T0[n[:2]]*SR); print(n,round(T0[n[:2]],2),'rms',round(20*np.log10(np.sqrt((out[a:a+int(d*SR)]**2).mean())+1e-9),1),end=' | ')
for q in range(0,84,10): a=int((z+q)*SR); print('c',q,round(20*np.log10(np.sqrt((out[a:a+10*SR]**2).mean())+1e-9),1),end=' ')
