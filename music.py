"""ყოველ ვიდეოს თავისი მუსიკა: სტილი, ტონალობა, ტემპი და აკორდები ირჩევა
ვიდეოს id-ის მიხედვით (seed). ყველაფერი აქვე იქმნება — საავტორო უფლებები არ გვჭირდება.
გამოყენება: python music.py DURATION [SEED]"""
import numpy as np, wave, sys, hashlib

sr = 44100
dur = float(sys.argv[1]) if len(sys.argv) > 1 else 15.5
seed_src = sys.argv[2] if len(sys.argv) > 2 else str(np.random.randint(1e9))
seed = int(hashlib.md5(seed_src.encode()).hexdigest()[:8], 16)
rng = np.random.default_rng(seed)
N = int(sr * dur)
t = np.arange(N) / sr

STYLES = {
    'lofi':      dict(bpm=(78, 90),   swing=.12, kick=[0, 2.5],          snare=[1, 3], hat=8,  pad=.10, pluck=.05, bass=.12, tone='soft'),
    'pop':       dict(bpm=(112, 124), swing=0,   kick=[0, 1, 2, 3],      snare=[1, 3], hat=8,  pad=.07, pluck=.09, bass=.14, tone='bright'),
    'house':     dict(bpm=(120, 126), swing=0,   kick=[0, 1, 2, 3],      snare=[],     hat=-8, pad=.08, pluck=.08, bass=.15, tone='bright'),
    'chill':     dict(bpm=(92, 102),  swing=.06, kick=[0, 1.5, 2.5],     snare=[1, 3], hat=8,  pad=.11, pluck=.06, bass=.12, tone='soft'),
    'cinematic': dict(bpm=(84, 96),   swing=0,   kick=[0, 2],            snare=[3],    hat=0,  pad=.13, pluck=.07, bass=.14, tone='wide'),
}
PROGS = [[0, 5, 3, 4], [0, 3, 4, 4], [5, 3, 0, 4], [0, 4, 5, 3], [3, 4, 0, 0], [0, 5, 1, 4]]
MAJOR = [0, 2, 4, 5, 7, 9, 11]

name = list(STYLES)[seed % len(STYLES)]
S = STYLES[name]
bpm = rng.uniform(*S['bpm']); beat = 60 / bpm; bar = beat * 4
root = 48 + int(rng.integers(0, 12))
minor = rng.random() < .5
prog = PROGS[int(rng.integers(0, len(PROGS)))]
if minor: prog = [(d + 5) % 7 for d in prog]

def hz(m): return 440 * 2 ** ((m - 69) / 12)
def deg(d, octv=0): return root + MAJOR[d % 7] + 12 * (d // 7) + 12 * octv
def chord(d): return [deg(d), deg(d + 2), deg(d + 4)]

def osc(f, tt, kind):
    if kind == 'bright':
        return sum(np.sin(2 * np.pi * f * k * tt) / k for k in range(1, 6)) * .6
    if kind == 'wide':
        return (np.sin(2 * np.pi * f * tt) + np.sin(2 * np.pi * f * 1.004 * tt) + .4 * np.sin(2 * np.pi * 2 * f * tt)) * .5
    return np.sin(2 * np.pi * f * tt) + .25 * np.sin(2 * np.pi * 2 * f * tt)

def add(buf, start, sig):
    s = int(start * sr)
    if s >= N: return
    e = min(N, s + len(sig)); buf[s:e] += sig[:e - s]

out = np.zeros(N)
nbars = int(np.ceil(dur / bar)) + 1
arp_pat = rng.permutation([0, 1, 2, 1, 2, 0, 1, 2])
for b in range(nbars):
    d = prog[b % 4]; s0 = b * bar; ch = chord(d)
    L = int(bar * sr); tt = np.arange(L) / sr
    env = np.minimum(1, tt / .35) * np.exp(-tt * .5)
    for m in ch:
        add(out, s0, S['pad'] * env * osc(hz(m), tt, S['tone']))
    for k in range(4 if name != 'cinematic' else 2):
        bt = s0 + k * (beat if name != 'cinematic' else 2 * beat)
        Lb = int(beat * .9 * sr); tb = np.arange(Lb) / sr
        add(out, bt, S['bass'] * np.exp(-tb * 3) * np.sin(2 * np.pi * hz(deg(d) - 12) * tb))
    for k in range(8):
        if name == 'cinematic' and k % 2: continue
        st = s0 + k * beat / 2 + (S['swing'] * beat if k % 2 else 0)
        Lp = int(.35 * sr); tp = np.arange(Lp) / sr
        m = ch[arp_pat[k] % 3] + 12
        add(out, st, S['pluck'] * np.exp(-tp * 9) * osc(hz(m), tp, 'bright'))

def kick(at):
    L = int(.3 * sr); tt = np.arange(L) / sr
    add(out, at, .55 * np.sin(2 * np.pi * (45 + 95 * np.exp(-tt * 28)) * tt) * np.exp(-tt * 11))
def snare(at):
    L = int(.2 * sr); tt = np.arange(L) / sr
    add(out, at, (.16 * rng.standard_normal(L) + .1 * np.sin(2 * np.pi * 190 * tt)) * np.exp(-tt * 22))
def hat(at, v=.05):
    L = int(.05 * sr); tt = np.arange(L) / sr
    add(out, at, v * rng.standard_normal(L) * np.exp(-tt * 90))

intro = bar if rng.random() < .6 else 0  # ზოგჯერ დრამი პირველი ტაქტის შემდეგ შემოდის
for b in range(nbars):
    s0 = b * bar
    if s0 < intro: continue
    for k in S['kick']: kick(s0 + k * beat)
    for k in S['snare']: snare(s0 + k * beat)
    if S['hat'] > 0:
        for k in range(S['hat']): hat(s0 + k * beat / 2 + (S['swing'] * beat if k % 2 else 0))
    elif S['hat'] < 0:
        for k in range(4): hat(s0 + k * beat + beat / 2, .08)

out = np.tanh(out * 1.3)
fade = np.clip((dur - t) / 1.5, 0, 1) * np.minimum(1, t / .2)
out = out * fade / (np.max(np.abs(out)) + 1e-9) * .85
w = wave.open('out/music.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
print(f'music: {name}, {bpm:.0f} bpm, {"minor" if minor else "major"}, root {root}')
