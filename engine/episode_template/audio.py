"""Voice + SFX: combustion sounds are generated from the same crank-angle curves as the picture. Tonal/short only, no noise beds."""
import json, os, re, subprocess, wave, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, "build"); SR = 48000
TL = json.load(open(os.path.join(B, "timeline.json"), encoding="utf-8")); TOTAL = TL["total"]; N = int((TOTAL + 1) * SR); t = np.arange(N) / SR; rng = np.random.default_rng(4)
cuts = json.load(open(os.path.join(B, "anchors.json")))["cuts"]
S = lambda x: int(x * SR); BG = .15; DK = .34
def env(n, a, d): x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / d)
def band(n, lo, hi): f = np.fft.rfft(rng.standard_normal(n)); fr = np.fft.rfftfreq(n, 1 / SR); f[(fr < lo) | (fr > hi)] = 0; y = np.fft.irfft(f, n); return y / (abs(y).max() + 1e-9)
sfx = np.zeros(N); voice = np.zeros(N)
def put(at, y, g=1., buf=None):
    buf = sfx if buf is None else buf; i = S(at)
    if 0 <= i < N: j = min(N, i + len(y)); buf[i:j] += y[:j - i] * g
def thump(f0=95, d=.32): n = S(d); x = np.arange(n) / SR; p = 2 * np.pi * (48 * x + (f0 - 48) * .045 * (1 - np.exp(-x / .045))); return np.tanh(2.2 * np.sin(p) * env(n, .002, .09)) + .5 * band(n, 180, 1400) * env(n, .001, .035)
def boom(): return np.concatenate([thump(130, .5)]) + .5 * band(S(.5), 100, 900) * env(S(.5), .002, .12)
def tick(f=1800, d=.05): n = S(d); x = np.arange(n) / SR; return np.sin(2 * np.pi * f * x) * env(n, .0008, .012) + .5 * np.sin(2 * np.pi * f * 1.53 * x) * env(n, .0008, .008)
def clank(): n = S(.35); x = np.arange(n) / SR; return sum(np.sin(2 * np.pi * f * x) * env(n, .001, d) * g for f, d, g in ((620, .06, .6), (1430, .09, .4), (2310, .05, .3), (3370, .03, .2))) + .4 * band(n, 300, 3000) * env(n, .001, .015)
def whoosh(d=.36): n = S(d); x = np.arange(n) / n; w = np.sin(np.pi * x) ** 2; return (band(n, 250, 1100) * (1 - x) + band(n, 700, 2600) * x) * w
def rise(d, a, b): n = S(d); x = np.arange(n) / SR; f = a * (b / a) ** (x / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / d) ** .7
def ding(f=880): n = S(.5); x = np.arange(n) / SR; return (np.sin(2 * np.pi * f * x) + .4 * np.sin(4 * np.pi * f * x)) * env(n, .002, .12)
def fires(K, a, b, every, first=360):
    """times when crank angle passes first + k*every inside [a,b]"""
    x = np.arange(a, b, 1 / 2000); th = np.interp(x, *zip(*K)); k = np.floor((th - first) / every); return x[1:][np.diff(k) > 0]
def scream(a, b, f0, f1, g):                                # inline-four exhaust note: firing-rate harmonic stack (tonal)
    n = S(b - a); x = np.arange(n) / SR; u = np.clip(x / (b - a), 0, 1); f = f0 * (f1 / f0) ** (1 - (1 - np.clip(u * 1.6, 0, 1)) ** 2) * (1 + .006 * np.sin(2 * np.pi * 6 * x)); p = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(k * p + k * .7) * am for k, am in ((.5, .5), (1, 1), (1.5, .3), (2, .7), (3, .4), (4, .28), (5, .15))); y = np.tanh(y * .9); y *= np.minimum(1, x / .06) * np.minimum(1, (b - a - x) / .12); put(a, y, g)
