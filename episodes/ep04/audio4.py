import numpy as np, soundfile as sf
sr=48000; DUR=93.5; N=int(sr*DUR); t=np.arange(N)/sr; rng=np.random.default_rng(4)
def lp(x,a):  # one-pole lowpass, a in (0,1)
    from scipy.signal import lfilter
    return lfilter([a],[1,a-1],x)
def bp_noise(n,lo,hi):
    from scipy.signal import butter,sosfilt
    sos=butter(2,[lo,hi],btype='band',fs=sr,output='sos');return sosfilt(sos,rng.standard_normal(n))
def place(buf,x,at,g=1.0):
    s=int(at*sr);
    if s>=len(buf):return
    e=min(len(buf),s+len(x));buf[s:e]+=g*x[:e-s]
def env(n,a,d):
    tt=np.arange(n)/sr;return np.minimum(1,tt/a)*np.exp(-tt/d)
amb=np.zeros(N);sfx=np.zeros(N);mus=np.zeros(N)
# ---- rain bed (exterior) / cabin hum (interior) ----
rainN=bp_noise(N,400,9000)*0.06+bp_noise(N,80,400)*0.05
def gate(ranges,fade=0.25):
    g=np.zeros(N)
    for a,b in ranges:
        m=(t>=a-fade)&(t<b+fade);g[m]=np.maximum(g[m],np.clip(np.minimum((t[m]-(a-fade))/fade,((b+fade)-t[m])/fade),0,1))
    return g
ext=[(0,7.45),(11.05,13.5),(25.75,56.2),(61.47,71.63),(76.37,78.28)]
cab=[(13.5,16.3),(56.2,61.47),(82.82,93.5)]
amb+=rainN*gate(ext)
hum=(np.sin(2*np.pi*55*t)*0.5+np.sin(2*np.pi*110*t)*0.25)*0.03+bp_noise(N,60,600)*0.05
amb+=hum*gate(cab)+bp_noise(N,300,3000)*0.012*gate(cab)
# ---- thunder ----
def thunder(d=4.5,dist=1.0):
    n=int(sr*d);x=bp_noise(n,25,300)*1.0+bp_noise(n,200,1800)*0.25
    e=env(n,0.05+0.25*dist,1.2+dist)*(1+0.5*np.sin(np.arange(n)/sr*7)) ;return x*e
def crack():
    n=int(sr*3.5);tt=np.arange(n)/sr;x=rng.standard_normal(n)*np.exp(-tt/0.03)*1.2+bp_noise(n,30,250)*np.exp(-tt/1.4)*1.3+np.sin(2*np.pi*(40+60*np.exp(-tt/0.1))*tt)*np.exp(-tt/0.8)
    return x
for ft,dly,g in [(1.6,0.6,0.5),(2.3,0.9,0.4),(5.6,0.5,0.55),(6.9,0.3,0.6),(14.2,0.4,0.35),(24.3,0.5,0.4),(26.4,0.6,0.5),(84.15,0.3,0.4),(86.95,0.3,0.4)]:
    place(sfx,thunder(4.5,dly),ft+dly,g)
place(sfx,crack(),32.97,1.0)
for p in [0.35,0.6,1.1]:place(sfx,rng.standard_normal(int(sr*0.15))*np.exp(-np.arange(int(sr*0.15))/sr/0.03),32.97+p,0.5)
place(sfx,thunder(6,0.2),33.2,0.8)
place(sfx,crack()*0.8,65.0,0.8);place(sfx,thunder(5,0.3),65.2,0.6)
n=int(sr*3);tt=np.arange(n)/sr;place(sfx,(bp_noise(n,20,180)*np.exp(-tt/1.0)+np.sin(2*np.pi*35*tt)*np.exp(-tt/0.7)),66.45,0.9)
# cabin bang (muffled)
n=int(sr*1.2);tt=np.arange(n)/sr;place(sfx,bp_noise(n,30,400)*np.exp(-tt/0.25)*1.5+np.sin(2*np.pi*60*tt)*np.exp(-tt/0.2),58.3,0.9)
# cup clatter
n=int(sr*0.3);tt=np.arange(n)/sr;place(sfx,bp_noise(n,1500,6000)*np.exp(-tt/0.04),58.32,0.4)
# crackle/buzz for corona 28.2-30.6, leaders 30.66-32.9, gap spark 71.6-72.46, mesh 79.6
def crackle(d,rate=0.05):
    n=int(sr*d);x=(rng.random(n)<rate*0.02)*rng.standard_normal(n)*3;x=lp(x,0.5)+0.15*np.sign(np.sin(2*np.pi*120*np.arange(n)/sr))*bp_noise(n,100,2000)*0.5
    return x*np.minimum(1,np.arange(n)/sr/0.2)
