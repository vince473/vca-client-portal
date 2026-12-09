import numpy as np, wave, sys
SR=44100; T=15.0; N=int(SR*T); t=np.arange(N)/SR
rng=np.random.default_rng(7)
out=np.zeros(N)
def env(a,b,attack=.005,decay=None):
    e=np.zeros(N); i0,i1=int(a*SR),min(N,int(b*SR)); seg=np.arange(i1-i0)/SR
    att=np.clip(seg/attack,0,1); dec=np.exp(-seg/decay) if decay else 1
    e[i0:i1]=att*dec; return e
def lp(x,n):  # moving-average lowpass
    k=np.ones(n)/n; return np.convolve(x,k,mode='same')
noise=rng.uniform(-1,1,N)
# drone: low pad with slow swell, lifts toward the end
f0=55*(1+0.25*np.clip((t-11)/1.6,0,1))
ph=2*np.pi*np.cumsum(f0)/SR
drone=(np.sin(ph)+.5*np.sin(2*ph)+.25*np.sin(3.01*ph))*(0.5+0.5*np.sin(2*np.pi*.4*t))
out+=0.12*drone*np.clip(t/1.5,0,1)*(1-np.clip((t-12.55)/0.1,0,1)*0.0)
# static bursts
def static(a,b,g=.35):
    e=np.zeros(N); i0,i1=int(a*SR),int(b*SR); m=(i0+i1)//2; e[i0:i1]=1-np.abs(np.arange(i0,i1)-m)/((i1-i0)/2)
    return g*(noise-lp(noise,6))*e
out+=static(0,.6,.5)
for a,b in [(1.95,2.3),(3.8,4.06),(9.8,10.08),(10.52,10.66),(11.12,11.26),(11.72,11.86)]: out+=static(a,b,.35)
# glitch ticks on text slams
for a in [.4,1.0,2.2,2.75,7.45,7.6,10.0,10.65,10.8,10.95,11.2,11.8,11.95,12.07,12.19,13.2,13.5]:
    e=env(a,a+.06,.001,.015); out+=0.45*(noise-lp(noise,3))*e+0.2*np.sin(2*np.pi*1800*t)*e
# thunder: crackle + low rumble
def thunder(a,big=False):
    g=1.0 if big else .7
    cr=np.zeros(N)
    for _ in range(60 if big else 40):
        s=a+rng.uniform(0,.5)*rng.uniform(.2,1)
        e=env(s,s+.06,.0005,rng.uniform(.004,.02)); cr+=rng.uniform(.4,1)*noise*e
    rum=lp(noise,220)*env(a,a+2.4,.03,.7 if big else .5)*(9 if big else 7)
    boom=np.sin(2*np.pi*np.cumsum(45*np.exp(-(t-a).clip(0)*1.5))/SR)*env(a,a+1.6,.01,.45)
    return g*(0.6*cr+rum+(0.9 if big else .5)*boom)
out+=thunder(4.05)+thunder(5.6)+thunder(12.6,True)
# riser before the logo
rs=np.clip((t-11.5)/1.1,0,1)*(t<12.6)
sweep=np.sin(2*np.pi*np.cumsum(200+1200*rs**2)/SR)
out+=rs**2*(0.25*(noise-lp(noise,4))+0.15*sweep)
# neon buzz on FINDER flicker
for a,b in [(14.0,14.06),(14.12,14.2),(13.1,13.22)]:
    e=env(a,b,.003); saw=2*((120*t)%1)-1; out+=0.25*(saw-lp(saw,20))*e
# fade tail
out*=np.clip((T-t)/0.35,0,1)
out=out/np.max(np.abs(out))*0.9
st=np.stack([out,np.roll(out,9)],1)
pcm=(st*32767).astype(np.int16)
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes());w.close()
print('ok',len(out)/SR)