def boing(f=300, d=.28): n = S(d); x = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-x / .05) + .12 * np.sin(2 * np.pi * 14 * x))) / SR) * env(n, .004, .09)
def spark(k=4): y = np.zeros(S(.9)); [y.__setitem__(slice(S(.07 * i), S(.07 * i) + S(.5)), y[S(.07 * i):S(.07 * i) + S(.5)] + ding(1200 * 1.19 ** i)) for i in range(k)]; return y
def spool(d, a, b_, g=1.):                                    # turbo whistle: pure tone gliding up (tonal, no hiss)
    n = S(d); x = np.arange(n) / SR; f = a * (b_ / a) ** ((x / d) ** .7); p = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(p) + .35 * np.sin(1.5 * p) + .15 * np.sin(2.01 * p)) * np.minimum(1, x / (d * .35)) * np.minimum(1, (d - x) / .12) * g
def psst(): n = S(.34); x = np.arange(n) / SR; return band(n, 1800, 5200) * env(n, .004, .07) * (1 + .5 * np.sin(2 * np.pi * 26 * x))
def snore(): n = S(.75); x = np.arange(n) / SR; f = 88 + 26 * np.sin(np.pi * x / .75); return np.sin(2 * np.pi * np.cumsum(f) / SR) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 27 * x))) * np.sin(np.pi * x / .75) ** 1.4
def pop_(): n = S(.7); x = np.arange(n) / SR; y = np.zeros(n); y[:S(.5)] += boom(); y += .9 * band(n, 300, 5000) * env(n, .001, .05); y += .30 * band(n, 1500, 5200) * np.minimum(1, x / .03) * np.exp(-x / .22) * (x > .02); return y
def bounce(g=1): return thump(150, .26) + .25 * np.pad(boing(170, .24), (0, S(.26) - S(.24)))
def roll(d, a, b_): n = S(d); x = np.arange(n) / SR; f = np.interp(x, [0, d * .5, d], [a, b_, a]); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / d) ** .6 * (.7 + .3 * np.sin(2 * np.pi * 11 * x))
def glug(): return sum(np.pad(np.sin(2 * np.pi * np.cumsum(np.linspace(190 + 40 * k, 420 + 60 * k, S(.09))) / SR) * env(S(.09), .006, .03), (S(.10 * k), S(.40) - S(.10 * k) - S(.09))) for k in range(3))
def horn(): n = S(.35); x = np.arange(n) / SR; return sum(np.sin(2 * np.pi * f * x) for f in (392, 494)) * .5 * np.minimum(1, x / .01) * np.minimum(1, (.35 - x) / .05)
def slam(g=1): return g * (boom() + .55 * np.pad(clank(), (0, S(.5) - S(.35))))
def squish(d=.35): n = S(d); x = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(240 - 130 * np.sin(np.pi * x / d)) / SR) * np.sin(np.pi * x / d) ** .8
def creak(): n = S(.45); x = np.arange(n) / SR; return np.sign(np.sin(2 * np.pi * np.cumsum(150 + 90 * x / .45) / SR)) * .3 * (.5 + .5 * np.sin(2 * np.pi * 31 * x)) * np.sin(np.pi * x / .45)
def ratchet(k, gap=.07): y = np.zeros(S(gap * k + .1)); [y.__setitem__(slice(S(gap * i), S(gap * i) + S(.05)), y[S(gap * i):S(gap * i) + S(.05)] + tick(1500 + 60 * i)) for i in range(k)]; return y
def jingle(): y = np.zeros(S(1.2)); [y.__setitem__(slice(S(a), S(a) + S(.5)), y[S(a):S(a) + S(.5)] + ding(f)) for a, f in ((0, 1319), (.14, 1319), (.28, 1319), (.50, 1319), (.62, 1568), (.70, 1047))]; return y
def skid(d, f): n = S(d); x = np.arange(n) / SR; return sum(np.sin(2 * np.pi * np.cumsum(f * m * (1 + .03 * np.sin(2 * np.pi * 9 * x) - .12 * x / d)) / SR) * g for m, g in ((1, 1), (1.51, .5), (2.02, .3))) * np.minimum(1, x / .04) * np.minimum(1, (d - x) / .12)
def spin(d, a, b_): n = S(d); x = np.arange(n) / SR; f = np.interp(x, [0, d * .3, d], [a * .7, a, b_]); p = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(p) + .4 * np.sin(2.02 * p)) * (.65 + .35 * np.sin(p / 9)) * np.minimum(1, x / .1) * np.minimum(1, (d - x) / .15)
def jhorn(): return np.concatenate([horn()[:S(.16)], np.zeros(S(.05)), horn()])
def cry(d=.62):                                              # cartoon baby wail: vibrato tone with two formants
    n = S(d); x = np.arange(n) / SR; f = (430 + 170 * np.sin(np.pi * np.clip(x / d, 0, 1)) ** .7) * (1 + .03 * np.sin(2 * np.pi * 7 * x)); p = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(p) + .7 * np.sin(2 * p) + .45 * np.sin(3 * p) + .2 * np.sin(4 * p)) * .4 * np.minimum(1, x / .06) * np.minimum(1, (d - x) / .14)
