# 신나는 파티 하우스 BGM (직접 합성, 저작권 프리) — 120BPM, 컷 타이밍에 맞춤
import numpy as np, wave
SR=44100; DUR=34.2; N=int(SR*DUR)
L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
B=0.5  # 120 BPM, 1마디=2초 → 컷 경계와 일치

def add(sig,t,g=1.0,pan=0.0):
    i=int(t*SR)
    if i>=N or i+len(sig)<=0: return
    j=min(N,i+len(sig)); s=sig[:j-i]*g
    L[i:j]+=s*(1-pan); R[i:j]+=s*(1+pan)
def tt(d): return np.arange(int(d*SR))/SR
def hz(m): return 440*2**((m-69)/12)
def noise(d): return rng.uniform(-1,1,int(d*SR))
def lp(x,k): return np.convolve(x,np.ones(k)/k,'same')
def hp(x,k): return x-lp(x,k)
def ex(d,a,dec): t=tt(d); return np.minimum(1,t/a)*np.exp(-t/dec)

def kick(g=1.0):
    t=tt(0.35); f=48+140*np.exp(-t*35); s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*8)
    s[:200]+=hp(noise(200/SR),3)*np.linspace(0.6,0,200)  # 클릭
    return np.tanh(s*1.6)*g
def clap(g=0.7):
    x=np.zeros(int(0.25*SR))
    for o in (0,0.008,0.016):
        n=hp(noise(0.25),12)*ex(0.25,0.001,0.04 if o<0.016 else 0.09); i=int(o*SR); x[i:]+=n[:len(x)-i]
    return lp(x,2)*g
def snare(g=0.5):
    t=tt(0.18); return (hp(noise(0.18),6)*0.8+np.sin(2*np.pi*190*t)*0.5)*np.exp(-t*22)*g
def hat(g=0.35,d=0.05): return hp(noise(d),2)*ex(d,0.001,d/4)*g
def ohat(g=0.3): return hp(noise(0.22),2)*ex(0.22,0.002,0.07)*g
def saw(f,d,det):
    t=tt(d); ph=(f*(1+det)*t+rng.random())%1; return 2*ph-1
def supersaw(m,d,g=0.1,cut=4):
    s=sum(saw(hz(m),d,dt) for dt in (-0.012,-0.006,0,0.006,0.012))/5
    s=lp(s,cut); return s*g
def stab(ch,d=0.22,g=0.16,cut=3):
    s=sum(supersaw(m,d,1,cut) for m in ch)/len(ch); return s*ex(d,0.003,0.12)*g
def chordpad(ch,d,g=0.07,cut=6):
    s=sum(supersaw(m,d,1,cut) for m in ch)/len(ch); t=tt(d)
    return s*np.minimum(1,t/0.05)*np.minimum(1,(d-t)/0.05)*g
def bass(m,d=0.24,g=0.42):
    t=tt(d); f=hz(m); s=np.sin(2*np.pi*f*t)+0.5*np.sign(np.sin(2*np.pi*f*t))*0.4+0.3*np.sin(4*np.pi*f*t)
    return lp(s,6)*np.minimum(1,t/0.004)*np.minimum(1,(d-t)/0.02)*g
def lead(m,d=0.2,g=0.13):
    t=tt(d); f=hz(m); s=np.sign(np.sin(2*np.pi*f*t))*0.5+np.sin(2*np.pi*2*f*t)*0.3+saw(f,d,0.004)*0.4
    return lp(s,3)*ex(d,0.002,0.12)*g
def riser(d,g=0.3):
    t=tt(d); x=hp(noise(d),3)*(t/d)**2*0.6; s=np.sin(2*np.pi*np.cumsum(300+2500*(t/d)**3)/SR)*(t/d)*0.35
    return (x+s)*g
def down(d=1.2,g=0.3):
    t=tt(d); return hp(noise(d),4)*np.exp(-t*3)*g
def boom(g=0.9):
    t=tt(1.6); return np.tanh(2*np.sin(2*np.pi*np.cumsum(36+60*np.exp(-t*6))/SR))*np.exp(-t*1.8)*g
def pop(g=0.8): return hp(noise(0.3),5)*ex(0.3,0.0005,0.04)*g
def crash(g=0.3): return hp(noise(2.5),2)*ex(2.5,0.002,0.7)*g
def beep(m=81,g=0.22): t=tt(0.18); return np.sin(2*np.pi*hz(m)*t)*np.minimum(1,(0.18-t)/0.03)*g
def scratch(g=0.25):
    t=tt(0.3); f=600+900*np.sin(2*np.pi*6*t); return lp(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)),4)*ex(0.3,0.005,0.15)*g

