# 효과음 후보 합성 (병 따는 소리 / 팍 터지는 소리 / 따르는 소리) → sfx_opts/*.wav
import numpy as np, wave, os
SR=44100; rng=np.random.default_rng(11)
OUT='sfx_opts'; os.makedirs(OUT,exist_ok=True)
def tt(d): return np.arange(int(d*SR))/SR
def noise(d): return rng.uniform(-1,1,int(d*SR))
def lp(x,k): return np.convolve(x,np.ones(k)/k,'same')
def hp(x,k): return x-lp(x,k)
def bp(x,f,q=8):  # 간단한 공진 필터(2차)
    w=2*np.pi*f/SR; r=np.exp(-w/(2*q)); a1=-2*r*np.cos(w); a2=r*r
    y=np.zeros_like(x); y1=y2=0.0
    for i,v in enumerate(x):
        y0=v-a1*y1-a2*y2; y[i]=y0; y2=y1; y1=y0
    return y*(1-r)
def ex(d,a,dec): t=tt(d); return np.minimum(1,t/a)*np.exp(-t/dec)
def verb(x,dur=1.6,mix=0.25):
    ir=noise(dur)*np.exp(-tt(dur)/(dur/5)); ir=lp(ir,3); n=len(x)+len(ir)
    m=1<<int(np.ceil(np.log2(n))); y=np.fft.irfft(np.fft.rfft(x,m)*np.fft.rfft(ir,m),m)[:len(x)+len(ir)]
    y=y/np.abs(y).max()*np.abs(x).max()
    out=np.pad(x,(0,len(ir)))*(1-mix)+y*mix; return out
def bubble(f0,d=0.05,rise=6.0,g=1.0):
    t=tt(d); f=f0*(1+rise*t); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*60)*g
def place(buf,sig,t,g=1.0):
    i=int(t*SR); j=min(len(buf),i+len(sig)); buf[i:j]+=sig[:j-i]*g