def pulse(): return np.concatenate([thump(120, .4)])
def suck(d=1.2): return rise(d, 620, 190)
# hum(): soft electric-motor tone, tonal only
def hum(d, a, b_): n = S(d); x = np.arange(n) / SR; f = np.interp(x, [0, d], [a, b_]); p = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(p) + .35 * np.sin(2 * p) + .12 * np.sin(3.01 * p)) * np.minimum(1, x / .12) * np.minimum(1, (d - x) / .15)
# hook
def buzz(d, f=2100): n = S(d); x = np.arange(n) / SR; return np.sin(2 * np.pi * f * x) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 34 * x))) * np.sin(np.pi * x / d)
def shiver(d=.9): n = S(d); x = np.arange(n) / SR; return np.sin(2 * np.pi * 1320 * x) * (np.sin(2 * np.pi * 11 * x) > .2) * np.sin(np.pi * x / d) ** .6
def cool(k=5): y = np.zeros(S(.9)); [y.__setitem__(slice(S(.08 * i), S(.08 * i) + S(.5)), y[S(.08 * i):S(.08 * i) + S(.5)] + ding(2093 / 1.12 ** i)) for i in range(k)]; return y
def chug(a, b, every, g): [put(x, thump(70, .22), g) for x in np.arange(a, b, every)]
def kettle(d, a=1500, b_=2300): n = S(d); x = np.arange(n) / SR; f = a * (b_ / a) ** np.clip(x / (d * .5), 0, 1) * (1 + .012 * np.sin(2 * np.pi * 9 * x)); p = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(p) + .4 * np.sin(1.5 * p)) * np.minimum(1, x / .06) * np.minimum(1, (d - x) / (d * .45))
def bubbles(a, b, every, g, hi=1.):                             # short tonal plops
    r = np.random.default_rng(int(a * 100))
    for k, x in enumerate(np.arange(a, b, every)): f = hi * (300 + 380 * r.random()); m = S(.08); q = np.arange(m) / SR; put(x + .03 * r.random(), np.sin(2 * np.pi * np.cumsum(f * (1 + 6 * q)) / SR) * env(m, .004, .022), g)
