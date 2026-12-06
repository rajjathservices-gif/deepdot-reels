"""Synthesize the default sound-effect kit (whoosh, pop, tick, riser, thud) into engine/sfx/.
No downloads needed. Drop your own .wav files with the same names into a reel's sounds/ folder
(e.g. from Openverse or freesound) to override them for that reel."""
import wave, pathlib
import numpy as np

SR = 48000
OUT = pathlib.Path(__file__).resolve().parent.parent / "engine" / "sfx"
rng = np.random.default_rng(7)


def save(name, x):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
    OUT.mkdir(parents=True, exist_ok=True)
    with wave.open(str(OUT / f"{name}.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def env(n, a, r):
    t = np.linspace(0, 1, n)
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) * r)


def bandsweep(noise, f0, f1, q=6):
    # cheap time-varying band-pass via FFT blocks
    out = np.zeros_like(noise); blk = 1024
    for i in range(0, len(noise), blk // 2):
        seg = noise[i:i + blk]
        if len(seg) < 8: break
        win = np.hanning(len(seg)); F = np.fft.rfft(seg * win)
        f = np.fft.rfftfreq(len(seg), 1 / SR); p = i / len(noise)
        fc = f0 * (f1 / f0) ** p; bw = fc / q * 3
        F *= np.exp(-((f - fc) / bw) ** 2)
        out[i:i + len(seg)] += np.fft.irfft(F, len(seg))
    return out


def whoosh():
    n = int(SR * .45); x = bandsweep(rng.standard_normal(n), 300, 4000)
    t = np.linspace(0, 1, n); return x * np.sin(np.pi * t) ** 1.5


def pop():
    n = int(SR * .12); t = np.arange(n) / SR
    f = 900 * np.exp(-t * 30) + 380
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .03, 25)


def tick():
    n = int(SR * .035); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2400 * t) + .4 * rng.standard_normal(n)) * env(n, .02, 60)


def riser():
    n = int(SR * 1.2); x = bandsweep(rng.standard_normal(n), 200, 6000, 4)
    t = np.linspace(0, 1, n); return x * t ** 2


def thud():
    n = int(SR * .5); t = np.arange(n) / SR
    f = 120 * np.exp(-t * 8) + 40
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .01, 9)


def boom():
    """Light cinematic impact: short soft low thump + airy noise tail (not a heavy drum)."""
    n = int(SR * .9); t = np.arange(n) / SR
    f = 70 * np.exp(-t * 6) + 45
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * .6
    air = bandsweep(rng.standard_normal(n), 2500, 600, 3) * np.exp(-t * 5) * .5
    return body + air


def glitch():
    n = int(SR * .35); x = np.zeros(n)
    for k in range(7):
        a = int(k * n / 7); b = a + int(n / 7 * (.4 + .5 * rng.random()))
        f = 200 + 1800 * rng.random(); t = np.arange(b - a) / SR
        x[a:b] = np.sign(np.sin(2 * np.pi * f * t)) * (.6 + .4 * rng.random())
    return x * np.linspace(1, .3, n)


def music_tense():
    """A calm, mysterious 64-second ambient bed (loops cleanly): soft pad chords + gentle shimmer, no beat."""
    dur = 64.0; n = int(SR * dur); t = np.arange(n) / SR
    chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66), (164.81, 207.65, 246.94)]  # Am F G E
    seg = dur / 8
    pad = np.zeros(n)
    for k in range(8):
        a = int(k * seg * SR); b = int((k + 1) * seg * SR); tt = np.arange(b - a) / SR
        env = np.minimum(1, np.minimum(tt / 2.5, (seg - tt) / 2.5)) ** 1.5
        for f in chords[k % 4]:
            for det in (-0.6, 0.6):  # two slightly detuned voices = soft chorus
                pad[a:b] += np.sin(2 * np.pi * (f + det) * tt) * env * .18
                pad[a:b] += np.sin(2 * np.pi * (f / 2 + det) * tt) * env * .08
    low = np.sin(2 * np.pi * 55 * t) * .12 * (.6 + .4 * np.sin(2 * np.pi * t / 16) ** 2)
    shimmer = bandsweep(rng.standard_normal(n), 4000, 4000, 2) * .025 * (.5 + .5 * np.sin(2 * np.pi * t / 8))
    x = pad + low + shimmer
    fade = np.minimum(1, np.minimum(t / 1.0, (dur - t) / 1.0))
    return x * fade


def save_music(name, x):
    MUS = OUT.parent / "music"; MUS.mkdir(parents=True, exist_ok=True)
    x = x / (np.max(np.abs(x)) + 1e-9) * .9
    with wave.open(str(MUS / f"{name}.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    for fn in (whoosh, pop, tick, riser, thud, boom, glitch):
        save(fn.__name__, fn())
    save_music("_tense", music_tense())
    print("wrote", sorted(p.name for p in OUT.glob("*.wav")))
