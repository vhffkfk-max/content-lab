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

# 0–4  바로 신나게 시작 (팝! + 스크래치 + 풀 비트)
add(pop(0.9),0.0); add(crash(0.25),0.0); add(scratch(),0.05)
bar(0.0,0,2); bar(2.0,1,3)
# 4–6  "무인도가 아니라고!" — 브레이크: 붐 + 스네어 필
add(boom(),4.0); add(down(),4.0)
for i in range(4): add(kick(0.6),4.0+i*0.5)
for i in range(8): add(snare(0.25+0.05*i),5.0+i*0.125)
add(riser(2.0,0.25),4.0)
# 6–19 메인 그루브 (6.0 헤르츠 등장 드롭)
add(crash(0.35),6.0); add(boom(0.6),6.0)
b=0
for t0 in np.arange(6.0,18.0,2.0): bar(t0,b,3); b+=1
# 12.0 "그래서 준비했다!" 강조 히트
add(crash(0.3),12.0); add(scratch(0.3),11.75)
bar(18.0,b,2,False)  # 18–19 살짝 비우기 (빌드 준비)
# 19–22 카운트다운 3·2·1
for i,t in enumerate((19.0,20.0,21.0)):
    add(beep(81+i*2),t); add(kick(0.9),t); add(boom(0.35),t)
roll=[19.0+i*0.25 for i in range(8)]+[21.0+i*0.125 for i in range(8)]
for i,t in enumerate(roll): add(snare(),t,0.3+0.7*i/len(roll))
add(riser(3.0,0.35),19.0)
# 22 펑! 드롭 (POP IT LIKE IT'S 2027 + 해피뉴이어)
add(pop(1.0),22.0); add(boom(1.0),22.0); add(crash(0.45),22.0)
for t0 in (22.0,24.0,26.0): bar(t0,b,3); b+=1
add(crash(0.3),25.0)
bar(28.0,b,3); b+=1; bar(30.0,b,3); b+=1; bar(32.0,b,3)
add(boom(0.6),33.7); add(crash(0.3),33.7); add(stab(PROG[2],0.5,0.2),33.7)

# 사이드체인 펌핑 (킥마다 눌렀다 올라오기)
t=np.arange(N)/SR
ph=(t%B)/B; duck=0.45+0.55*np.minimum(1,ph*3.2)
calm=((t>=4.0)&(t<6.0))|((t>=19.0)&(t<22.0))
duck[calm]=0.85+0.15*duck[calm]
L*=duck; R*=duck
fade=np.clip((34.2-t)/0.4,0,1); L*=fade; R*=fade
st=np.stack([L,R],1); st/=np.abs(st).max()
st=np.tanh(st*1.8)/np.tanh(1.8)*0.95
with wave.open('music2.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st*32767).astype('<i2').tobytes())
print('ok')