def steamb(): return np.pad(psst(), (0, S(.1)))
from gt import *
# junk shop
put(.02, slam(), .34); put(.06, spark(4), .08); put(1.30, clank(), .26); put(1.32, thump(120, .25), .35); put(2.18, ding(784), .08); put(3.18, ding(988), .08); put(4.14, whoosh(.3), .10); put(4.22, spark(6), .12); [put(4.5 + .075 * k, tick(1700 + 40 * k, .04), .13) for k in range(8)]; put(5.12, ding(1319), .12)
put(6.0, clank(), .22); put(7.32, rise(.5, 220, 660), .09); put(7.9, boing(300, .3), .08); [put(8.66 + .17 * k, creak()[:S(.13)] * np.linspace(1, 0, S(.13)), .16) for k in range(6)]; put(9.65, ding(784), .08); put(10.68, spark(3), .07); put(11.05, boing(260, .35), .09)
# next morning
put(12.0, ding(988), .08); put(12.12, ding(1319), .07); put(13.14, squish(.4), .18); put(13.2, thump(90, .3), .3); put(14.18, tick(2200, .06), .25); [put(14.62 + .36 * k, ding(1047), .10) for k in range(3)]; put(15.9, cry(.6), .05); put(16.75, cry(.5), .045); [put(16.2 + .3 * k, thump(260, .08), .10) for k in range(4)]; put(17.88, boing(230, .35), .09); put(18.95, pop_(), .18); put(19.09, slam(), .22)
# the ride in through the tail pipe
put(19.97, whoosh(.36), .14); put(20.9, boing(320, .28), .10); put(T_DV - .30, rise(.30, 240, 520), .13); put(T_DV - .02, whoosh(.60), .30); put(T_DV + .42, rise(.26, 900, 260), .18); put(T_IN - .02, thump(130, .3), .45); [put(T_IN + .10 + k * .13, tick(1100 + 160 * k), .15) for k in range(5)]
put(T_CT - .08, whoosh(.40), .22); put(T_MU, clank(), .18); put(T_MU + .30, boing(320, .28), .11); [put(25.33 + k * .20, thump(120 - 9 * k, .18), .30 * .74 ** k) for k in range(7)]; put(26.76, ding(1175), .10); put(T_FL, whoosh(.4), .20); put(T_FL + .1, rise(.8, 300, 640), .07)
put(T_BR - .05, skid(.45, 760), .11); put(T_TG + .34, slam(), .34); put(31.0, boing(180, .45), .12); put(T_TU, clank(), .24); put(T_TU + .42, clank(), .18); put(T_GO, whoosh(.5), .22); put(T_GO + .05, rise(.6, 300, 900), .10); put(T_CY, thump(110, .3), .40); put(T_VA, boing(260, .28), .14); put(T_VA + .27, bounce(), .26); put(T_VA + .33, rise(T_BM - T_VA - .36, 260, 980), .14)
put(T_BM, boom(), .95); put(T_BM, thump(80, .6), .75); put(35.9, ding(784), .07); [put(36.2 + .42 * k, thump(85, .2), .20) for k in range(6)]; put(38.13, slam(), .26); put(38.16, ding(277), .11)
# the healthy one
put(T_GN, whoosh(.3), .16); put(T_GN + .16, thump(110, .3), .45); put(T_GN + .18, clank(), .24); put(39.5, spark(4), .08); put(T_HC, whoosh(.34), .15); put(40.6, ding(988), .08); put(41.0, buzz(.35, 420), .05); put(T_HD, rise(.7, 420, 1300), .09); [put(T_HD + .06 * k, tick(1500 + 45 * k, .04), .10) for k in range(16)]
put(T_MT, whoosh(.34), .14); put(43.7, cool(6), .07); [(put(x, ding(f), .14), put(x, thump(150, .18), .3)) for x, f in ((T_PT, 1047), (T_PD, 1319), (T_RH, 1568))]; put(T_MM, spark(6), .13); put(48.08, ding(1175), .08); put(48.66, spark(5), .10); [put(48.7 + .08 * k, tick(1700 + 40 * k, .04), .11) for k in range(6)]
# what goes in, what comes out
put(T_GS, whoosh(.3), .14); [(put(x, thump(120, .2), .34), put(x + .02, ding(f), .10)) for x, f in ((T_CO, 392), (T_HX, 349), (T_NX, 311))]; put(T_OU - .02, whoosh(.7), .18); put(T_OU, rise(.8, 300, 1100), .10); [(put(x, bounce(), .16), put(x + .02, ding(f), .11)) for x, f in ((T_N2, 988), (T_WA, 1175), (T_C2, 1319))]
put(T_HB, whoosh(.3), .13); put(T_HB + .12, thump(120, .25), .3); put(T_LS, whoosh(.5), .16); put(63.37, slam(), .26); put(T_AM, thump(90, .35), .4); put(65.10, ding(277), .11); put(65.6, boing(170, .45), .09)
# garage
put(67.5, rise(.4, 260, 120), .12); put(67.95, slam(), .24); [put(x, thump(210, .12), .28) for x in (68.70, 69.0, 69.5, 70.0)]; put(69.46, slam(), .28); put(70.17, ding(330), .11)
# the tattle-tale sensor
put(71.5, tick(2200, .06), .22); [put(71.75 + .32 * k, ding(1047), .09) for k in range(3)]; put(T_SE, whoosh(.3), .13); put(72.93, ding(988), .10); put(T_BT, boing(380, .3), .12); put(T_NO, whoosh(.4), .14); put(T_NO + .2, boing(200, .4), .11); [put(T_SG + .08 * k, tick(1300 + 90 * k, .05), .15) for k in range(10)]; put(78.0, ding(1319), .11); put(78.35, ding(1319), .09); [put(T_CH + .13 * k, boing(520 + 60 * (k % 3), .10), .09) for k in range(6)]
# no extra power
put(80.4, rise(.9, 200, 420), .08); put(81.78, ratchet(3, .08), .12); put(82.05, rise(.8, 240, 300), .07); put(82.95, boing(150, .5), .14); put(83.2, slam(), .20); put(84.7, whoosh(.3), .11); put(85.20, slam(), .42); put(85.22, ding(277), .12)
# buys his own one back
put(86.98, ding(784), .08); put(88.66, clank(), .24); put(89.55, thump(110, .25), .4); put(89.57, ding(1319), .11); put(89.88, spark(4), .09); put(90.82, squish(.35), .09); put(92.48, rise(1.0, 300, 900), .08); put(93.14, spark(4), .11); put(94.05, slam(), .34); put(95.08, boing(190, .5), .13)
put(96.0, ding(988), .07); put(97.24, boing(340, .28), .08); put(98.64, ding(784), .07); put(99.56, slam(), .30); put(99.6, boing(300, .35), .10); put(101.0, spark(5), .10)
W_ = json.load(open(os.path.join(B, "whip.json")))
for c in W_: put(c - .17, whoosh(), .13)
# music: soft minor pulse, tonal
bpm = 104; bt = 60 / bpm; roots = [55, 55, 65.41, 49]
for i in range(int(TOTAL / bt)):
    a = i * bt; r = roots[(i // 8) % 4]; n = S(bt * .9); x = np.arange(n) / SR; put(a, np.tanh(1.5 * np.sin(2 * np.pi * r * x)) * env(n, .008, .22), .085)
    for j, m in enumerate((4, 6, 4.8 if r != 49 else 5)): put(a + bt / 2 * (j % 2), np.sin(2 * np.pi * r * m * np.arange(S(.3)) / SR) * env(S(.3), .004, .09), .016)
for b in TL["beats"]:
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(B, "voice", b["id"] + ".wav"), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout; put(b["vstart"], np.frombuffer(raw, np.int16) / 32768., 1., voice)
BP_ = json.load(open(os.path.join(B, "beeps.json"))); pk = abs(voice).max()                    # censor beep: the voice is cut under it, first and last sounds of the word stay
bp = np.zeros(N)
for a, b_ in BP_: i, j = S(a), S(b_); q = S(.008); g_ = np.ones(j - i); g_[:q] = np.linspace(0, 1, q); g_[-q:] = np.linspace(1, 0, q); voice[i:j] *= 1 - g_; bp[i:j] = np.sin(2 * np.pi * 1000 * np.arange(j - i) / SR) * g_
# engine note slowed to car revs: read head runs at rpm/12000 through the steady 'hold' take, loop crossfaded
bike = np.zeros(N); _h = np.arange(1, 61); _r = np.random.default_rng(7); _p = np.arange(S(2.55)) / SR                # made-up four-cylinder note at 12000 rpm (own engine recording: put motor.wav, a steady rev, next to this file)
lp = sum(np.sin(2 * np.pi * 400 * k * _p + _r.random() * 6.28) * k ** -.75 for k in _h) + .5 * sum(np.sin(2 * np.pi * 200 * k * _p + _r.random() * 6.28) * k ** -.9 for k in _h[::2]); lp *= 1 + .18 * np.sin(2 * np.pi * 100 * _p)
if os.path.exists(os.path.join(HERE, "motor.wav")): lp = np.interp(np.arange(0, 2.5, 1 / SR), *(lambda q: (np.arange(len(q)) / SR, q))(np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(HERE, "motor.wav"), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout, np.int16) / 32768.))
lp /= np.sqrt((lp ** 2).mean()); lp = np.append(lp, lp[0])
def motor(a, b, K, g):
    x = np.arange(S(a), S(b)) / SR; rate = np.interp(x, *zip(*K)) / 12000 * (1 + .012 * np.sin(2 * np.pi * 7 * x)); ph = (np.cumsum(rate) + 7000 * a) % (len(lp) - 1); y = np.interp(ph, np.arange(len(lp)), lp); f = np.minimum(1, (x - a) / .08) * np.minimum(1, (b - x) / .12); bike[S(a):S(a) + len(x)] += y * np.clip(f, 0, 1) * g
# engine note only where the engine runs on screen
MO = [(5.90, 8.46, 900, 1500), (11.92, 13.96, 850, 850), (20.0, T_DV + .3, 850, 850), (T_BM + .15, T_GN - .05, 850, 1000), (67.02, 71.34, 850, 850), (80.37, 81.70, 900, 2600), (81.74, 84.62, 3600, 2200), (84.72, 86.6, 1800, 850)]
for a, b, r0, r1 in MO: motor(a, b, [(a, r0), (b, r1)], .34)
shot = np.ones(N); lv = np.convolve(np.abs(voice), np.ones(S(.12)) / S(.12), "same"); duck = 1 - .42 * np.clip(lv / .05, 0, 1)
h = S(.01); e_ = np.array([np.abs(voice[k:k + h]).max() for k in range(0, N, h)]) > .03; e_ = np.convolve(e_, np.ones(21), "same") > 0        # hold 100 ms around words
act = np.clip(np.convolve(np.repeat(e_, h)[:N].astype(float), np.ones(S(.07)) / S(.07), "same"), 0, 1)
F_ = np.fft.rfft(bike * shot); q_ = np.fft.rfftfreq(N, 1 / SR); carved = np.fft.irfft(F_ * (1 - .62 * np.exp(-(np.log2(np.maximum(q_, 1) / 1300) / 1.15) ** 2)), N)
bk = BG * ((1 - act) * bike * shot + act * DK * carved); mix = voice / pk * .9 + bp * .22 + sfx * duck * .44 + bk; mix = np.tanh(mix * 1.05); mix[S(TOTAL - .5):S(TOTAL)] *= np.linspace(1, 0, S(TOTAL) - S(TOTAL - .5)); mix = mix[:S(TOTAL)]
def wr(p, y):
    with wave.open(os.path.join(B, p), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32000).astype(np.int16).tobytes())
wr("mix.wav", mix); wr("voice.wav", voice[:S(TOTAL)] / pk * .9)
v = voice[:S(TOTAL)]; m = np.abs(v) > .02; print("voice rms", np.sqrt((v[m] ** 2).mean()), "sfx rms under voice", np.sqrt(((sfx * duck * .44)[:len(v)][m] ** 2).mean()))

def band_db(x, a, e): x = x[S(a):S(e)]; f = np.abs(np.fft.rfft(x)) ** 2; q = np.fft.rfftfreq(len(x), 1 / SR); return 10 * np.log10(f[(q > 300) & (q < 3400)].sum() / len(x) + 1e-12)
vv = voice / abs(voice).max() * .9
for a, e in [(a + .15, b - .15) for a, b, _, _ in MO]: print("speech-band voice over motor", a, e, round(band_db(vv, a, e) - band_db(bk, a, e), 1), "dB")
print("peak", abs(mix).max(), "len", len(mix) / SR)
