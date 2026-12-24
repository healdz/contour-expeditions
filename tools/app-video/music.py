"""Original music for the app explainer video, made entirely in code (no samples, so nothing to license).
Warm plucked strings over a soft pad, 98 bpm. The last chord lands when the end card appears.
Usage: python3 music.py OUT.wav"""
import sys, wave
import numpy as np
SR, LEN, END = 48000, 29.65, 26.95      # total length and the moment the end card starts (see edl.py)
BAR = END / 11; BEAT = BAR / 4; E8 = BEAT / 2
rng = np.random.default_rng(7)
N = int(SR * (LEN + 4)); dry = np.zeros((N, 2)); wet = np.zeros((N, 2))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

def put(sig, t, vol, pan=0.0, send=0.3):
    i = int(max(0, t) * SR); sig = sig[: N - i]
    st = np.stack([sig * np.cos((pan + 1) * np.pi / 4), sig * np.sin((pan + 1) * np.pi / 4)], 1) * vol
    dry[i:i + len(sig)] += st; wet[i:i + len(sig)] += st * send

def pluck(m, dur=2.2, bright=0.5):      # Karplus-Strong string, tuned with a fractional delay
    n = int(dur * SR); period = SR / hz(m) - 0.5; p = int(period); fr = period - p
    x = rng.uniform(-1, 1, p + 1)
    for _ in range(int(3 + (1 - bright) * 8)): x = (x + np.roll(x, 1)) / 2
    x -= x.mean(); x /= np.abs(x).max(); y = np.zeros(n + p + 2); y[:p + 1] = x; damp = 0.996
    for s in range(p + 2, n, p - 1):    # block-wise: every block only needs earlier samples
        e = min(n, s + p - 1); k = np.arange(s, e)
        d = lambda q: (1 - fr) * y[q] + fr * y[q - 1]
        y[s:e] = damp * 0.5 * (d(k - p) + d(k - p - 1))
    y = y[:n]; y[-2400:] *= np.linspace(1, 0, 2400); return y

def pad(notes, dur):
    n = int((dur + 1.2) * SR); t = np.arange(n) / SR; out = np.zeros(n)
    for m in notes:
        for det in (-0.06, 0.05):
            f = hz(m + det)
            for h, a in ((1, 1), (2, .28), (3, .10), (4, .04)): out += a * np.sin(2 * np.pi * f * h * t + rng.uniform(0, 6.28))
    env = np.minimum(1, t / 0.7) * np.clip((dur + 1.2 - t) / 1.2, 0, 1); return out * env / len(notes)

def bass(m, dur):
    t = np.arange(int(dur * SR)) / SR; f = hz(m)
    s = np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) + .12 * np.sin(6 * np.pi * f * t)
    return s * np.minimum(1, t / .012) * np.exp(-t * 1.1) * np.clip((dur - t) / .08, 0, 1)

def bell(m, dur=2.0):
    t = np.arange(int(dur * SR)) / SR; f = hz(m)
    return (np.sin(2 * np.pi * f * t + 1.1 * np.exp(-t * 6) * np.sin(4 * np.pi * f * t))) * np.minimum(1, t / .006) * np.exp(-t * 2.4)

def kick():
    t = np.arange(int(.32 * SR)) / SR
    return np.sin(2 * np.pi * (48 * t + 60 * (1 - np.exp(-t * 32)) / 32)) * np.exp(-t * 13) * np.minimum(1, t / .003)

def shaker():
    n = int(.09 * SR); x = np.diff(rng.normal(0, 1, n + 2), 2); t = np.arange(n) / SR
    return x / np.abs(x).max() * np.minimum(1, t / .018) * np.exp(-t * 45)

