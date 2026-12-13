# Soundtrack for the VAULT film. Same grammar as the flight deck and departure board mixes: the voice take UNCUT, a music bed ducked under it,
# air on every camera move (its loudest point in the middle of the move), a mechanical clack just BEFORE each word that lands in the picture
# (never on the word), tones only on A and E (the bed's key).
# This world adds: the dial's ratchet (one tick per number passing the window), the three stops with one note each, the dive through the dial,
# the fence and the bolt inside the lock, the bars, the flag, the studs, the door, the case, the end plates.
# Times come from the picture itself: out/vaultp_kf.json (node tools/moves.mjs vaultp) = every camera move and every event.
# usage: [VOICE=sound/voice.mp3] [BED=sound/bed.mp3] [BED_START=30] [SFX_DIR=~/Music/SFX] [KF=out/vaultp_kf.json] python3 tools/mix_film.py <tmp dir> [<silent video.mp4> <out.mp4>]
# Run it from the recipe folder; it needs numpy and ffmpeg. Everything is summed in numpy with fixed seeds, so two runs give the same file.
# A sample file that is not in SFX_DIR is replaced by a synthesized stand-in (the script prints which), so the mix always finishes.
import sys, os, subprocess, re, math, json, array, struct
import numpy as np
TMP = sys.argv[1]; VID, OUT = (sys.argv[2], sys.argv[3]) if len(sys.argv) > 3 else (None, None)
os.makedirs(TMP, exist_ok=True)
tl = open('src/shots/tlv.js').read()
T0 = float(re.search(r'export const T0 = ([\d.]+)', tl).group(1)); END = float(re.search(r'export const END = ([\d.]+)', tl).group(1))
V = {k: float(v) for k, v in re.findall(r'(\w+): ([\d.]+)', tl[tl.index('export const V'):tl.index('export const F')])}
KFP = os.environ.get('KF', 'out/vaultp_kf.json')
if not os.path.exists(KFP): sys.exit(f'{KFP} not found. Run first: node tools/moves.mjs vaultp   (or vault for the short ending, with KF=out/vault_kf.json)')
KF = json.load(open(KFP)); END = float(KF['end']); MV = KF['moves']; WD = KF['words']; EV = KF['ev']
WAV = os.environ.get('WAV', 'out/mix_film.wav'); VOICE = os.environ.get('VOICE', 'sound/voice.mp3')
F = lambda k: T0 + V[k]
BED = os.environ.get('BED', 'sound/bed.mp3')
for what, f in (('voice take', VOICE), ('music bed', BED)):
    if not os.path.exists(f): sys.exit(f'{what} not found: {f}   (save it there, or set {"VOICE" if what[0] == "v" else "BED"}=<your file>)')
S = os.path.expanduser(os.environ.get('SFX_DIR', '~/Music/SFX')); R = f'{S}/REEL KIT'; U = f'{S}/UI KIT'; LK = f'{S}/LOCK'      # SFX_DIR = your SFX folder; RECIPE.md lists the files it looks for
SW = f'{U}/03 CLICK/03-037 EEnE Switch Flip.wav'; CK = f'{U}/03 CLICK/03-001 Click2.wav'
SRC = {'switch': SW, 'switchL': (SW, 0.8), 'click': CK, 'clickL': (CK, 0.7), 'clickH': (CK, 1.7), 'press': f'{U}/03 CLICK/03-031 EEnE Computer - Button Press.wav',
       'bass': f'{R}/02 IMPACT/02-08 Short Bass Hit.wav', 'imp7': f'{R}/02 IMPACT/02-14 EEnE Impact 7.wav', 'boomph': (f'{R}/02 IMPACT/02-11 EEnE Impact 12 boomph.wav', 0.9),
       'swish': f'{R}/01 WHOOSH/01-08 whoosh_swish_small_01.wav', 'swishH': (f'{R}/01 WHOOSH/01-08 whoosh_swish_small_01.wav', 1.25), 'swishL': (f'{R}/01 WHOOSH/01-08 whoosh_swish_small_01.wav', 0.85),
       'fast': f'{R}/01 WHOOSH/01-01 whoosh_swish_high_fast_01.wav', 'fastL': (f'{R}/01 WHOOSH/01-01 whoosh_swish_high_fast_01.wav', 0.78),
       'whoosh': f'{R}/01 WHOOSH/01-10 Whoosh Light Short.wav', 'paper': f'{R}/09 PAPER/09-04 Papel 11.wav'}
UC = f'{U}/07 CARTOON'
SRC.update({'gun': f'{LK}/gun click.wav', 'gunL': (f'{LK}/gun click.wav', 0.84), 'cock': f'{R}/08 CAMERA/08-16 EEnE Gun - Cock 2 or Camera idk.wav',
            'metal': f'{R}/02 IMPACT/02-18 EEnE Impact 14 Metal.wav', 'metalL': (f'{R}/02 IMPACT/02-18 EEnE Impact 14 Metal.wav', 0.78),
            'horror': f'{R}/02 IMPACT/02-01 Cinematic Impact Horror.wav', 'darkhit': f'{R}/02 IMPACT/02-07 Dark hit power down.wav',
            'lightson': f'{UC}/07-130 EEnE Lights Heavy On.wav', 'slam': f'{UC}/07-156 EEnE Door Slam.wav', 'mopen': f'{UC}/07-045 EEnE Metal - Opening.wav',
            'windup': f'{UC}/07-070 EEnE Metal - Wind-up.wav', 'windupA': (f'{UC}/07-070 EEnE Metal - Wind-up.wav', 1.55), 'windupB': (f'{UC}/07-070 EEnE Metal - Wind-up.wav', 1.9)})
