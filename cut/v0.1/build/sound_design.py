# F-0042 SAGRES re-score: music, effects and voice on the final timeline.
# Final timeline = intro slide (INTRO s) + ChatGPT's film (60 s) + credits (OUTRO s).
# Writes music.wav, sfx.wav, voice.wav (48 kHz stereo float) and mix.wav.
import json, sys, os, wave, subprocess
import numpy as np
from scipy.signal import butter, sosfilt

os.chdir(sys.argv[1])
SR = 48000
INTRO, FILM, OUTRO = 7.0, 60.0, 9.0
T = INTRO + FILM + OUTRO
N = int(T * SR)
rng = np.random.default_rng(1729)  # fixed seed: same mix every build
t = np.arange(N) / SR

def F(x): return INTRO + x          # film time -> final time
def idx(s): return int(max(0, min(N, s * SR)))
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], fs=SR, btype="bandpass", output="sos"), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, fs=SR, btype="lowpass", output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, fs=SR, btype="highpass", output="sos"), x)
def env(n, a, r):  # attack/release envelope in seconds
    e = np.ones(n); na, nr = int(a*SR), int(r*SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e
def ramp(points):  # piecewise-linear gain over the whole timeline: [(time, gain), ...]
    xs, ys = zip(*points); return np.interp(t, xs, ys)
def add(buf, start, sig, pan=0.0):
    i = idx(start); j = min(N, i + len(sig)); sig = sig[:j-i]
    l, r = np.cos((pan+1)*np.pi/4), np.sin((pan+1)*np.pi/4)
    buf[i:j, 0] += sig * l * 1.41; buf[i:j, 1] += sig * r * 1.41
def noise(n): return rng.standard_normal(n)
def mtof(m): return 440 * 2 ** ((m - 69) / 12)

music = np.zeros((N, 2)); sfx = np.zeros((N, 2)); voice = np.zeros((N, 2))

# ---------- MUSIC ----------
# 1. Mars pad (intro + exterior): detuned saws, low-passed, slow filter movement. D minor.
def pad(notes, dur, bright=900):
    n = int(dur*SR); tt = np.arange(n)/SR; s = np.zeros(n)
    for m in notes:
        for d in (-0.07, 0.0, 0.06):
            f = mtof(m + d); s += ((tt*f) % 1.0)*2 - 1
    lfo = bright*(1 + 0.5*np.sin(2*np.pi*0.08*tt))
    out = np.zeros(n); blk = SR//10
    for k in range(0, n, blk):  # time-varying low-pass, block-wise
        out[k:k+blk] = lp(s[k:k+blk+2000], float(np.clip(lfo[k], 200, 4000)))[:len(s[k:k+blk])]
    return out / (len(notes)*3) * env(n, 2.0, 2.5)
prog = [(0.0, [38, 45, 50, 53]), (9.0, [34, 41, 50, 53]), (17.0, [36, 43, 52, 55]), (25.0, [33, 40, 49, 52])]
for k, (st, ch) in enumerate(prog):
    dur = (prog[k+1][0] if k+1 < len(prog) else 33.5) - st + 2.5
    add(music, st, pad(ch, dur, 700 + 120*k) * 0.55, pan=-0.15 + 0.1*k)
# low heartbeat pulse under the exterior, quickening as the station nears
beat_t = 7.6
while beat_t < F(25.5):
    bpm = 62 + 40 * (beat_t - 7.6) / (F(25.5) - 7.6)
    n = int(0.35*SR); tt = np.arange(n)/SR
    kick = np.sin(2*np.pi*(48 + 60*np.exp(-tt*30))*tt) * np.exp(-tt*9)
    add(music, beat_t, kick*0.5); add(music, beat_t + 0.24, kick*0.3)
    beat_t += 60.0 / bpm

# 2. Plucked guitar (Karplus-Strong) for the Portuguese moments and the cafe.
def pluck(f, dur=1.6, bright=0.5, amp=1.0):
    n = int(dur*SR); p = max(2, int(SR/f)); buf = rng.uniform(-1, 1, p)
    buf = lp(buf, 1500 + 6000*bright, 1) if p > 20 else buf
    out = np.zeros(n); b = buf.copy()
    for i in range(n):
        j = i % p; out[i] = b[j]; b[j] = 0.996*0.5*(b[j] + b[(j+1) % p])
    return out * amp * env(n, 0.002, 0.3)
pluck_cache = {}
def P(m, dur=1.6, bright=0.5):
    k = (m, dur, bright)
    if k not in pluck_cache: pluck_cache[k] = pluck(mtof(m), dur, bright)
    return pluck_cache[k]

# Galo motif at film 6.0 (bright, cheeky, D major turn), sardine "plink" motif at film 11.5
for i, m in enumerate([62, 66, 69, 74, 73, 74]):
    add(music, F(6.05) + i*0.14, P(m, 1.2, 0.8)*0.5, pan=0.3)
for i, m in enumerate([81, 76, 72, 69]):
    add(music, F(11.6) + i*0.11, P(m, 0.8, 0.9)*0.35, pan=-0.3)

# Cafe: fado-flavoured guitar waltz, 3/4 at 120 bpm (beat 0.5 s), film 30.0 -> 52.0, then thinning.
cafe_chords = [(50, [57, 62, 65]), (45, [57, 61, 64]), (46, [58, 62, 65]), (45, [57, 61, 67]),
               (50, [57, 62, 65]), (43, [58, 62, 67]), (45, [57, 61, 64]), (50, [57, 62, 66])]
melody = [74, 76, 77, 76, 74, 73, 74, 70, 69, 70, 72, 73, 74, 77, 76, 74]
bt = F(30.0); bar = 0
while bt < F(52.0):
    bass, tri = cafe_chords[bar % len(cafe_chords)]
    add(music, bt, P(bass, 1.4, 0.3)*0.45, pan=-0.2)
    for k in (1, 2):
        for j, m in enumerate(tri): add(music, bt + k*0.5 + j*0.012, P(m, 0.9, 0.45)*0.22, pan=0.15)
    if bar >= 2:
        add(music, bt, P(melody[(2*bar) % len(melody)], 1.0, 0.7)*0.3, pan=0.35)
        add(music, bt + 1.0, P(melody[(2*bar+1) % len(melody)], 0.8, 0.7)*0.25, pan=0.35)
    bt += 1.5; bar += 1

# VAR suspense: clock tick-tock film 52.0 -> 59.5, then a "wah-wah" sting at 59.4
k = 0; x = F(52.0)
while x < F(59.3):
    n = int(0.03*SR); tt = np.arange(n)/SR
    tick = np.sin(2*np.pi*(2600 if k % 2 == 0 else 1900)*tt) * np.exp(-tt*180)
    add(music, x, tick*0.35, pan=0.25 if k % 2 == 0 else -0.25); x += 0.5; k += 1
def brass(f0, f1, dur):
    n = int(dur*SR); tt = np.arange(n)/SR; f = np.linspace(f0, f1, n)
    ph = np.cumsum(f)/SR; s = sum(np.sin(2*np.pi*h*ph)/h for h in range(1, 9))
    wah = 0.5 + 0.5*np.sin(2*np.pi*4.5*tt)
    return lp(s, 900, 1) * (0.4 + 0.6*wah) * env(n, 0.03, 0.15)
for i, (a, b, d) in enumerate([(311, 294, 0.42), (294, 277, 0.42), (277, 262, 0.42), (262, 196, 1.3)]):
    add(music, F(59.35) + i*0.45, brass(a, b, d)*0.5)

# Outro: the cafe theme returns, resolved, fading out
bt = F(61.6); bar = 0
while bt < T - 1.0:
    bass, tri = cafe_chords[[0, 2, 5, 7, 0][bar % 5]]
    add(music, bt, P(bass, 1.6, 0.3)*0.4, pan=-0.2)
    for k2 in (1, 2):
        for j, m in enumerate(tri): add(music, bt + k2*0.5 + j*0.015, P(m, 1.0, 0.45)*0.2, pan=0.15)
    add(music, bt, P([74, 77, 76, 74, 74][bar % 5], 1.2, 0.7)*0.28, pan=0.35)
    bt += 1.5; bar += 1
# intro: shimmer bells over the pad
for i, m in enumerate([74, 81, 77, 86, 81]):
    add(music, 1.0 + i*1.1, P(m, 2.4, 0.95)*0.18, pan=(-1)**i*0.4)

# ---------- EFFECTS ----------
# wind: band-passed noise, gusting, exterior only
w = bp(noise(N), 60, 700, 2) + 0.4*bp(noise(N), 900, 2400, 2)
gust = 0.6 + 0.4*np.sin(2*np.pi*0.13*t + 1.0) * np.sin(2*np.pi*0.051*t)
sfx += (w * gust * ramp([(0, 0), (INTRO-0.5, 0), (INTRO+0.5, 0.11), (F(20), 0.16), (F(26.3), 0.13), (F(30.5), 0), (T, 0)]))[:, None] * np.array([1.0, 0.85])
# rover: motor tone follows speed (6 units/s, slowing from film 19, stopped at 25) + gravel crunch
ft = t - INTRO; speed = np.where(ft < 19, 6.0, np.clip(6 - (ft - 19), 0, 6)); speed[ft < 0] = 0
freq = 52 + 9*speed; ph = np.cumsum(freq)/SR
motor = (np.sin(2*np.pi*ph) + 0.5*np.sin(4*np.pi*ph) + 0.25*np.sin(6*np.pi*ph)) * (0.6 + 0.4*np.sin(2*np.pi*7*t))
crunch = bp(noise(N), 1500, 5000, 2) * (np.abs(np.sin(2*np.pi*speed*0.9*t)) ** 6)
rover_gain = ramp([(0, 0), (INTRO, 0), (INTRO+0.4, 1), (F(10.8), 1), (F(12), 0.35), (F(17), 0.35), (F(18), 0.6), (F(25), 0.3), (F(25.6), 0), (T, 0)]) * (speed > 0)
sfx += ((lp(motor, 500) * 0.10 + crunch * 0.05) * rover_gain)[:, None]
# thunder after each lightning flash (film seconds, measured from the picture)
def thunder(dur=4.5, big=1.0):
    n = int(dur*SR); tt = np.arange(n)/SR
    crack = hp(noise(n), 1200, 2) * np.exp(-tt*25) * 0.9
    rumble = lp(noise(n), 160, 4) * 9.0 * (np.exp(-tt*0.9) * (1 + 0.6*np.sin(2*np.pi*1.7*tt)**2))
    return (crack + rumble) * big * env(n, 0.005, 1.5)
for ft0, big, d in [(0.67, 0.5, 0.6), (5.0, 1.0, 0.25), (11.5, 0.9, 0.35), (16.0, 0.9, 0.3), (18.0, 1.0, 0.25), (20.5, 0.8, 0.45)]:
    add(sfx, F(ft0 + d), thunder(big=big) * 0.55, pan=rng.uniform(-0.5, 0.5))
# camera fly-overs: whooshes (film 11.0 aerial rise, 16.0 dive, 17.5-24 descent)
def whoosh(dur, f0, f1, amp):
    n = int(dur*SR); src = noise(n); out = np.zeros(n); blk = SR//20
    for k in range(0, n, blk):
        fc = f0 + (f1 - f0)*(k/n); out[k:k+blk] = bp(src[k:k+blk+400], fc*0.7, fc*1.3, 1)[:len(src[k:k+blk])]
    return out * np.sin(np.linspace(0, np.pi, n))**2 * amp
add(sfx, F(10.6), whoosh(1.6, 300, 1800, 0.35), pan=-0.4)
add(sfx, F(15.6), whoosh(1.4, 1600, 400, 0.3), pan=0.4)
add(sfx, F(18.4), whoosh(5.5, 900, 250, 0.22))
# Galo reveal: ceramic chime
def chime(f, dur=2.5):
    n = int(dur*SR); tt = np.arange(n)/SR
    return sum(np.sin(2*np.pi*f*r*tt)*np.exp(-tt*(2.5 + 2*r))/r for r in (1, 2.76, 5.4, 8.9))
add(sfx, F(6.0), chime(1568)*0.12, pan=0.3)
# station doors film 26.34 -> 29.5: clunk, hydraulic hiss, motor whine, end clunk
def clunk(amp=1.0):
    n = int(0.6*SR); tt = np.arange(n)/SR
    return (np.sin(2*np.pi*(70 + 40*np.exp(-tt*20))*tt)*np.exp(-tt*10) + 0.3*bp(noise(n), 200, 1200)*np.exp(-tt*25)) * amp
add(sfx, F(26.3), clunk(0.8))
n = int(3.2*SR); tt = np.arange(n)/SR
hiss = hp(noise(n), 2500, 2) * np.exp(-tt*1.2) * 0.12
whine = np.sin(2*np.pi*np.cumsum(180 + 60*np.sin(np.pi*tt/3.2))/SR) * 0.06 * env(n, 0.3, 0.6)
add(sfx, F(26.4), hiss + whine)
add(sfx, F(29.45), clunk(0.6))
# cafe room: murmur, cup clinks (film 29.5 -> 60)
mur = bp(noise(N), 250, 1800, 2) * (0.6 + 0.4*np.abs(lp(noise(N), 3, 1))*8)
sfx += (mur * ramp([(0, 0), (F(28.8), 0), (F(30.5), 0.05), (F(52), 0.05), (F(54), 0.025), (F(60), 0.02), (F(61), 0), (T, 0)]))[:, None] * np.array([0.9, 1.0])
for x in np.sort(rng.uniform(F(31), F(51), 14)):
    add(sfx, x, chime(rng.uniform(2800, 3600), 0.5)*0.05, pan=rng.uniform(-0.7, 0.7))
# television crowd (distant stadium) film 33.4 -> 52, cheer swell 35.3 -> 38.2
crowd = bp(noise(N), 300, 3000, 2) + 0.5*bp(noise(N), 120, 400, 2)
sfx += (crowd * ramp([(0, 0), (F(33.3), 0), (F(33.8), 0.035), (F(35.2), 0.04), (F(36.0), 0.16), (F(37.6), 0.14), (F(38.6), 0.035), (F(52), 0.03), (F(52.5), 0), (T, 0)]))[:, None] * np.array([1.0, 0.8])
for x in np.sort(rng.uniform(F(35.4), F(37.8), 28)):  # claps
    n = int(0.06*SR); add(sfx, x, bp(noise(n), 800, 4000)*np.exp(-np.arange(n)/SR*70)*0.25, pan=rng.uniform(-0.8, 0.8))
# espresso machine hiss as the bica arrives (film 38.4) and the Galo's sip (film 40.4 -> 42.6)
n = int(1.6*SR); tt = np.arange(n)/SR
add(sfx, F(38.4), hp(noise(n), 3000)*0.08*env(n, 0.1, 0.8) + bp(noise(n), 300, 900)*0.04*env(n, 0.1, 0.8), pan=-0.3)
n = int(1.2*SR); tt = np.arange(n)/SR
sip = bp(noise(n), 1200, 5000, 2) * (0.5 + 0.5*np.sin(2*np.pi*11*tt)) * env(n, 0.15, 0.4) * 0.07
add(sfx, F(41.0), sip, pan=-0.1)
# captain's helmet servo (film 45.3) and arm (film 50.3)
def servo(dur=0.8, f=420):
    n = int(dur*SR); tt = np.arange(n)/SR
    return np.sign(np.sin(2*np.pi*np.cumsum(f + 80*np.sin(np.pi*tt/dur))/SR)) * 0.025 * env(n, 0.05, 0.2)
add(sfx, F(45.3), lp(servo(0.9), 2500), pan=0.2); add(sfx, F(50.3), lp(servo(0.7, 520), 2500), pan=0.3)
# VAR broadcast chime (film 52.0 and 57.0)
for x in (52.0, 57.0):
    add(sfx, F(x), chime(988, 1.2)*0.12); add(sfx, F(x + 0.28), chime(1319, 1.6)*0.12)
# slide transitions
add(sfx, INTRO - 0.7, whoosh(1.2, 400, 2400, 0.25)); add(sfx, F(60) - 0.2, whoosh(1.2, 2000, 300, 0.2))

# ---------- VOICE ----------
s = json.load(open("edit/script.json"))
def load(fn):
    d = subprocess.run(["ffmpeg", "-v", "error", "-i", fn, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(d, np.float32).astype(float)
placed = []
for grp, off in (("intro", 0.0), ("film", INTRO)):
    for i, l in enumerate(s[grp]):
        v = load(f"edit/lines/{grp}{i:02d}.t.wav")
        v = hp(v, 85, 2); v = v / (np.sqrt(np.mean(v**2)) + 1e-9) * 0.1
        add(voice, off + l["at"], v)
        placed.append({"grp": grp, "i": i, "start": off + l["at"], "end": off + l["at"] + len(v)/SR, "caption": l["caption"]})
json.dump(placed, open("edit/voice_placement.json", "w"), indent=1)

# ---------- MIX ----------
# duck music and effects under the voice (music to about 0.08 of full while speaking, rising in pauses)
va = np.abs(voice[:, 0]); venv = np.convolve(va > 0.002, np.ones(int(0.25*SR))/(0.25*SR), mode="same")
venv = lp(np.clip(venv*3, 0, 1), 4, 1)
mus_gain = 0.42 * (1 - 0.78*venv) * ramp([(0, 0), (0.4, 1), (T-2.5, 1), (T-0.2, 0), (T, 0)])
sfx_gain = 0.5 * (1 - 0.75*venv)
def wr(fn, x):
    x = np.clip(x, -1, 1).astype(np.float32)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", fn], input=x.tobytes(), check=True)
mix = music*mus_gain[:, None] + sfx*sfx_gain[:, None] + voice*1.0
mix = np.tanh(mix*1.1)
for name, x in (("music", music*mus_gain[:, None]), ("sfx", sfx*sfx_gain[:, None]), ("voice", voice), ("premix", mix)):
    wr(f"edit/{name}.wav", x)
print("duration", T, "peak", float(np.abs(mix).max()))