D, A, Bm, G, Em = [50, 57, 62, 66, 69], [49, 57, 61, 64, 69], [47, 54, 62, 66, 71], [43, 55, 62, 67, 71], [40, 55, 59, 64, 71]
Asus = [45, 57, 62, 64, 69]
prog = [D, D, A, Bm, G, D, A, Bm, G, Em, Asus]
pat = [0, 2, 3, 4, 2, 3, 4, 3]                       # one string per eighth note
tune = {4: [(0, 74), (2, 71), (3, 69)], 5: [(0, 66), (1.5, 69), (3, 74)], 6: [(0, 73), (2, 69)], 7: [(0, 74), (1.5, 78), (3, 76)],
        8: [(0, 74), (2, 71), (3, 74)], 9: [(0, 76), (1.5, 74), (3, 71)], 10: [(0, 74), (2, 73)]}
for b, ch in enumerate(prog):
    t0 = b * BAR; grow = min(1, .62 + b * .06)
    for i, s in enumerate(pat):
        hum = rng.normal(0, .004); put(pluck(ch[s], bright=.55 if i % 4 == 0 else .4), t0 + i * E8 + hum, (.30 if i % 4 == 0 else .21) * grow, (-.35, .05, .35, -.1)[i % 4], .35)
    put(pad([m if m >= 55 else m + 12 for m in ch[1:]], BAR), t0 - .25 if b else 0, .055 * grow, 0, .5)
    if b >= 1:
        put(bass(ch[0] - 12 if ch[0] > 45 else ch[0], BEAT * 2.4), t0, .20); put(bass(ch[0] - 12 if ch[0] > 45 else ch[0], BEAT * 1.4), t0 + BEAT * 2.5, .14)
    if b >= 3:
        for q in range(4): put(kick(), t0 + q * BEAT, .30 if q % 2 == 0 else .20, 0, .04)
        for q in range(8): put(shaker(), t0 + q * E8 + rng.normal(0, .003), .055 if q % 2 else .03, .3, .15)
    for beat, m in tune.get(b, []): put(bell(m), t0 + beat * BEAT, .085, .15, .8)
for i, m in enumerate([38, 50, 57, 62, 66, 69, 74]): put(pluck(m, 4.0, .5), END + i * .035, .26, (i - 3) * .12, .5)   # final strum
put(pad([57, 62, 66, 69], 2.2), END - .1, .07, 0, .6); put(bass(38, 2.6), END, .22); put(kick(), END, .3); put(bell(86, 2.5), END + .28, .05, .2, 1)

n = int(2.2 * SR); t = np.arange(n) / SR                # small hall reverb
ir = rng.normal(0, 1, (n, 2)) * np.exp(-t * 3.2)[:, None]; ir = (ir + np.roll(ir, 1, 0) + np.roll(ir, 2, 0) + np.roll(ir, 3, 0)) / 4
ir[: int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); F = 1 << int(np.ceil(np.log2(N + n)))
rev = np.fft.irfft(np.fft.rfft(wet, F, 0) * np.fft.rfft(ir, F, 0), F, 0)[:N]
mix = (dry + .55 * rev)[: int(LEN * SR)]
spec = np.fft.rfft(mix, axis=0); fr = np.fft.rfftfreq(len(mix), 1 / SR); spec *= (fr / np.sqrt(fr ** 2 + 32 ** 2))[:, None]; mix = np.fft.irfft(spec, len(mix), 0)
mix *= 10 ** (-17 / 20) / np.sqrt((mix ** 2).mean()); mix = np.tanh(mix * 1.05) / 1.05
mix *= min(1, 10 ** (-1.5 / 20) / np.abs(mix).max())
f = int(.9 * SR); mix[-f:] *= (np.cos(np.linspace(0, np.pi, f)) / 2 + .5)[:, None]; mix[:240] *= np.linspace(0, 1, 240)[:, None]
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
for a in range(0, 30, 3): s = mix[a * SR:(a + 3) * SR]; print(f"{a:2d}s rms {20*np.log10(np.sqrt((s**2).mean())):.1f} dB peak {np.abs(s).max():.2f}")