DIALCLK = f'{LK}/dial clicks.mp3'; RISER = f'{R}/03 RISER/03-01 Riser Swooshy.wav'
for i in range(5): SRC[f'sw{i}'] = (SW, 0.92 + 0.045 * i)      # the five words of the last strip: one clack each, a touch higher every time
FXG = float(os.environ.get('FXG', -2.5)); CLG = float(os.environ.get('CLG', -6.0)); DUCK = float(os.environ.get('DUCK', 5.0)); SR = 48000      # effects trim; clatter peak; how far the clatter drops under the voice (dB)
def run(cmd, binary=False, inp=None): return subprocess.run(cmd, capture_output=True, text=not binary and inp is None, input=inp, timeout=300)
FMT = 'aformat=sample_rates=48000:channel_layouts=stereo'
def load(f, pitch=1.0):
    af = FMT + (f',asetrate={int(48000 * pitch)},aresample=48000' if pitch != 1.0 else '')
    raw = run(['ffmpeg', '-v', 'error', '-i', f, '-af', af, '-f', 'f32le', '-ac', '2', '-ar', '48000', '-'], True).stdout
    return np.frombuffer(raw[:len(raw) // 8 * 8], dtype=np.float32).reshape(-1, 2).astype(np.float64)
def wav(path, a): r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', path], input=a.astype(np.float32).tobytes(), capture_output=True, timeout=180); assert r.returncode == 0, r.stderr[-300:]
def peakdb(f): return 20 * math.log10(max(1e-9, float(np.abs(load(f)).max())))
def pcm(f, sr=16000): raw = run(['ffmpeg', '-v', 'quiet', '-i', f, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], True).stdout; n = len(raw) // 2; return struct.unpack('<%dh' % n, raw[:n * 2])
tt = lambda d: np.arange(int(d * SR)) / SR
def fades(a, fi=0.001, fo=0.08):
    n = len(a); i, o = max(1, int(fi * SR)), max(1, int(fo * SR)); a = a.copy(); a[:i] *= np.linspace(0, 1, i)[:, None]; a[n - o:] *= np.linspace(1, 0, o)[:, None]; return a
st = lambda m: np.stack([m, m], axis=1)
def noise(d, lo, hi, seed, tilt=1.0):
    n = int(d * SR); sp = np.fft.rfft(np.random.default_rng(seed).standard_normal(n)); fq = np.fft.rfftfreq(n, 1 / SR); m = (fq >= lo) & (fq <= hi); sp[~m] = 0; sp[m] /= np.maximum(fq[m], 1) ** (tilt / 2); x = np.fft.irfft(sp, n); return x / np.max(np.abs(x))
def sweep(f0, f1, d, k=1.0):
    t = tt(d); ph = 2 * np.pi * f0 * d / np.log(f1 / f0) * ((f1 / f0) ** (t / d) - 1); return np.sin(ph) + 0.45 * k * np.sin(2 * ph) + 0.25 * k * np.sin(3 * ph)
def bell(f, d=0.75): t = tt(d); return fades(st(0.5 * np.sin(2 * np.pi * f * t) * np.exp(-t * 6.5) + 0.26 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 10) + 0.13 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 16)))
A4, E5, A5, E6, A6 = 440, 659.3, 880, 1318.5, 1760      # the bed sits on A with a strong E: every tone made here is an A or an E
SYN = {}
SYN['pup'] = fades(st(sweep(110, 880, 0.55) * np.minimum(1, tt(0.55) * 9) * (0.35 + 0.65 * tt(0.55) / 0.55) + 0.25 * noise(0.55, 900, 5000, 3, 0.4) * (tt(0.55) / 0.55) ** 2), 0.01, 0.05)   # the room's lamps coming up
tb = tt(0.22); SYN['blip'] = fades(st(np.where(tb < 0.06, np.sin(2 * np.pi * E6 * tb), np.sin(2 * np.pi * A6 * tb) * np.exp(-(tb - 0.06) * 24)) * 0.7 + np.where(tb < 0.06, 0, 0.2 * np.sin(2 * np.pi * A6 * 2 * tb) * np.exp(-(tb - 0.06) * 30))), 0.002, 0.05)   # two notes, E up to A: it is open
SYN['chord'] = fades(bell(A5, 1.1) + bell(E6, 1.1) * 0.8 + bell(A6, 1.1) * 0.45)
for i_, f_ in enumerate((E5, A5, E6)): SYN[f'note{i_}'] = bell(f_, 0.42)      # one note per number found: E, A, E. The three question marks play them again
tl_ = tt(0.07); SYN['lamp'] = fades(st(np.sin(2 * np.pi * A5 * tl_) * np.exp(-tl_ * 30)), 0.002, 0.02)      # a lamp counting
CACHE = {}
MISSING = []; SUBN = set()
def stand_in(f, pitch=1.0):      # a synthesized stand-in for a sample file that is not there
    name = os.path.basename(f); MISSING.append(name); k = f.upper(); seed = sum(map(ord, name)) % 9973; env = lambda t, d, c: np.exp(-(t % d) * c)
    if 'DIAL CLICK' in k: t = tt(0.21); x = np.zeros(len(t))
    elif 'TICK' in k: t = tt(0.05); x = noise(0.05, 1800, 7000, seed) * np.exp(-t * 320) + 0.5 * np.sin(2 * np.pi * 900 * t) * np.exp(-t * 200)
    elif 'WIND-UP' in k: t = tt(0.5); x = noise(0.5, 900, 6000, seed, 0.6) * env(t, 0.012, 260) + 0.4 * np.sin(2 * np.pi * 700 * t) * env(t, 0.012, 200)
    elif 'RISER' in k: t = tt(1.5); x = noise(1.5, 400, 7000, seed, 0.5) * (t / 1.5) ** 2 + 0.4 * sweep(220, 1100, 1.5) * (t / 1.5) ** 2
    elif 'GUN' in k: t = tt(0.16); x = noise(0.16, 1500, 7000, seed, 0.4) * (np.exp(-t * 180) + 0.7 * np.where(t > 0.05, np.exp(-(t - 0.05) * 130), 0)) + 0.5 * np.sin(2 * np.pi * 520 * t) * np.exp(-t * 80)
    elif 'SLAM' in k: t = tt(0.4); x = 0.8 * sweep(150, 50, 0.4) * np.exp(-t * 12) + 0.6 * noise(0.4, 300, 4000, seed) * np.exp(-t * 22)
    elif 'OPENING' in k: t = tt(0.5); x = noise(0.5, 300, 3000, seed, 0.8) * np.sin(np.pi * t / 0.5) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * t))
    elif 'LIGHTS' in k: t = tt(0.45); x = noise(0.45, 800, 5000, seed) * np.exp(-t * 60) + 0.35 * np.sin(2 * np.pi * 110 * t) * np.exp(-t * 6)
    elif 'PAPER' in k: t = tt(0.30); x = noise(0.30, 2000, 9000, seed, 0.2) * np.sin(np.pi * t / 0.30) ** 0.7
    elif 'WHOOSH' in k: d = 0.30 if 'FAST' in k else 0.45; t = tt(d); x = noise(d, 400, 6500, seed, 0.6) * np.sin(np.pi * t / d) ** 2
    elif 'IMPACT' in k and 'METAL' in k: t = tt(0.5); x = sum(a * np.sin(2 * np.pi * f_ * t) * np.exp(-t * c) for f_, a, c in ((430, 0.6, 12), (1130, 0.5, 16), (2210, 0.35, 22))) + 0.5 * noise(0.5, 800, 6000, seed) * np.exp(-t * 60)
    elif 'IMPACT' in k and ('BASS' in k or 'DARK' in k or 'HORROR' in k): d = 1.1 if 'BASS' not in k else 0.8; t = tt(d); x = sweep(80, 36, d) * np.exp(-t * 4.5) + 0.3 * noise(d, 150, 2500, seed) * np.exp(-t * 20)
    elif 'IMPACT' in k: t = tt(0.6); x = 0.8 * sweep(120, 45, 0.6) * np.exp(-t * 9) + 0.5 * noise(0.6, 200, 3000, seed) * np.exp(-t * 18)
    else: t = tt(0.09); x = noise(0.09, 1200, 6000, seed) * np.exp(-t * 140) + 0.7 * np.sin(2 * np.pi * 420 * t) * np.exp(-t * 90)      # a switch, a click, a button
    if 'DIAL CLICK' in k:
        for a0 in (0.0, 0.052, 0.166): j = int(a0 * SR); u = tt(0.034); x[j:j + len(u)] += noise(0.034, 1500, 8000, seed + j, 0.4) * np.exp(-u * 260) + 0.5 * np.sin(2 * np.pi * 1300 * u) * np.exp(-u * 220)
    if pitch != 1.0: n2 = max(8, int(len(x) / pitch)); x = np.interp(np.arange(n2) * pitch, np.arange(len(x)), x)      # played faster = shorter and higher, like the samples
    return fades(st(x / np.max(np.abs(x))), 0.001, min(0.05, len(x) / SR / 3))
