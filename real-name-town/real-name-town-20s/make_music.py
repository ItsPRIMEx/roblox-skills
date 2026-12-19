"""Original 20 s music bed for the Real Name Town 20 s cut.

Quirky, slightly eerie minor-key town tune: 120 bpm, 10 bars of 4/4, A minor.
Plucked arps, celesta melody, bouncy sub bass, soft pad, shaker, soft thump.
Outputs audio/music.wav (44.1 kHz stereo) and audio/music.mp3.
"""
import os
import subprocess
import wave

import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
BPM = 120.0
BEAT = 60.0 / BPM          # 0.5 s
BARS = 10
DUR = BARS * 4 * BEAT      # 20.0 s
N = int(round(DUR * SR))
rng = np.random.default_rng(2019)


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


# note names -> midi
NAME = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def n(token):
    """e.g. 'A4', 'G#3' -> midi number."""
    if token[1] in "#b":
        return 12 * (int(token[2:]) + 1) + NAME[token[:2]]
    return 12 * (int(token[1:]) + 1) + NAME[token[0]]


def add(buf, start_s, sig, pan=0.0, gain=1.0):
    """Mix mono sig into stereo buffer at start_s (pan -1..1)."""
    i = int(round(start_s * SR))
    if i >= N or i + len(sig) <= 0:
        return
    s = sig[: max(0, N - i)]
    if i < 0:
        s = s[-i:]
        i = 0
    l = np.cos((pan + 1) * np.pi / 4)
    r = np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(s), 0] += s * l * gain
    buf[i:i + len(s), 1] += s * r * gain


def pluck(freq, dur=0.55):
    t = np.arange(int(dur * SR)) / SR
    amps = [1.0, 0.45, 0.28, 0.16, 0.09, 0.05]
    decs = [7.0, 11.0, 15.0, 20.0, 26.0, 33.0]
    x = np.zeros_like(t)
    for h, (a, d) in enumerate(zip(amps, decs), start=1):
        x += a * np.sin(2 * np.pi * freq * h * t) * np.exp(-t * d)
    x *= np.minimum(1.0, t / 0.003)
    x *= np.minimum(1.0, (dur - t) / 0.02)
    return x


def celesta(freq, dur=1.5):
    t = np.arange(int(dur * SR)) / SR
    parts = [(1.0, 1.0, 2.4), (2.0, 0.22, 4.0), (2.76, 0.30, 6.5), (5.4, 0.10, 11.0)]
    x = np.zeros_like(t)
    for mult, a, d in parts:
        x += a * np.sin(2 * np.pi * freq * mult * t + 0.3 * mult) * np.exp(-t * d)
    x *= np.minimum(1.0, t / 0.002)
    x *= np.minimum(1.0, (dur - t) / 0.04)
    return x


def bass(freq, dur=0.46):
    t = np.arange(int(dur * SR)) / SR
    x = np.sin(2 * np.pi * freq * t) + 0.28 * np.sin(2 * np.pi * 2 * freq * t) + 0.08 * np.sin(2 * np.pi * 3 * freq * t)
    env = np.minimum(1.0, t / 0.008) * np.exp(-t * 2.2) * np.minimum(1.0, (dur - t) / 0.03)
    return np.tanh(1.6 * x * env) * 0.8


def pad(freqs, dur):
    t = np.arange(int(dur * SR)) / SR
    x = np.zeros_like(t)
    for f in freqs:
        for det in (-0.004, 0.0, 0.005):
            x += np.sin(2 * np.pi * f * (1 + det) * t + rng.uniform(0, 6.28))
    env = np.minimum(1.0, t / 0.35) * np.minimum(1.0, (dur - t) / 0.35)
    return x * env / (len(freqs) * 3)


def shaker(dur=0.07, tone=7000.0):
    t = np.arange(int(dur * SR)) / SR
    noise = rng.standard_normal(len(t))
    sos = butter(2, [tone * 0.6, tone * 1.6], btype="bandpass", fs=SR, output="sos")
    return sosfilt(sos, noise) * np.exp(-t * 55.0) * np.minimum(1.0, t / 0.002)


def thump(dur=0.22):
    t = np.arange(int(dur * SR)) / SR
    f = 105.0 * np.exp(-t * 14.0) + 42.0
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 16.0) * np.minimum(1.0, t / 0.004)


def rim(dur=0.09):
    t = np.arange(int(dur * SR)) / SR
    noise = rng.standard_normal(len(t))
    sos = butter(2, [900, 3500], btype="bandpass", fs=SR, output="sos")
    return (sosfilt(sos, noise) * 0.8 + 0.5 * np.sin(2 * np.pi * 620 * t)) * np.exp(-t * 60.0)