def save(name,x,lead=0.15):
    x=np.concatenate([np.zeros(int(lead*SR)),x,np.zeros(int(0.2*SR))])
    x=x/np.abs(x).max()*0.9; n=int(0.01*SR); x[-n:]*=np.linspace(1,0,n)
    with wave.open(f'{OUT}/{name}.wav','wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())

def fizz(d=1.2,dens=400,g=0.5):
    b=np.zeros(int(d*SR))
    for _ in range(int(dens*d)):
        t=rng.uniform(0,d); place(b,bubble(rng.uniform(2500,7000),0.012,2,rng.uniform(0.1,0.4)),t)
    return b*np.exp(-tt(d)/(d*0.6))*g+hp(noise(d),2)*0.04*np.exp(-tt(d)/(d*0.4))

# ── 병 따는 소리 ──
def cap_click():
    x=np.zeros(int(0.12*SR))
    for f,dec in ((3100,0.02),(4700,0.015),(6900,0.01),(1800,0.03)):
        x[:]+=np.sin(2*np.pi*f*tt(0.12))*np.exp(-tt(0.12)/dec)
    x+=hp(noise(0.12),2)*ex(0.12,0.0003,0.004)*1.5
    return x
def hiss(d=0.45,g=1.0):
    n=hp(noise(d),3); return n*np.minimum(1,tt(d)/0.01)*np.exp(-tt(d)/(d*0.35))*g
# A: 병따개(딸깍) + 치익
a=np.zeros(int(1.2*SR)); place(a,cap_click(),0.0); place(a,hiss(0.5,0.9),0.03); place(a,fizz(1.0,250,0.5),0.1)
save('open_A_병따개_딸깍치익',a)
# B: 코르크 뻥 + 거품
def cork():
    t=tt(0.18); f=900*np.exp(-t*25)+250
    s=np.sin(2*np.pi*np.cumsum(f)/SR)*ex(0.18,0.0005,0.03)
    return s+hp(noise(0.18),3)*ex(0.18,0.0003,0.008)*0.8
b=np.zeros(int(1.4*SR)); place(b,cork(),0.0); place(b,hiss(0.3,0.5),0.02); place(b,fizz(1.3,500,0.7),0.05)
save('open_B_코르크_뻥',verb(b,0.8,0.15))
# C: 짧고 시원한 칙!
c=np.zeros(int(0.9*SR)); place(c,cap_click()*0.6,0.0); place(c,hiss(0.28,1.2),0.0); place(c,fizz(0.8,600,0.35),0.05)
save('open_C_시원한_칙',c)

# ── 팍 터지는 소리 (맥주 광고 느낌) ──
def boom(d=1.5,g=1.0):
    t=tt(d); return np.tanh(2*np.sin(2*np.pi*np.cumsum(40+80*np.exp(-t*8))/SR))*np.exp(-t*2.2)*g
def whoosh(d=0.5,g=0.6):
    t=tt(d); n=noise(d); y=np.zeros_like(n)
    for k,w in ((30,0),(10,0.4),(3,0.8)): y+=hp(n,k)*np.clip((t/d-w*0.5)*2,0,1)
    return y/3*(t/d)**2.5*g
def splash(d=1.2,g=1.0):
    n=hp(noise(d),2); return n*ex(d,0.001,0.12)*g
# A: 빨려 들어가는 휙 → 팍! (임팩트 + 크래시)
A=np.zeros(int(2.2*SR)); place(A,whoosh(0.45),0.0); place(A,boom(1.6,1.0),0.45); place(A,splash(1.5,0.8),0.45); place(A,fizz(1.6,500,0.4),0.5)
save('burst_A_휙_팍',verb(A,1.8,0.3))
# B: 탄산 폭발 파샥! (밝고 시원)
B=np.zeros(int(2.0*SR)); place(B,splash(0.6,1.2),0.0); place(B,boom(0.8,0.5),0.0); place(B,fizz(1.8,1500,1.0),0.02)
save('burst_B_탄산_파샥',verb(B,1.2,0.2))
# C: 시네마틱 쾅 + 반짝 (웅장)
C=np.zeros(int(3.0*SR)); place(C,boom(2.5,1.0),0.0); place(C,splash(2.0,0.6),0.0)
for i,f in enumerate((2093,2637,3136,4186)):
    place(C,np.sin(2*np.pi*f*tt(1.5))*np.exp(-tt(1.5)*3)*0.15,0.05+i*0.06)
save('burst_C_시네마틱_쾅반짝',verb(C,2.5,0.35))

# ── 따르는 소리 (22초 잔에 따르기) ──
def stream(d,f0,f1,dens,g=1.0):
    b=np.zeros(int(d*SR))
    for _ in range(int(dens*d)):
        t=rng.uniform(0,d); f=f0+(f1-f0)*t/d
        place(b,bubble(f*rng.uniform(0.7,1.4),0.04,rng.uniform(3,9),rng.uniform(0.2,0.7)),t)
    env=np.minimum(1,tt(d)/0.08)*np.minimum(1,(d-tt(d))/0.15)
    return b*env*g
# A: 쪼르륵 (잔 차오르며 음 올라감)
pa=stream(1.6,500,1300,420)+lp(noise(1.6),12)*0.12*np.minimum(1,tt(1.6)/0.1)
pa=np.concatenate([pa,fizz(0.8,300,0.25)])
save('pour_A_쪼르륵',pa)
# B: 콸콸 (병째 꿀렁꿀렁)
pb=np.zeros(int(1.8*SR))
for k in range(7):
    place(pb,stream(0.18,250,350,250,1.2),k*0.24)
pb+=lp(noise(1.8),6)*0.15*np.minimum(1,tt(1.8)/0.1)*np.minimum(1,(1.8-tt(1.8))/0.2)
save('pour_B_콸콸',np.concatenate([pb,fizz(0.7,400,0.3)]))
# C: 따르고 거품 치이익 (탄산 강조)
pc=stream(1.2,600,1100,300,0.8)
pc=np.concatenate([pc,np.zeros(int(1.0*SR))]); place(pc,fizz(1.8,1400,0.9),0.3)
save('pour_C_따르고_거품',pc)
print('ok')
