"""Original background music for Reels, generated from code. No samples, no licences, nothing to get muted.

Instagram's music library cannot be attached to Reels published through the API, and downloaded tracks risk
copyright matching. These short loops are composed on the fly from a mood and a seed, so every Reel gets its own.

    bed(mood, seconds, seed) -> list of float samples at 44.1 kHz, mono, already at background level
"""
import math, random

SR = 44100
MOODS = {
    # tempo, scale (semitones), chord roots (scale degrees), voices
    'playful': dict(bpm=112, scale=[0, 2, 4, 7, 9], prog=[0, 4, 5, 3], root=60, lead='pluck', bass=True, hat=True, density=.7),
    'sneaky': dict(bpm=96, scale=[0, 3, 5, 7, 10], prog=[0, 0, 3, 4], root=57, lead='pizz', bass=True, hat=True, density=.45),
    'bouncy': dict(bpm=128, scale=[0, 2, 4, 7, 9], prog=[0, 3, 4, 0], root=62, lead='pluck', bass=True, hat=True, density=.85),
    'dreamy': dict(bpm=70, scale=[0, 2, 4, 7, 9], prog=[0, 5, 3, 4], root=55, lead='bell', bass=False, hat=False, density=.3, pad=True),
    'lofi': dict(bpm=80, scale=[0, 2, 3, 7, 10], prog=[0, 3, 4, 3], root=57, lead='keys', bass=True, hat=True, density=.4, pad=True, kick=True),
    'tender': dict(bpm=76, scale=[0, 2, 4, 7, 9], prog=[0, 4, 5, 3], root=60, lead='keys', bass=False, hat=False, density=.35, pad=True),
}
# Sensible defaults when a spec gives a mood word from the content bank instead of a music name.
FROM_MOOD = {'Chaos': 'bouncy', 'Mischief': 'sneaky', 'Pride': 'playful', 'Soft pride': 'tender', 'Proud': 'playful',
             'Awkward': 'sneaky', 'Dry': 'none', 'Wry': 'playful', 'Tender': 'tender', 'Bittersweet': 'dreamy',
             'Nostalgia': 'dreamy', 'Comfort': 'lofi', 'Relief': 'lofi', 'Kindness': 'tender', 'Vulnerable': 'tender'}


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def note(buf, start, dur, freq, kind, amp):
    s0, n = int(start * SR), int(dur * SR)
    tw = 2 * math.pi * freq / SR
    for i in range(n):
        j = s0 + i
        if j >= len(buf):
            break
        t = i / SR
        if kind == 'pluck':
            env = math.exp(-7 * t) * min(1, i / 60)
            v = math.sin(tw * i) + .35 * math.sin(2 * tw * i) * math.exp(-12 * t)
        elif kind == 'pizz':
            env = math.exp(-14 * t) * min(1, i / 40)
            v = math.sin(tw * i) + .2 * math.sin(3 * tw * i)
        elif kind == 'bell':
            env = math.exp(-2.2 * t) * min(1, i / 200)
            v = math.sin(tw * i) + .4 * math.sin(2.76 * tw * i) * math.exp(-4 * t)
        elif kind == 'keys':
            env = math.exp(-3 * t) * min(1, i / 300) * (1 + .08 * math.sin(2 * math.pi * 5 * t))
            v = math.sin(tw * i) + .15 * math.sin(2 * tw * i)
        elif kind == 'bass':
            env = math.exp(-5 * t) * min(1, i / 100)
            v = math.sin(tw * i)
        elif kind == 'pad':
            env = min(1, t / .6) * min(1, (dur - t) / .6)
            v = math.sin(tw * i) + .5 * math.sin(tw * 1.003 * i)
        else:
            continue
        buf[j] += v * env * amp


def noise_hit(buf, start, dur, amp, rnd, low=False):
    s0, n, prev = int(start * SR), int(dur * SR), 0.0
    for i in range(n):
        j = s0 + i
        if j >= len(buf):
            break
        t = i / SR
        if low:  # soft kick: falling sine thump
            buf[j] += math.sin(2 * math.pi * (55 + 60 * math.exp(-30 * t)) * t) * math.exp(-9 * t) * amp
        else:
            x = rnd.uniform(-1, 1)
            buf[j] += (x - prev) * math.exp(-60 * t) * amp
            prev = x


def bed(mood, seconds, seed=0):
    m = MOODS.get(FROM_MOOD.get(mood, mood))
    n = int(seconds * SR)
    if not m:
        return [0.0] * n
    rnd = random.Random(f'{mood}/{seed}')
    buf = [0.0] * n
    beat = 60 / m['bpm']
    bar = beat * 4
    scale, root = m['scale'], m['root'] + rnd.choice([-2, 0, 0, 2, 3])

    def pitch(degree, octave=0):
        return root + 12 * (octave + degree // len(scale)) + scale[degree % len(scale)]

    pos, deg, b = 0.0, rnd.randrange(len(scale)), 0
    while pos < seconds:
        chord = m['prog'][b % len(m['prog'])]
        if m.get('pad'):
            for k in (0, 2, 4):
                note(buf, pos, bar + .3, hz(pitch(chord + k, -1)), 'pad', .05)
        if m.get('bass'):
            for q in (0, 2):
                note(buf, pos + q * beat, beat * 1.4, hz(pitch(chord, -2)), 'bass', .16)
        if m.get('kick'):
            for q in (0, 2):
                noise_hit(buf, pos + q * beat, .25, .35, rnd, low=True)
        if m.get('hat'):
            for q in range(8):
                if q % 2 == 1 or rnd.random() < .3:
                    noise_hit(buf, pos + q * beat / 2, .05, .05, rnd)
        for q in range(8):
            if rnd.random() < m['density']:
                deg = max(0, min(len(scale) * 2, deg + rnd.choice([-2, -1, -1, 1, 1, 2, 0])))
                note(buf, pos + q * beat / 2, beat * (.9 if m['lead'] in ('pluck', 'pizz') else 1.8),
                     hz(pitch(deg + chord % 2)), m['lead'], .11)
        pos += bar
        b += 1
    # gentle low-pass, fades, normalise to background level
    out, prev = [], 0.0
    for v in buf:
        prev += .35 * (v - prev)
        out.append(prev)
    peak = max(1e-6, max(abs(v) for v in out))
    fade_in, fade_out = int(.4 * SR), int(1.2 * SR)
    for i in range(n):
        g = .2 / peak
        if i < fade_in:
            g *= i / fade_in
        if i > n - fade_out:
            g *= max(0, (n - i) / fade_out)
        out[i] *= g
    return out