# 코드: vi - IV - I - V (F#m D A E) → 밝고 신남
PROG=[[66,69,73],[62,66,69],[57,61,64],[64,68,71]]
BASS=[42,38,45,40]
HOOK=[[73,0],[73,0.5],[76,1.0],[73,1.5],[71,1.75],[69,2.25],[71,2.5],[73,3.0],[66,3.5]]  # 2마디 훅

def bar(t0,b,lvl=3,hook=True):
    """lvl 1:킥+베이스 2:+햇·클랩 3:+스탭·훅 풀"""
    ch=PROG[b%4]; bs=BASS[b%4]
    for k in range(4):
        tb=t0+k*B
        add(kick(1.0),tb)
        add(bass(bs,0.22),tb+0.25); add(bass(bs+12,0.1,0.25),tb+0.375)
        if lvl>=2:
            add(ohat(),tb+0.25,pan=0.2)
            add(hat(0.25),tb+0.125,pan=-0.4); add(hat(0.25),tb+0.375,pan=0.4)
            if k in (1,3): add(clap(),tb)
        if lvl>=3:
            add(stab(ch),tb+0.25,pan=-0.25); add(stab([m+12 for m in ch],0.15,0.08),tb+0.25,pan=0.25)
    if lvl>=3: add(chordpad(ch,2.0),t0)
    if hook and lvl>=3 and b%2==0:
        for m,o in HOOK:
            if o<2: add(lead(m+12 if b%4==2 else m),t0+o,pan=0.15)
    if hook and lvl>=3 and b%2==1:
        for m,o in HOOK:
            if o>=2: add(lead(m),t0+o-2,pan=0.15)

# music2.py 앞부분(악기 정의 1~86줄: PROG/bar 포함)을 불러온 뒤 실행되는 '웅장 버전' 편곡
# 사용: python3 music3.py <epic|trailer|bigroom>
import sys
STYLE=sys.argv[1]
WL=np.zeros(N); WR=np.zeros(N)   # 리버브 버스(오케스트라·합창)
def addw(sig,t,g=1.0,pan=0.0):
    i=int(t*SR)
    if i>=N: return
    j=min(N,i+len(sig)); s=sig[:j-i]*g; WL[i:j]+=s*(1-pan); WR[i:j]+=s*(1+pan)
def tri(f,d,det=0.0):
    ph=(f*(1+det)*tt(d)+rng.random())%1; return 2*np.abs(2*ph-1)-1
def brass(ch,d,g=0.18,att=0.12):
    t=tt(d); s=0
    for m in ch:
        for dt in (-0.006,0,0.007): s=s+saw(hz(m),d,dt)
    s=s/(3*len(ch)); bright=lp(s,3); dark=lp(s,14); a=np.minimum(1,t/att)
    s=dark*(1-a*0.6)+bright*a*0.6
    return s*a*np.minimum(1,(d-t)/0.15)*g
def strings(m,d,g=0.12):
    t=tt(d); s=sum(saw(hz(m),d,dt) for dt in (-0.008,0,0.008))/3
    return lp(s,6)*np.minimum(1,t/0.01)*np.exp(-t*5)*g
def choir(ch,d,g=0.1):
    t=tt(d); vib=1+0.004*np.sin(2*np.pi*5.2*t); s=0
    for m in ch:
        f=hz(m)
        for dt in (-0.005,0.0,0.006):
            s=s+np.sin(2*np.pi*np.cumsum(f*(1+dt)*vib)/SR)+0.3*np.sin(2*np.pi*np.cumsum(2*f*(1+dt)*vib)/SR)+0.15*np.sin(2*np.pi*np.cumsum(3*f*(1+dt)*vib)/SR)
    s=s/(3*len(ch)); return s*np.minimum(1,t/0.35)*np.minimum(1,(d-t)/0.3)*g
def taiko(g=0.9):
    t=tt(0.7); s=np.sin(2*np.pi*np.cumsum(55+45*np.exp(-t*18))/SR)*np.exp(-t*6)
    s+=lp(noise(0.7),20)*np.exp(-t*25)*0.6; return np.tanh(s*1.5)*g
def timp(g=0.5):
    t=tt(0.6); return np.sin(2*np.pi*hz(42)*t)*np.exp(-t*4)*g+lp(noise(0.6),10)*np.exp(-t*30)*0.2*g
def bigkick(g=1.0):
    return np.tanh(kick(1.0)*1.4)*g+lp(boom(0.25)[:int(0.35*SR)],4)*0.3*g