def sample(f, pitch=1.0, n=None):
    if os.path.exists(f): return load(f, pitch)
    SUBN.add(n); return stand_in(f, pitch)
def src(n):          # samples, true peak, first-sound sample, loudest sample
    if n not in CACHE:
        if n in SYN: a = SYN[n]
        else: v = SRC[n]; a = sample(v[0], v[1], n) if isinstance(v, tuple) else sample(v, 1.0, n)
        m = np.abs(a).max(axis=1); hop = 240; e = np.sqrt(np.add.reduceat(m * m, np.arange(0, len(m), hop)) / hop); mx = e.max()
        CACHE[n] = (a, float(m.max()), max(0, int(np.argmax(e > mx * 0.1)) * hop - hop), int(np.argmax(e)) * hop)
    return CACHE[n]
N = int((END + 1) * SR); FX = np.zeros((N, 2)); NEV = 0; MOM = []
def put(n, at, tgt, keep=None, usepeak=0):      # name, film time, target peak dBFS, keep seconds (None = whole file), 1 = put the file's loudest point on the time (else its first sound)
    global NEV; a, pk, first, loud = src(n); seg = a[first:first + int(keep * SR)] if keep else a[first:]
    if keep: fo = min(int(0.1 * SR), len(seg) // 2); seg = seg.copy(); seg[len(seg) - fo:] *= np.linspace(1, 0, fo)[:, None]
    i = int(round(max(0.0, at - ((loud - first) / SR if usepeak else 0)) * SR)); k = min(len(seg), len(FX) - i)
    if k > 0: FX[i:i + k] += seg[:k] * (10 ** ((tgt - (2.5 if n in SUBN else 0)) / 20) / pk); NEV += 1
def add(label, t, items):
    MOM.append((label, t))
    for it in items: put(*it)

# ---- voice first: the take UNCUT. Per-phrase gains (dB) only where the take itself is uneven; each change sits in a real gap of the take.
LEVEL = [(0, 0.0), (3.05, float(os.environ.get('WHISPER', 0.0))), (5.35, 0.0)]      # WHISPER=8 lifts "Watch the dial... There..." by 8 dB (the posted take whispers it), in the gaps before and after it; 0 = leave the take alone
if os.environ.get('LEVEL0'): LEVEL = [(0, 0.0)]
r = run(['ffmpeg', '-v', 'error', '-y', '-i', VOICE, '-af', f'{FMT},acompressor=threshold=0.07:ratio=2.5:attack=3:release=60', '-c:a', 'pcm_f32le', f'{TMP}/vo_c.wav']); assert r.returncode == 0, r.stderr[-300:]
vc = load(f'{TMP}/vo_c.wav'); tv = np.arange(len(vc)) / SR; gdb = np.zeros(len(vc)); RAMP = 0.03
for (ta, ga), (tb_, gb_) in zip(LEVEL, LEVEL[1:]): gdb += (gb_ - ga) * np.clip((tv - tb_ + RAMP / 2) / RAMP, 0, 1)
gdb += LEVEL[0][1]; vc = vc * (10 ** (gdb / 20))[:, None]
vo = np.zeros((int(END * SR), 2)); i0 = int(T0 * SR); k = min(len(vc), len(vo) - i0); vo[i0:i0 + k] = vc[:k]; wav(f'{TMP}/vo.wav', vo)
gv = -3 - 20 * math.log10(float(np.abs(vo).max()))

VH = 240; _vm = np.abs(vo).max(axis=1) * 10 ** (gv / 20); _nb = len(_vm) // VH; VENV = 20 * np.log10(np.maximum(np.sqrt((_vm[:_nb * VH].reshape(_nb, VH) ** 2).mean(axis=1)), 1e-6))
def spoken(t, w=0.03): i = int(t * SR / VH); return bool(np.any(VENV[max(0, i - int(w * SR / VH)):i + int(w * SR / VH) + 1] > -30))
def word_end(a, cap=0.3):      # the first 30 ms of silence after the word has begun, or the cap
    i0, n = int((a + 0.08) * SR / VH), int(0.03 * SR / VH)
    for i in range(i0, int((a + cap) * SR / VH)):
        if np.all(VENV[i:i + n] < -35): return i * VH / SR
    return a + cap
# ---- 1 the air of every camera move: its loudest point sits in the middle of the move, so the picture and the sound peak together
def riser(end_t, dur, tgt):      # the last <dur> seconds of a real riser, cut dead at <end_t>: the tension into a stop
    global NEV; x = sample(RISER, 1.0, 'riser'); m = np.abs(x).max(axis=1); hop = 2400; e = np.sqrt(np.add.reduceat(m * m, np.arange(0, len(m), hop)) / hop); j = int(np.argmax(e)) * hop + hop
    x = x[max(0, j - int(dur * SR)):j].copy(); fi = int(len(x) * 0.6); x[:fi] *= (np.linspace(0, 1, fi) ** 2)[:, None]; fo = int(0.03 * SR); x[-fo:] *= np.linspace(1, 0, fo)[:, None]
    i = int((end_t - len(x) / SR) * SR); k = min(len(x), len(FX) - i); FX[i:i + k] += x[:k] * (10 ** (tgt / 20) / np.abs(x).max()); NEV += 1
nlook = 0
for a, z, kind, tag in MV:
    c = (a + z) / 2
    if tag == 'crash': add('crash in', c, [('fast', c, -9, None, 1), ('whoosh', c, -14, 0.5, 1), ('horror', z, -13, 1.0), ('bass', z, -14, 0.5), ('gun', z - 0.04, -13, 0.16)])      # the hook: air in, a hit with a tail, a lock's clack on the landing
    elif tag == 'name': add('whip to a name', c, [('fast', c, -15.5 if spoken(c) else -11, None, 1), ('whoosh', c, -19 if spoken(c) else -17, 0.5, 1)])      # a whip under a spoken word gives way to it
    elif tag == 'name2': put('swish', c, -15, None, 1)
    elif tag == 'look':
        put('swishH', c, -16, None, 1); nlook += 1
        if nlook == 3: add('the handle', z, [('clickL', z, -15), ('metalL', z + 0.01, -19, 0.25)])
    elif tag == 'out': add('pull back', c, [('swish', c, -17, None, 1), ('whoosh', c, -15, 0.6, 1)])
    elif tag == 'stop': put('swishL', c, -19, None, 1)                                                                     # small: the dial's own clack is the sound of a stop
    elif tag == 'dive': add('through the dial', z, [('fastL', z, -8, None, 1), ('fast', z - 0.02, -12, None, 1), ('whoosh', z, -11, 0.7, 1)])              # the air peaks as the lens goes through the number
    elif tag == 'in': add('inside the lock', z, [('bass', z, -15, 0.5), ('clickL', z, -15)])
    elif tag == 'plate': put('swish', c, -22 if spoken(c) else -17, None, 1)
    elif tag == 'end': add('end card', z, [('whoosh', c, -13, 0.6, 1), ('bass', z, -13, 0.8), ('chord', z + 0.02, -11)])
# ---- 1b the opening, word by word: the lock on "locked", the plate's lamp on "skill", the door's weight on "vault", a clack before each plate line
tl_ = WD['locked']; add('LOCKED', tl_ - 0.06, [('gun', tl_ - 0.06, -8, 0.16), ('metalL', tl_ - 0.04, -16, 0.16)])
ts_ = WD['skill']; add('THE SKILL lights', ts_ - 0.04, [('lightson', ts_ - 0.04, -15, 0.4)])
out1m = next(m for m in MV if m[3] == 'out'); add('the vault, whole', out1m[1], [('darkhit', out1m[1], float(os.environ.get('VB', -14)), 1.1), ('metalL', out1m[1], -17, 0.4)])
add('THREE NUMBERS', WD['three'] - 0.06, [('switch', WD['three'] - 0.06, -13, 0.2)])
add('WATCH THE DIAL', WD['watch'] - 0.06, [('switchL', WD['watch'] - 0.06, -14, 0.18)])
# ---- 2 the three lamps count, in the gap after "Three numbers"
for i, t in enumerate(EV['lamps3']): add(f'lamp {i + 1}', t, [('lamp', t, -13.5), ('clickH', t, -18)])
# ---- 3 the three stops: a real lock's clack 0.06 s BEFORE the word (never on it), metal, a low thud, and one note as its lamp goes green.
#        A riser runs into the first stop and is cut dead by it; a ratchet zip carries each of the two fast turns between stops.
STOPW = ['there1', 'there2', 'got']; NOTE = [float(x) for x in os.environ.get('NOTE', '-21,-17,-16').split(',')]; TC = []
for i, t in enumerate(EV['stops']):
    tc = min(t, F(STOPW[i]) - 0.06); TC.append(tc)
    add(f'stop {i + 1}', tc, [('gun', tc, -6, 0.16), ('metal', tc + 0.01, -11, 0.3), ('clickL', tc, -15), ('bass', tc, -16, 0.3), (f'note{i}', tc + 0.01, NOTE[i])])
riser(TC[0] - 0.01, 0.95, float(os.environ.get('RISE', -13))); MOM.append(('riser into stop 1', TC[0] - 0.2))
for i, (a_, b_) in enumerate([tr for tr in EV['turning'] if TC[0] < tr[0] < TC[2]][:2]): add(f'ratchet zip {i + 1}', a_ + 0.08, [('windupA' if i == 0 else 'windupB', a_, float(os.environ.get('ZIP', -8)), b_ - a_ - 0.01)])
# ---- 4 through the dial into the lock (its air is in section 1): the last wheel ratchets into line, the fence drops, the bolt slides
td, ti = EV['dive']; tf = EV['fence']; tbar = EV['bar']
for k in range(4): put('clickH', ti - 0.02 + k * 0.045, -19 - k * 0.5)
add('fence drops', tf - 0.02, [('cock', tf - 0.05, -12, 0.3), ('switch', tf - 0.02, -12, 0.2), ('clickL', tf, -13)])
add('bolt slides', tbar, [('swishL', tbar + 0.04, -19, None, 1), ('press', tbar + 0.09, -15, 0.2), ('clickL', tbar + 0.09, -13)])
# ---- 5 outside again: the bars go in, the flag turns to OPEN, the studs drop, the door lets go, swings and stops
tflag = EV['flag']; tbars = EV['bars']; d0, d1 = EV['door']
add('bars in', tbars, [('press', tbars, -15, 0.2), ('metal', tbars + 0.14, -16, 0.3)])
add('OPEN', tflag, [('switchL', tflag, -13, 0.18), ('blip', tflag + 0.04, -18)])
for i, t in enumerate(EV['studs']): put('clickH', t, -20 - i * 0.2)
add('door lets go', d0, [('boomph', d0, -13, 0.6), ('mopen', d0, -14, 0.5), ('switchL', d0, -14, 0.18)])
put('fastL', (d0 + d1) / 2, -17, None, 1)
add('door stops', d1, [('slam', d1, -14, 0.35), ('bass', d1, -12, 0.7), ('clickL', d1, -14)])      # the slam and the click carry it on a phone, where the low hit is gone
# ---- 6 the case: a clack before each of its two words; the hit, the heavy lamps and the two notes as the camera lands wide, after the word "Code"
tcz, tcd = EV['caseT'], EV['code']
add('CLAUDE', tcz - 0.06, [('switch', tcz - 0.06, -13, 0.2), ('click', tcz, -18)])
add('CODE', tcd - 0.06, [('switch', tcd - 0.06, -12, 0.2), ('click', tcd, -18)])
wide = next(m for m in MV if m[3] == 'look' and m[1] > tcd)
add('the case, wide', wide[1], [('boomph', wide[1] - 0.03, -11, 0.6), ('bass', wide[1] - 0.03, -13, 0.6), ('lightson', wide[1] - 0.04, -14, 0.45), ('blip', wide[1] + 0.03, -14), ('pup', wide[1] - 0.14, -18)] + [('clickH', wide[1] + 0.05 + i * 0.045, -19 - i * 0.6) for i in range(5)])
# ---- 7 the end plates: one clack just before each line lights, a touch higher every time; the three question marks play the three notes again
for i, (lab, t) in enumerate([('COMMENT', EV['comment']), ('THE THREE NUMBERS', EV['num']), ("I'LL SEND", EV['ill']), ('YOU', EV['you']), ('THE SKILL', EV['the'])]):
    add(lab, t - 0.06, [(f'sw{i}', t - 0.06, -15, 0.25 if not spoken(t + 0.03) else 0.12), ('click', t, -22 if spoken(t) else -19)])      # a clack that runs into a word is cut short
tq = EV['q']; QN = float(os.environ.get('QN', -19))
for i in range(3): add(f'? {i + 1}', tq + i * 0.07, [(f'note{i}', tq + i * 0.07, QN), ('clickH', tq + i * 0.07, -19)])
if EV.get('pinned'): p0, p1 = EV['pinned']; add('the bar turns over', p1 - 0.04, [('swishL', (p0 + p1) / 2, -16, None, 1), ('gun', p1 - 0.04, -10, 0.16), ('metal', p1 - 0.02, -15, 0.3), ('blip', p1 + 0.04, -15)])      # the second line

# ---- 8 the dial's ratchet, from a real dial-click sample: one tick per number passing the window, so it buzzes at speed and slows, tick by tick, into every stop.
#        Slow ticks are lower and louder (each one counts); a band of air under them gives the spin a body. Loud when the dial is in the shot, low or silent when it is not,
#        and dropped under the voice. The handle wheel ticks the same way, lower.
rng = np.random.default_rng(11)
def resamp(x, p): n = int(len(x) / p); return np.stack([np.interp(np.arange(n) * p, np.arange(len(x)), x[:, c]) for c in (0, 1)], axis=1)
dc = sample(DIALCLK); ck = sample(CK); base = []
for a0, a1 in ((0.000, 0.040), (0.050, 0.095), (0.164, 0.200)):      # the sample's own three clean clicks
    x = dc[int(a0 * SR):int(a1 * SR)]; base.append(fades(x / np.abs(x).max(), 0.0005, 0.012))
m_ = np.abs(ck).max(axis=1); j_ = max(0, int(np.argmax(m_ > m_.max() * 0.1)) - 48); x = ck[j_:j_ + int(0.05 * SR)]; base.append(fades(x / np.abs(x).max(), 0.0005, 0.02))
wu = sample(SRC['windup']); grains = []
for k in range(8): x = wu[int((0.004 + k * 0.012) * SR):int((0.004 + k * 0.012 + 0.032) * SR)]; grains.append(fades(x / np.abs(x).max(), 0.001, 0.014))      # eight grains of the real wind-up ratchet: the body of a tick
gbank = [[fades(resamp(g_, p), 0.001, 0.012) for g_ in grains] for p in (0.8, 0.95, 1.1, 1.3)]
PIT = (0.78, 0.92, 1.08, 1.28); bank = [[fades(resamp(b_, p), 0.0005, 0.01) for b_ in base] for p in PIT]      # four pitches of each: slow = low, fast = high
sp = np.array(EV['speed'], dtype=float); sp[sp < 60] = 0; cum = np.concatenate([[0], np.cumsum(sp) / 60.0]); ts = np.arange(len(cum)) / 60.0
phase = (np.interp(EV['stops'][0], ts, cum) + 18.0) % 36.0; k0 = math.ceil((cum[0] - phase) / 36.0); ev = []
for k in range(k0, int((cum[-1] - phase) / 36.0) + 1):
    c = phase + 36.0 * k; i = int(np.searchsorted(cum, c))
    if 0 < i < len(cum) and cum[i] > cum[i - 1]: tt_ = float(ts[i - 1] + (c - cum[i - 1]) / (cum[i] - cum[i - 1]) / 60.0); ev.append((tt_, 0.0, float(np.interp(tt_, ts[:len(sp)], sp))))
look1 = next(m for m in MV if m[3] == 'look')[1]; out1 = next(m for m in MV if m[3] == 'out')[1]; dname = next(m for m in MV if m[3] == 'name' and m[0] > 3)[1]; out2 = [m for m in MV if m[3] == 'out'][1][1]
GE = [(0, -1), (look1 - 0.1, -1), (look1, 0), (out1 - 0.16, 0), (out1, -9), (dname - 0.15, -9), (dname, -2), (dname + 0.3, 0), (td + 0.1, 0), (td + 0.17, -80), (out2 - 0.1, -80), (out2, -6), (d0 + 0.2, -8), (d0 + 0.5, -80), (END + 1, -80)]
gx_, gy_ = [g[0] for g in GE], [g[1] for g in GE]
h0, h1 = EV['handle']; n_h = int(864 / 36)
for k in range(1, n_h): u = 1 - (1 - k * 36 / 864) ** (1 / 2.4); th_ = h0 + u * (h1 - h0); ev.append((th_, -9.0 - float(np.interp(th_, gx_, gy_)), 500.0))      # the handle: its own level, not the dial's
ev.sort(); CL = np.zeros((N, 2)); last = -1; nt = 0
for t, gx, spd in ev:
    if t - last < rng.uniform(0.019, 0.025): continue      # never more than about 45 ticks a second: past that it turns into hiss
    gdb_ = float(np.interp(t, gx_, gy_)) + gx
    if gdb_ < -40: continue
    slow = 1 - min(1.0, spd / 900.0)                          # 0 at full speed, 1 near a stop
    pi = min(len(PIT) - 1, int((1 - slow) * (len(PIT) - 0.01))); x = bank[pi][int(rng.integers(len(base)))]
    last = t; g = 10 ** ((gdb_ + 3.0 * slow + rng.uniform(-2, 0)) / 20); pan = rng.uniform(-0.2, 0.2); i = int(t * SR); k = min(len(x), N - i)
    if k > 0: CL[i:i + k, 0] += x[:k, 0] * g * (1 - max(0, pan)); CL[i:i + k, 1] += x[:k, 1] * g * (1 + min(0, pan)); nt += 1
    y = gbank[pi][int(rng.integers(len(grains)))]; k = min(len(y), N - i)
    if k > 0: CL[i:i + k] += y[:k] * g * 0.75
# the body of the spin: two bands of air whose level and brightness follow the dial's speed, fluttering at the tick rate
tN = np.arange(N) / SR; spd_s = np.interp(tN, ts[:len(sp)], sp); lvl = np.clip(spd_s / 1500.0, 0, 1) ** 0.8; ph = np.cumsum(spd_s / 36.0) / SR
flut = 0.55 + 0.45 * (0.5 + 0.5 * np.sin(2 * np.pi * ph)); nlo = noise((N + 480) / SR, 700, 1800, 21, 0.6)[:N]; nhi = noise((N + 480) / SR, 1800, 5200, 22, 0.6)[:N]
body = (nlo * (1.1 - lvl) + nhi * lvl * 0.9) * lvl * flut * 10 ** (np.interp(tN, gx_, gy_) / 20) * 10 ** (float(os.environ.get('BODY', -13)) / 20)
k_ = np.ones(int(0.004 * SR)) / int(0.004 * SR); body = np.convolve(body, k_, mode='same') * 2.0      # a little softer on top
pkc = float(np.abs(CL).max()); CL = CL / pkc; CL[:, 0] += body; CL[:, 1] += body
hop = 240; vm = np.abs(vo).max(axis=1) * 10 ** (gv / 20); nb = len(vm) // hop; env = np.sqrt((vm[:nb * hop].reshape(nb, hop) ** 2).mean(axis=1))
W = 16; pad = np.concatenate([np.zeros(4), env, np.zeros(W)]); env = np.max(np.stack([pad[i:i + nb] for i in range(W + 4)]), axis=0)      # holds 80 ms after a word and opens 20 ms before the next
edb = 20 * np.log10(np.maximum(env, 1e-6)); dk = -DUCK * np.clip((edb + 40) / 10, 0, 1); dk = np.convolve(dk, np.ones(5) / 5, mode='same')
gcl = np.ones(N); g_s = np.interp(np.arange(nb * hop), (np.arange(nb) + 0.5) * hop, 10 ** (dk / 20)); gcl[:len(g_s)] = g_s
CL *= gcl[:, None]; CL *= 10 ** (CLG / 20) / float(np.abs(CL).max()); FX += CL
wav(f'{TMP}/sfx.wav', FX[:int(END * SR)]); wav(f'{TMP}/clatter.wav', CL[:int(END * SR)])
json.dump({'fxg': FXG, 'moments': MOM}, open(f'{TMP}/moments.json', 'w'))

# ---- the music bed, ducked under the voice; then the master at -14 LUFS
r = run(['ffmpeg', '-v', 'error', '-y', '-ss', os.environ.get('BED_START', '30'), '-t', str(END), '-i', BED, '-af', f'{FMT},afade=t=in:d=0.15,afade=t=out:st={END - 0.7}:d=0.7,apad=whole_dur={END},atrim=0:{END}', '-c:a', 'pcm_f32le', f'{TMP}/bed.wav']); assert r.returncode == 0, r.stderr[-300:]
gb = -12 - peakdb(f'{TMP}/bed.wav')
F32 = ['-c:a', 'pcm_f32le']
run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/bed.wav', '-af', f'volume={gb:.2f}dB'] + F32 + [f'{TMP}/bedg.wav'])
run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/vo.wav', '-af', f'volume={gv:.2f}dB'] + F32 + [f'{TMP}/vog.wav'])
def f32(f): raw = run(['ffmpeg', '-v', 'quiet', '-i', f, '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'], True).stdout; a = array.array('f'); a.frombytes(raw[:len(raw) // 8 * 8]); return a
def duck(bed, key, thr=0.05, ratio=5.0, att=15.0, rel=250.0, knee=2.82843, sr=48000):      # = sidechaincompress=threshold=0.05:ratio=5:attack=15:release=250
    log, exp = math.log, math.exp
    thres = log(thr); ks, kp = log(thr / math.sqrt(knee)), log(thr * math.sqrt(knee)); adj = (thr / math.sqrt(knee)) ** 2; ckp = (kp - thres) / ratio + thres
    ac, rc = min(1.0, 1 / (att * sr / 4000)), min(1.0, 1 / (rel * sr / 4000)); lin = 0.0; n = min(len(bed), len(key)) // 2; out = array.array('f', bytes(8 * n))
    w = kp - ks; m0, m1 = w, w / ratio; c2 = -3 * ks - 2 * m0 + 3 * ckp - m1; c3 = 2 * ks + m0 - 2 * ckp + m1
    for i in range(n):
        a = (abs(key[2 * i]) + abs(key[2 * i + 1])) * 0.5; a *= a
        lin += (a - lin) * (ac if a > lin else rc); g = 1.0
        if lin > adj:
            sl = 0.5 * log(lin)
            if sl < kp: t = (sl - ks) / w; gain = ((c3 * t + c2) * t + m0) * t + ks
            else: gain = (sl - thres) / ratio + thres
            g = exp(gain - sl)
        out[2 * i] = bed[2 * i] * g; out[2 * i + 1] = bed[2 * i + 1] * g
    return out
dkd = duck(f32(f'{TMP}/bedg.wav'), f32(f'{TMP}/vog.wav'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', '-'] + F32 + [f'{TMP}/dk.wav'], input=dkd.tobytes(), timeout=180)
run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/dk.wav', '-i', f'{TMP}/sfx.wav', '-filter_complex', f'[1:a]volume={FXG}dB[fx];[0:a][fx]amix=inputs=2:normalize=0[me]', '-map', '[me]'] + F32 + [f'{TMP}/me.wav'])
run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/me.wav', '-i', f'{TMP}/vog.wav', '-filter_complex', '[0:a][1:a]amix=inputs=2:normalize=0[a]', '-map', '[a]'] + F32 + [f'{TMP}/pre.wav'])
lufs = float(re.findall(r'I:\s+([-\d.]+) LUFS', run(['ffmpeg', '-hide_banner', '-nostats', '-i', f'{TMP}/pre.wav', '-af', 'ebur128', '-f', 'null', '-']).stderr)[-1]); gm = -14 - lufs
os.makedirs('out', exist_ok=True)
r = run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/pre.wav', '-af', f'volume={gm:.2f}dB,alimiter=limit=0.89:attack=2:release=40:level=disabled', WAV]); assert r.returncode == 0, r.stderr[-300:]
print(f'{NEV} effect events + {nt} ratchet ticks (of {len(ev)}) | voice peak -> -3, bed -> -12, pre-master {lufs:.1f} LUFS, gain {gm:+.1f} dB -> {WAV}')
# ---- check: on every word the voice must sit above the music + effects under it
vo16 = pcm(f'{TMP}/vog.wav'); me16 = pcm(f'{TMP}/me.wav')
def pk(s, a, b): seg = s[int(a * 16000):int(b * 16000)]; return 20 * math.log10(max(1, max(abs(v) for v in seg)) / 32768)
print(f"{'word':10s} {'t':>5s}  voice pk   music+fx pk   voice above")
bad = 0; keys = [k for k in V if k != 'end']
for i, k in enumerate(keys):
    a = F(k); b = min(word_end(a), F(keys[i + 1]) if i + 1 < len(keys) and F(keys[i + 1]) > a + 0.08 else a + 0.3)      # for as long as the word really lasts
    vp, mp = pk(vo16, a, b), pk(me16, a, b); flag = '   <-- voice not on top' if vp - mp < 1.5 else ''; bad += bool(flag)
    print(f'{k:10s} {a:5.2f}  {vp:6.1f}      {mp:6.1f}        {vp - mp:+5.1f}{flag}')
out = run(['ffmpeg', '-hide_banner', '-nostats', '-i', WAV, '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr
print(re.findall(r'I:\s+[-\d.]+ LUFS', out)[-1], '|', re.findall(r'Peak:\s+[-\d.]+ dBFS', out)[-1], '| words with the voice not on top:', bad)
if MISSING: print('sample files not found, synthesized stand-ins used for:', ', '.join(sorted(set(MISSING))))
if VID:
    r = run(['ffmpeg', '-v', 'error', '-y', '-i', VID, '-i', WAV, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-t', str(END), '-movflags', '+faststart', OUT]); print('mux', r.returncode, r.stderr[-300:], '->', OUT)
