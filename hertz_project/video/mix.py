# 음성(VO)을 자막 타이밍에 맞춰 배치 + 음악 덕킹 → mix.wav
# 사용: python3 mix.py <vo폴더> [nf|nm]
import sys, subprocess, numpy as np, wave, os
VO=sys.argv[1]; NAR=sys.argv[2] if len(sys.argv)>2 else 'nf'
SR=44100; DUR=34.2; N=int(SR*DUR)
# (파일, 시작초, 최대길이)
SLOTS=[('{n}_01',0.15,1.75),('{n}_02',2.1,1.8),('{n}_03',3.95,2.2),('{n}_04',6.15,1.85),
 ('m05',8.05,1.93),('f06',10.05,1.93),('{n}_07',12.15,2.67),('{n}_08',14.85,2.0),('{n}_09',16.85,2.25),
 ('{n}_10a',19.2,0.75),('{n}_10b',20.05,0.8),('{n}_10c',21.05,0.8),('{n}_11',22.2,1.0),
 ('{n}_12',23.3,1.65),('{n}_13',25.0,3.43),('{n}_14',28.5,3.09),('{n}_15',31.65,2.1)]
def load(path,maxd):
    PH=',highpass=f=380,lowpass=f=3300,volume=1.4' if os.environ.get('PHONE') and ('m05' in path or 'f06' in path) else ''
    raw=subprocess.run(['ffmpeg','-nostdin','-v','error','-i',path,'-af',
      'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse'+PH,
      '-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    x=np.frombuffer(raw,np.float32).astype(float); d=len(x)/SR; sp=1.0
    if d>maxd:
        sp=min(d/maxd,1.32 if 'm05' not in path and 'f06' not in path else 1.25)
        raw=subprocess.run(['ffmpeg','-nostdin','-v','error','-i',path,'-af',
          f'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo={sp:.3f}'+PH,
          '-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
        x=np.frombuffer(raw,np.float32).astype(float)
    return x,d,sp
# 끝 음절 늘이기: 이름 → (끝음절 배속(<1이면 길어짐), 앞부분 배속, 끝음절 음량배)
TAIL={'nf_04':(0.6,1.12,1.3),'nf_09':(0.75,1.28,1.3)}
def stretch(x,f):
    out=subprocess.run(['ffmpeg','-nostdin','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'atempo={f:.3f}','-f','f32le','-'],input=x.astype(np.float32).tobytes(),capture_output=True,check=True).stdout
    return np.frombuffer(out,np.float32).astype(float)
def tailfix(x,tf,hs,g):
    w=int(0.01*SR); e=np.array([np.sqrt((x[k*w:(k+1)*w]**2).mean()) for k in range(len(x)//w)])
    act=e>0.02; idx=np.where(act)[0]; k=idx[-1]
    while k>0 and act[k-1]: k-=1
    cut=k*w; head,tail=x[:cut],x[cut:]
    return np.concatenate([stretch(head,hs),stretch(tail,tf)*g]),cut/SR
voice=np.zeros(N)
for f,t0,mx in SLOTS:
    name=f.format(n=NAR); p=os.path.join(VO,name+'.mp3')
    if not os.path.exists(p): print('없음',name); continue
    x,d,sp=load(p,mx)
    if name in TAIL:
        x,_,_=load(p,99); x,c=tailfix(x,*TAIL[name]); print(f'  {name} 끝음절 {d-c:.2f}s → {(d-c)/TAIL[name][0]:.2f}s, 전체 {len(x)/SR:.2f}s')
    x=x/ (np.sqrt(np.mean(x**2))+1e-9)*0.12   # 줄마다 크기 맞춤
    fi,fo=int(0.008*SR),int(0.04*SR)          # 앞뒤 페이드 → 끝 '치직/딱' 방지
    x[:fi]*=np.linspace(0,1,fi); x[-fo:]*=np.linspace(1,0,fo)**2
    i=int(t0*SR); j=min(N,i+len(x)); voice[i:j]+=x[:j-i]
    print(f'{name}: {d:.2f}s → x{sp:.2f}' + ('  ⚠ 길이초과' if d/sp>mx+0.05 else ''))
# 음성 살짝 압축 + 존재감(고역 강조)
voice=np.tanh(voice*2.2)/2.2
hi=voice-np.convolve(voice,np.ones(6)/6,'same'); voice=voice+0.35*hi
# 음악 로드
with wave.open('music2.wav') as w: m=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768
m=np.pad(m,((0,max(0,N-len(m))),(0,0)))[:N]
# 덕킹: 목소리 있는 곳에서 음악 -8dB, 부드럽게
envv=np.convolve(np.abs(voice),np.ones(int(0.05*SR))/int(0.05*SR),'same')
gate=(envv>0.01).astype(float)
k=int(0.12*SR); gate=np.convolve(gate,np.ones(k)/k,'same').clip(0,1)
duck=1-0.6*gate
out=m*duck[:,None]*0.8+voice[:,None]*1.0
out=out/np.abs(out).max()*0.97
with wave.open('mix_raw.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i','mix_raw.wav','-af','loudnorm=I=-14:TP=-1:LRA=11','-ar','44100','mix.wav'],check=True)
print('mix ok')