def biglead(m,d=0.22,g=0.16):
    s=sum(saw(hz(m),d,dt) for dt in (-0.015,-0.007,0,0.007,0.015))/5+0.5*sum(saw(hz(m+12),d,dt) for dt in (-0.01,0.01))/2
    return lp(s,2)*ex(d,0.003,0.18)*g
CH=[[54,57,61,66],[50,54,57,62],[45,49,52,57],[52,56,59,64]]  # 오케스트라용 낮은 보이싱

def orch_bar(t0,b,choirs=True,tk=True):
    c=CH[b%4]
    addw(brass(c,2.0,0.2),t0,pan=-0.1)
    addw(brass([m+12 for m in c[:3]],2.0,0.09,0.2),t0,pan=0.15)
    if choirs: addw(choir([m+12 for m in c],2.0,0.11),t0)
    for k in range(8): addw(strings(BASS[b%4]+12,0.24),t0+k*0.25,0.9 if k%2==0 else 0.6,pan=0.3)
    if tk:
        for o,gg in ((0,1.0),(0.75,0.6),(1.0,0.9),(1.5,0.5),(1.75,0.7)): addw(taiko(gg),t0+o)

def bigroom_bar(t0,b,lead=True):
    ch=PROG[b%4]; bs=BASS[b%4]
    for k in range(4):
        tb=t0+k*B; add(bigkick(1.0),tb)
        add(bass(bs-12,0.4,0.5),tb+0.25); add(bass(bs,0.22,0.3),tb+0.25)
        add(ohat(0.35),tb+0.25); add(hat(0.25),tb+0.125,pan=-0.4); add(hat(0.25),tb+0.375,pan=0.4)
        if k in (1,3): add(clap(0.9),tb); add(snare(0.3),tb)
        add(stab(ch,0.3,0.2,2),tb+0.25,pan=-0.3); add(stab([m+12 for m in ch],0.3,0.12,2),tb+0.25,pan=0.3)
    if lead:
        for m,o in HOOK:
            if (b%2==0 and o<2) or (b%2==1 and o>=2): addw(biglead(m+12,0.24),t0+(o if o<2 else o-2),0.9,pan=0.1)
    addw(chordpad([m+12 for m in ch],2.0,0.06,3),t0)

