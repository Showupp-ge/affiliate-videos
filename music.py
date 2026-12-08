import numpy as np, wave, sys
sr=44100; bpm=100; dur=float(sys.argv[1]) if len(sys.argv)>1 else 15.5
t=np.arange(int(sr*dur))/sr; beat=60/bpm
def note(f): return 440*2**((f-69)/12)
chords=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]
out=np.zeros_like(t)
bar=beat*4
for i,c in enumerate(chords*4):
    s=i*bar
    if s>dur: break
    m=(t>=s)&(t<s+bar); tt=t[m]-s
    env=np.minimum(1,tt/0.4)*np.exp(-tt*0.35)
    for n in c:
        f=note(n); out[m]+=0.09*env*(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2*f*tt))
    f=note(c[0]-12); out[m]+=0.12*env*np.sin(2*np.pi*f*tt)
k=0
while k*beat<dur:
    s=int(k*beat*sr); L=int(0.25*sr); tt=np.arange(min(L,len(t)-s))/sr
    out[s:s+len(tt)]+=0.5*np.sin(2*np.pi*(50+90*np.exp(-tt*30))*tt)*np.exp(-tt*14)
    h=int((k*beat+beat/2)*sr)
    if h<len(t):
        L2=min(int(0.05*sr),len(t)-h); out[h:h+L2]+=0.06*np.random.randn(L2)*np.exp(-np.arange(L2)/sr*80)
    k+=1
fade=np.minimum(1,(dur-t)/1.2); out*=np.clip(fade,0,1)*np.minimum(1,t/0.3)
out=out/np.max(np.abs(out))*0.8
w=wave.open('out/music.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((out*32767).astype(np.int16).tobytes()); w.close(); print('music ok')
