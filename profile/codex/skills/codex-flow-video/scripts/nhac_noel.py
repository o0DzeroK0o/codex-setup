#!/usr/bin/env python3
"""Tự tổng hợp Jingle Bells (giai điệu 1857, đã thuộc phạm vi công cộng): chuông, bass, lục lạc."""
# Phỏng theo bản DIY do người dùng cung cấp, Non-tech làm AI.
import argparse
import math, random, struct, wave
from pathlib import Path
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path, nargs="?", default=Path("jingle-bells.wav"))
path = parser.parse_args().output
if path.suffix.lower() != ".wav" or path.exists():
    parser.error("Choose a new WAV path")


SR, BPM = 48000, 128
BEAT = 60 / BPM
N = int(SR * (64 * BEAT + 0.6))
L, R = [0.0] * N, [0.0] * N
F = {n: 440 * 2 ** ((m - 69) / 12) for n, m in
     dict(C=72, D=74, E=76, F=77, G=79, c=48, d=50, f=53, g=55, e=52, a=57, b=59, x=60, y=64, z=67, w=65, v=62).items()}

def add(t, sig, pan=0.0):
    i = int(t * SR)
    for k, s in enumerate(sig):
        if i + k >= N:
            break
        L[i + k] += s * (1 - pan)
        R[i + k] += s * (1 + pan)

def tone(freq, dur, vol, partials, decay):
    out = []
    for k in range(int(dur * SR)):
        t = k / SR
        env = min(1, t / 0.004) * math.exp(-t * decay) * min(1, (dur - t) / 0.03)
        out.append(vol * env * sum(a * math.sin(2 * math.pi * freq * h * t) for h, a in partials))
    return out

def jingle(vol):
    out, prev = [], 0.0
    for k in range(int(0.09 * SR)):
        t = k / SR
        n = random.uniform(-1, 1)
        hp, prev = n - prev, n
        out.append(vol * math.exp(-t * 45) * (0.6 * hp + 0.4 * math.sin(2 * math.pi * 6200 * t)))
    return out

A = "E1 E1 E2 E1 E1 E2 E1 G1 C1.5 D.5 E4 F1 F1 F1.5 F.5 F1 E1 E1 E.5 E.5"
tune = (A + " E1 D1 D1 E1 D2 G2 " + A + " G1 G1 F1 D1 C4").split()
chords = "C C C C F C D G C C C C F C G C".split()
CH = dict(C=("c", "g", "xyz"), F=("f", "c", "xwz"), G=("g", "d", "vzb"), D=("d", "a", "vwa"))

random.seed(1)
t = 0.0
for n in tune:
    d = float(n[1:]) * BEAT
    add(t, tone(F[n[0]], d + 0.35, 0.30, [(1, 1), (2, .35), (3, .12), (4.2, .10)], 3.2), 0.1)
    t += d
for bar, c in enumerate(chords):
    root, fifth, triad = CH[c]
    for beat in range(4):
        at = (bar * 4 + beat) * BEAT
        if beat % 2 == 0:
            add(at, tone(F[root if beat == 0 else fifth], BEAT * 0.9, 0.22, [(1, 1), (2, .3)], 3.5))
        else:
            for i, note in enumerate(triad):
                add(at, tone(F[note], BEAT * 0.45, 0.05, [(1, 1), (2, .4), (3, .2)], 7), -0.2 + i * 0.2)
        add(at, jingle(0.10), -0.3)
        add(at + BEAT / 2, jingle(0.06), 0.3)

peak = max(max(map(abs, L)), max(map(abs, R)))
with path.open("xb") as file, wave.open(file, "wb") as w:
    w.setparams((2, 2, SR, 0, "NONE", "not compressed"))
    for start in range(0, N, SR):
        w.writeframes(b"".join(struct.pack("<hh", int(a / peak * 26000), int(b / peak * 26000))
                               for a, b in zip(L[start:start+SR], R[start:start+SR])))
print(path)