def build(t0,d):
    n=int(d/0.125)
    for i in range(n): add(snare(),t0+i*(0.25 if i<n//2 else 0.125)*1 if False else t0+i*0.125,0.25+0.75*i/n)
    add(riser(d,0.4),t0)

if STYLE=='epic':   # 지금 곡 + 오케스트라(브라스·합창·현·타이코)로 크게
    add(pop(0.9),0.0); add(crash(0.3),0.0)
    bar(0.0,0,2); bar(2.0,1,3); orch_bar(0.0,0,False,False); orch_bar(2.0,1,False,True)
    add(boom(1.0),4.0); add(down(),4.0); addw(taiko(1.0),4.0); addw(brass(CH[2],2.0,0.25,0.4),4.0)
    for i in range(8): addw(timp(0.3+0.08*i),5.0+i*0.125)
    add(riser(2.0,0.3),4.0)
    add(crash(0.4),6.0); add(boom(0.8),6.0); b=0
    for t0 in np.arange(6.0,18.0,2.0): bar(t0,b,3); orch_bar(t0,b,b>=2,True); b+=1
    add(crash(0.35),12.0)
    bar(18.0,b,2,False); orch_bar(18.0,b,True,False)
    for i,t0 in enumerate((19.0,20.0,21.0)): add(beep(81+i*2),t0); addw(taiko(1.0),t0); add(boom(0.5),t0)
    for i in range(24): addw(timp(0.2+0.5*i/24),19.0+i*0.125)
    add(riser(3.0,0.4),19.0); addw(choir([66,69,73,78],3.0,0.14),19.0)
    add(pop(1.0),22.0); add(boom(1.2),22.0); add(crash(0.5),22.0); addw(taiko(1.2),22.0)
    for t0 in (22.0,24.0,26.0,28.0,30.0,32.0): bar(t0,b,3); orch_bar(t0,b,True,True); b+=1
    add(boom(0.8),33.7); add(crash(0.4),33.7); addw(brass(CH[2],0.5,0.3,0.02),33.7)
elif STYLE=='trailer':   # 영화 예고편: 반박자 타이코·합창 → 22초부터 하우스 폭발
    add(pop(0.9),0.0); add(boom(1.0),0.0); addw(taiko(1.0),0.0)
    b=0
    for t0 in (0.0,2.0):
        orch_bar(t0,b,True,True); add(kick(0.7),t0); add(kick(0.5),t0+1.0); b+=1
    add(boom(1.2),4.0); add(down(),4.0); addw(brass(CH[2],2.0,0.3,0.3),4.0); addw(choir([57,61,64,69],2.0,0.15),4.0)
    for i in range(8): addw(timp(0.3+0.1*i),5.0+i*0.125)
    add(crash(0.45),6.0); add(boom(1.0),6.0); addw(taiko(1.2),6.0)
    for t0 in np.arange(6.0,18.0,2.0):
        orch_bar(t0,b,True,True)
        for k in (0,1.0): add(kick(0.9),t0+k)
        add(clap(0.8),t0+0.5); add(clap(0.8),t0+1.5)
        for k in range(8): add(hat(0.2),t0+k*0.25+0.125,pan=0.3)
        add(bass(BASS[b%4],1.8,0.35),t0); b+=1
    add(crash(0.4),12.0); add(boom(0.7),12.0)
    orch_bar(18.0,b,True,False)
    for i,t0 in enumerate((19.0,20.0,21.0)): add(beep(81+i*2),t0); addw(taiko(1.2),t0); add(boom(0.7),t0)
    for i in range(24): addw(timp(0.2+0.6*i/24),19.0+i*0.125)
    add(riser(3.0,0.45),19.0); addw(choir([66,69,73,78,81],3.0,0.16),19.0)
    add(pop(1.0),22.0); add(boom(1.3),22.0); add(crash(0.55),22.0); addw(taiko(1.3),22.0)
    for t0 in (22.0,24.0,26.0,28.0,30.0,32.0): bar(t0,b,3); orch_bar(t0,b,True,True); b+=1
    add(boom(0.9),33.7); add(crash(0.45),33.7); addw(brass(CH[2],0.5,0.35,0.02),33.7)
elif STYLE=='bigroom':   # 페스티벌 빅룸 EDM: 더 큰 킥·슈퍼쏘 리드·긴 빌드업
    add(pop(0.9),0.0); add(crash(0.35),0.0)
    bigroom_bar(0.0,0,False); bigroom_bar(2.0,1,True)
    add(boom(1.0),4.0); add(down(),4.0)
    for i in range(16): add(snare(0.2+0.04*i),4.0+i*0.125)
    add(riser(2.0,0.45),4.0)
    add(crash(0.5),6.0); add(boom(0.9),6.0); b=0
    for t0 in np.arange(6.0,18.0,2.0): bigroom_bar(t0,b,True); b+=1
    add(crash(0.4),12.0)
    bar(18.0,b,2,False)
    for i,t0 in enumerate((19.0,20.0,21.0)): add(beep(81+i*2),t0); add(bigkick(0.9),t0); add(boom(0.5),t0)
    for i in range(24): add(snare(),19.0+i*0.125,0.25+0.75*i/24)
    add(riser(3.0,0.5),19.0)
    add(pop(1.0),22.0); add(boom(1.3),22.0); add(crash(0.55),22.0)
    for t0 in (22.0,24.0,26.0,28.0,30.0,32.0): bigroom_bar(t0,b,True); b+=1
    add(boom(0.9),33.7); add(crash(0.45),33.7); add(stab(PROG[2],0.6,0.25,2),33.7)

# 리버브 버스 처리 (큰 홀 느낌)
def reverb(x,dur=2.4,mix=0.45):
    ir=noise(dur)*np.exp(-tt(dur)/(dur/4.5)); ir=lp(ir,4); ir[:int(0.02*SR)]*=np.linspace(0,1,int(0.02*SR))
    m=1<<int(np.ceil(np.log2(len(x)+len(ir))))
    y=np.fft.irfft(np.fft.rfft(x,m)*np.fft.rfft(ir,m),m)[:len(x)]
    y=y/(np.abs(y).max()+1e-9)*(np.abs(x).max()+1e-9)
    return x*(1-mix)+y*mix
WL=reverb(WL); WR=reverb(WR[::1]*1.0,2.6)
t=np.arange(N)/SR
ph=(t%B)/B; duck=0.5+0.5*np.minimum(1,ph*3.2)
calm=((t>=4.0)&(t<6.0))|((t>=19.0)&(t<22.0))|(t<6.0 if STYLE=='trailer' else t<0)
duck[calm]=0.85+0.15*duck[calm]
L*=duck; R*=duck
wd=0.7+0.3*duck   # 오케스트라는 덜 눌리게
L+=WL*wd*1.1; R+=WR*wd*1.1
fade=np.clip((34.2-t)/0.5,0,1); L*=fade; R*=fade
st=np.stack([L,R],1); st/=np.abs(st).max()
st=np.tanh(st*1.7)/np.tanh(1.7)*0.95
with wave.open(f'music_{STYLE}.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st*32767).astype('<i2').tobytes())
print('ok',STYLE)