def reverb(x, decay=1.5, wet=0.22):
    out = np.zeros_like(x)
    for ch in range(2):
        n_ir = int(decay * SR)
        t = np.arange(n_ir) / SR
        ir = rng.standard_normal(n_ir) * np.exp(-t * 4.2)
        sos = butter(2, [220, 5200], btype="bandpass", fs=SR, output="sos")
        ir = sosfilt(sos, ir)
        ir[: int(0.012 * SR)] *= 0.0
        ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
        w = fftconvolve(x[:, ch], ir)[: len(x)]
        out[:, ch] = x[:, ch] * (1 - wet * 0.35) + w * wet
    return out


# ------------------------------------------------------------------ arrangement
# one chord per bar (2 s): Am Am F F C C Dm E Am Am
CHORDS = {
    "Am": (["A2", "A3", "C4", "E4", "A4"], "A2", "A3", "E3"),
    "F":  (["F2", "F3", "A3", "C4", "F4"], "F2", "F3", "C3"),
    "C":  (["C3", "G3", "C4", "E4", "G4"], "C2", "C3", "G2"),
    "Dm": (["D3", "A3", "D4", "F4", "A4"], "D2", "D3", "A2"),
    "E":  (["E2", "E3", "G#3", "B3", "E4"], "E2", "E3", "B2"),
}
PROG = ["Am", "Am", "F", "F", "C", "C", "Dm", "E", "Am", "Am"]

melody_bus = np.zeros((N, 2), dtype=np.float64)   # celesta + pad (reverb)
pluck_bus = np.zeros((N, 2), dtype=np.float64)    # plucks (some reverb)
rhythm_bus = np.zeros((N, 2), dtype=np.float64)   # bass, perc (dry)
bass_bus = np.zeros((N, 2), dtype=np.float64)

# arpeggio patterns (8th notes, 8 per bar): indexes into chord tone list (root3, fifth, oct, third, ...)
for bi, ch in enumerate(PROG):
    tones, root, root3, fifth = CHORDS[ch]
    tm = [n(x) for x in tones]
    # ---- plucked arpeggio: 8th notes cycling chord tones up/down
    seq = [tm[1], tm[2], tm[3], tm[2], tm[4], tm[3], tm[2], tm[3]]
    for k in range(8):
        t0 = bi * 4 * BEAT + k * 0.5 * BEAT
        vel = 0.62 if k % 2 == 0 else 0.46
        pan = -0.45 + 0.9 * ((k * 3) % 8) / 7.0
        add(pluck_bus, t0, pluck(midi(seq[k]), 0.55), pan=pan, gain=0.34 * vel)
    # extra high sparkle on off-beats 4 and 6 (celesta)
    for k in (1, 3, 5, 7):
        t0 = bi * 4 * BEAT + k * 0.5 * BEAT
        add(melody_bus, t0, celesta(midi(tm[4] + 12) if k == 3 else midi(tm[2] + 12), 0.55),
            pan=0.35 if k % 4 == 1 else -0.35, gain=0.055)
    # ---- bass: bouncy [root, root, fifth, root] with the low root an octave down
    b = [midi(n(root)), midi(n(root3)), midi(n(fifth)), midi(n(root3))]
    for k, step in enumerate([0.0, 1.0, 1.75, 2.5, 3.25]):
        note = b[[0, 1, 2, 1, 0][k]] * (0.5 if k in (0, 4) else 1.0)
        add(bass_bus, bi * 4 * BEAT + step * BEAT, bass(note, 0.44 if k in (0, 4) else 0.30), pan=0.0, gain=0.42)
    # ---- pad chord (held for the bar, overlapping tail)
    chord = [midi(n(x)) for x in tones[:4]]
    add(melody_bus, bi * 4 * BEAT, pad(chord, 2.25), pan=0.1, gain=0.16)

    # ---- percussion: shaker 16ths, thump on 1 & 3, rim on 2 & 4
    for s16 in range(16):
        t0 = bi * 4 * BEAT + s16 * 0.25 * BEAT
        acc = 1.0 if s16 % 4 == 2 else (0.65 if s16 % 2 == 0 else 0.32)
        add(rhythm_bus, t0, shaker(0.06, 6200.0 + 600 * (s16 % 2)), pan=0.3 if s16 % 2 else -0.25, gain=0.075 * acc)
    for beat in (0.0, 2.0):
        add(rhythm_bus, bi * 4 * BEAT + beat * BEAT, thump(0.2), pan=0.0, gain=0.42)
    for beat in (1.0, 3.0):
        add(rhythm_bus, bi * 4 * BEAT + beat * BEAT, rim(0.08), pan=0.18, gain=0.11)