place(sfx,crackle(2.4)*0.25,28.2);place(sfx,crackle(2.3,0.12)*np.linspace(0.2,1,int(sr*2.3))*0.5,30.66)
place(sfx,crackle(0.86,0.2)*0.6,71.6);place(sfx,crack()*0.5,79.6,0.6);place(sfx,crackle(2.5,0.1)*0.3,79.7)
# electric zip for current race
n=int(sr*4.8);tt=np.arange(n)/sr;place(sfx,np.sin(2*np.pi*np.cumsum(300+200*np.sin(tt*3))/sr)*0.08*bp_noise(n,500,4000)*np.minimum(1,tt/0.3)*np.minimum(1,(4.8-tt)/0.3)+bp_noise(n,800,6000)*0.05*np.minimum(1,tt/0.3)*np.minimum(1,(4.8-tt)/0.3),49.15)
# whooshes at scene cuts
def whoosh(d=0.7):
    n=int(sr*d);tt=np.arange(n)/sr;return bp_noise(n,300,4000)*np.sin(np.pi*tt/d)**2
for c in [4.72,7.45,11.05,13.5,16.3,20.62,25.75,27.62,37.72,44.82,56.2,61.47,71.63,76.37,78.28,82.82]:place(sfx,whoosh(),c-0.35,0.35)
# pops for stats/labels
def pop():
    n=int(sr*0.12);tt=np.arange(n)/sr;return np.sin(2*np.pi*np.cumsum(900-5000*tt)/sr)*np.exp(-tt/0.03)
for p in [8.8,12.0,20.9,21.6,22.8,28.25,28.74,34.0,39.35,43.25,45.7,51.5,55.1,72.46,74.3,77.27,80.29]:place(sfx,pop(),p,0.35)
# punch impact
n=int(sr*2.5);tt=np.arange(n)/sr;place(sfx,np.sin(2*np.pi*(45+120*np.exp(-tt/0.05))*tt)*np.exp(-tt/0.6)+0.5*rng.standard_normal(n)*np.exp(-tt/0.04),89.26,0.8)
# riser into boom & into punch
for T,d in [(32.97,2.0),(89.26,1.4)]:
    n=int(sr*d);tt=np.arange(n)/sr;place(sfx,bp_noise(n,200,6000)*(tt/d)**2*0.6+np.sin(2*np.pi*np.cumsum(150+700*(tt/d)**2)/sr)*(tt/d)**2*0.2,T-d,0.6)
# ---- music: dark pad + pulse ----
nt=lambda m:440*2**((m-69)/12)
prog=[[45,52,57,60],[41,48,53,57],[43,50,55,59],[40,47,52,55]]  # Am F G Em
bar=4*60/84
for b in range(int(DUR/bar)+1):
    ch=prog[b%4];n=int(sr*bar);tt=np.arange(n)/sr
    pad=sum(np.sin(2*np.pi*nt(m)*tt)+0.3*np.sin(2*np.pi*nt(m)*1.003*tt)+0.15*np.sin(2*np.pi*nt(m+12)*tt) for m in ch)
    place(mus,pad*np.minimum(1,tt/1.0)*np.minimum(1,(bar-tt)/0.6)*0.05,b*bar)
    for k in range(8):
        n2=int(sr*bar/8);t2=np.arange(n2)/sr;place(mus,np.sin(2*np.pi*nt(ch[0]-12)*t2)*np.exp(-t2/0.12)*0.12,b*bar+k*bar/8)
musg=np.ones(N)*0.9
musg*=1-0.7*gate([(61.47,71.63)],0.6)   # hush for 1963
musg*=1-gate([(32.9,33.5)],0.05)*0.8
mus*=musg; mus*=np.minimum(1,t/1.5)*np.minimum(1,np.maximum(0,DUR-t)/1.5)
mus[int(89.26*sr):]*=np.exp(-(t[int(89.26*sr):]-89.26)/0.4)
mus/=np.abs(mus).max()
sf.write('music.wav',mus*0.9,sr);sf.write('amb.wav',amb/np.abs(amb).max()*0.7,sr);sf.write('sfx.wav',sfx/np.abs(sfx).max()*0.95,sr);print('ok')
