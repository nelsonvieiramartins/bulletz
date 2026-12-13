import numpy as np,wave,sys
SR=44100; BPM=110; B=60/BPM; DUR=float(sys.argv[1]); N=int(SR*(DUR+1.5))
out=np.zeros((N,2)); rng=np.random.default_rng(5)
def note(f): return 440*2**((f-69)/12)
def add(sig,t0,pan=0.5,g=1.0):
    i=int(t0*SR); j=min(N,i+len(sig))
    if j<=i: return
    out[i:j,0]+=sig[:j-i]*g*(1-pan)*2**0.5*0.7; out[i:j,1]+=sig[:j-i]*g*pan*2**0.5*0.7
def piano(m,dur=2.5,vel=0.5):
    t=np.arange(int(SR*dur))/SR; f=note(m); s=np.zeros_like(t)
    for h,a in [(1,1),(2,0.45),(3,0.22),(4,0.12),(5,0.06)]:
        s+=a*np.sin(2*np.pi*f*h*t*(1+0.0004*h))*np.exp(-t*(1.6+h*0.9))
    att=np.minimum(1,t/0.004); return s*att*vel*0.35
def pad(ms,dur):
    t=np.arange(int(SR*dur))/SR; s=np.zeros_like(t)
    for m in ms:
        for d in (-0.08,0.08):
            f=note(m)*2**(d/12)
            for h,a in [(1,1),(2,0.3),(3,0.12)]: s+=a*np.sin(2*np.pi*f*h*t+rng.uniform(0,6))
    env=np.minimum(1,t/0.6)*np.minimum(1,(dur-t)/0.6); return s*env*0.035
def bass(m,dur):
    t=np.arange(int(SR*dur))/SR; f=note(m)
    s=np.sin(2*np.pi*f*t)+0.25*np.sin(2*np.pi*2*f*t); return s*np.exp(-t*1.2)*np.minimum(1,t/0.01)*0.32
def kick():
    t=np.arange(int(SR*0.35))/SR; f=50+90*np.exp(-t*30); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*9)*0.55
def hat(open_=False):
    t=np.arange(int(SR*(0.18 if open_ else 0.06)))/SR; n=rng.normal(0,1,len(t)); n=np.diff(np.r_[0,n])
    return n*np.exp(-t*(18 if open_ else 60))*0.06
def snare():
    t=np.arange(int(SR*0.25))/SR; n=rng.normal(0,1,len(t))
    return (n*0.5+np.sin(2*np.pi*190*t))*np.exp(-t*16)*0.16
# Am9 - Fmaj7 - Cmaj7 - G6  (2 bars each? 1 bar each = 4 beats)
CH=[(57,[57,60,64,67,71]),(53,[53,57,60,64,67]),(48,[48,55,59,64,67]),(55,[55,59,62,64,71])]
nbars=int(DUR/(4*B))+1
for bar in range(nbars):
    t0=bar*4*B; root,ch=CH[bar%4]
    add(pad([m+12 for m in ch[:4]],4*B+0.6),t0,0.5,1.0)
    add(bass(root-12,4*B),t0,0.5,1.0 if bar>=2 else 0.0)
    arp=[ch[0]+12,ch[2]+12,ch[3]+12,ch[4]+12,ch[2]+24,ch[3]+12,ch[4]+12,ch[1]+12]
    for i,m in enumerate(arp):
        add(piano(m,1.8,0.55 if i%2==0 else 0.4),t0+i*B/2,0.3+0.4*(i%2),1.0)
    if bar>=2:
        for b in range(4):
            add(kick(),t0+b*B,0.5,1.0 if b in(0,2) or bar>=6 else 0.0)
            add(hat(),t0+b*B+B/2,0.65,1.0)
            if bar>=6 and b in(1,3): add(snare(),t0+b*B,0.45,0.9)
            if bar>=10: add(hat(),t0+b*B+B/4*3,0.7,0.6)
# ending: final chord ring
tend=nbars*4*B
fade=np.ones(N); i0=int((DUR-3.0)*SR); i1=int(DUR*SR)
fade[i0:i1]=np.linspace(1,0,i1-i0); fade[i1:]=0
out*=fade[:,None]
# gentle reverb (comb)
for d,g in [(0.031,0.25),(0.047,0.2),(0.071,0.15),(0.113,0.1)]:
    k=int(d*SR); out[k:]+=out[:-k]*g
out/=np.abs(out).max()/0.89
w=wave.open(sys.argv[2],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out[:int(DUR*SR)]*32767).astype('<i2').tobytes()); w.close(); print('music ok')