# ---- celesta melody (beat, note, dur_beats)
MEL = [
    (0, "E5", .5), (0.5, "A5", .5), (1, "E5", .5), (1.5, "C5", .5), (2, "B4", .5), (2.5, "C5", .5), (3, "A4", 1),
    (4, "A4", .5), (4.5, "C5", .5), (5, "E5", .5), (5.5, "D5", .5), (6, "C5", .5), (6.5, "B4", .5), (7, "A4", 1),
    (8, "C5", .5), (8.5, "F5", .5), (9, "E5", .5), (9.5, "C5", .5), (10, "A4", .5), (10.5, "C5", .5), (11, "F5", .5), (11.5, "E5", .5),
    (12, "D5", .5), (12.5, "C5", .5), (13, "A4", .5), (13.5, "C5", .5), (14, "F4", .5), (14.5, "A4", .5), (15, "C5", 1),
    (16, "E5", .5), (16.5, "G5", .5), (17, "E5", .5), (17.5, "D5", .5), (18, "C5", .5), (18.5, "E5", .5), (19, "G4", .5), (19.5, "A4", .5),
    (20, "C5", .5), (20.5, "E5", .5), (21, "G5", .5), (21.5, "E5", .5), (22, "D5", .5), (22.5, "C5", .5), (23, "E5", 1),
    (24, "D5", .5), (24.5, "F5", .5), (25, "A5", .5), (25.5, "F5", .5), (26, "E5", .5), (26.5, "D5", .5), (27, "C5", .5), (27.5, "D5", .5),
    (28, "B4", .5), (28.5, "E5", .5), (29, "G#4", .5), (29.5, "B4", .5), (30, "E5", .5), (30.5, "D5", .5), (31, "B4", 1),
    (32, "A4", .5), (32.5, "C5", .5), (33, "E5", .5), (33.5, "A5", .5), (34, "G5", .5), (34.5, "E5", .5), (35, "C5", .5), (35.5, "D5", .5),
    (36, "E5", .5), (36.5, "B4", .5), (37, "A4", 2.0),
]
for beat, note, db in MEL:
    t0 = beat * BEAT
    g = 0.20 if beat < 36 else 0.23
    add(melody_bus, t0, celesta(midi(n(note)), min(1.8, max(0.6, db * BEAT * 1.6))), pan=-0.12 + 0.25 * np.sin(beat * 0.9), gain=g)

# ---- reverb on melodic buses, light glue on plucks
mel = reverb(melody_bus, 1.8, wet=0.30)
plk = reverb(pluck_bus, 0.9, wet=0.14)
mix = mel + plk * 0.95 + bass_bus * 1.0 + rhythm_bus * 1.0

# high-pass rumble, gentle tone shaping
mix = sosfilt(butter(2, 28.0, btype="highpass", fs=SR, output="sos"), mix, axis=0)
# soft glue compression (peak-ish envelope follower, slow)
env = np.maximum(np.abs(mix[:, 0]), np.abs(mix[:, 1]))
win = int(0.05 * SR)
env = np.convolve(env, np.ones(win) / win, mode="same")
gain = 1.0 / np.maximum(1.0, env / 0.35) ** 0.45
mix *= gain[:, None]

# fades: 20 ms in, 1.0 s out (bs.py also fades its own last 1 s)
fi = int(0.02 * SR)
fo = int(1.0 * SR)
mix[:fi] *= np.linspace(0, 1, fi)[:, None]
mix[-fo:] *= (np.linspace(1, 0, fo) ** 1.3)[:, None]

# normalize to -1.5 dBFS peak, write
peak = float(np.max(np.abs(mix))) or 1.0
mix = mix / peak * 10 ** (-1.5 / 20)
rms = 20 * np.log10(np.sqrt(np.mean(mix ** 2)) + 1e-12)
print(f"music: {DUR:.3f}s  peak {20*np.log10(peak):.2f} dB -> -1.5 dBFS  rms {rms:.2f} dBFS")

os.makedirs("audio", exist_ok=True)
wav_path = os.path.join("audio", "music.wav")
mp3_path = os.path.join("audio", "music.mp3")
with wave.open(wav_path, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav_path, "-c:a", "libmp3lame", "-b:a", "192k", mp3_path], check=True)
print("wrote", wav_path, "and", mp3_path)
