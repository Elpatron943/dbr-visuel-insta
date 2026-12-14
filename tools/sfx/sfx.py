"""Effets sonores du motion design des réels DBR.

Le kit (tools/sfx/kit/*.wav) est rendu une fois par earshot (github.com/Leonxlnx/earshot, licence MIT, sons
calculés en code, les réalistes appris sur des enregistrements du domaine public : libres d'usage). Les
outils de réels n'ont donc pas besoin d'earshot : ils lisent les WAV du dépôt. Pour refaire le kit :
tools/sfx/build_kit.sh.

Placement automatique (le rôle de « real-sfx ») : chaque outil connaît le temps exact de ses animations
(apparition d'une carte, coupe, verrouillage du QCM...). Il donne une liste de repères (temps, son, gain) et
render() pose chaque son au bon endroit sur la piste. Les gains par défaut restent bas : des effets sobres,
sous la voix, jamais de musique.
"""

import os
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "kit")

# niveau crête de chaque son, en part de la crête de la voix (ref de render)
GAIN = {
    "whoosh": 0.22,
    "pop": 0.18,
    "appear": 0.18,
    "tick": 0.16,
    "tock": 0.10,
    "riser": 0.16,
    "impact": 0.35,
    "success": 0.14,
    "blur": 0.12,
    "click": 0.14,
    "sting": 0.16,
}

_cache = {}


def available():
    return os.path.isdir(KIT) and os.path.exists(os.path.join(KIT, "whoosh.wav"))


def load(name, sr):
    """Son du kit en mono, au taux sr, crête ramenée à 1."""
    key = (name, sr)
    if key in _cache:
        return _cache[key]
    with wave.open(os.path.join(KIT, name + ".wav")) as w:
        rate, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(w.getnframes())
    dt = {2: np.int16, 4: np.int32}[sw]
    x = np.frombuffer(raw, dtype=dt).astype(np.float64) / np.iinfo(dt).max
    x = x.reshape(-1, ch).mean(axis=1)
    if rate != sr:
        t_new = np.arange(int(len(x) * sr / rate)) / sr
        x = np.interp(t_new, np.arange(len(x)) / rate, x)
    x = x / max(1e-9, np.max(np.abs(x)))
    _cache[key] = x
    return x


def render(cues, n, sr, ref=1.0):
    """Piste d'effets de n échantillons. cues : liste de (temps en s, nom, facteur de gain, optionnel).
    (t, nom, g, "end") fait finir le son à t (riser). ref : crête de la voix, les gains s'y rapportent."""
    out = np.zeros(n)
    if not available():
        return out
    for cue in cues:
        t, name = cue[0], cue[1]
        g = cue[2] if len(cue) > 2 else 1.0
        x = load(name, sr) * GAIN.get(name, 0.1) * g * ref
        if len(cue) > 3 and cue[3] == "end":
            t = t - len(x) / sr
        a = int(round(t * sr))
        if a < 0:
            x, a = x[-a:], 0
        if a >= n or not len(x):
            continue
        b = min(n, a + len(x))
        out[a:b] += x[:b - a]
    return out


def transitions(scenes, lead=0.12, g=1.0):
    """Un souffle discret sur chaque changement de scène (sauf la première)."""
    return [(sc["_start"] - lead, "whoosh", g) for sc in scenes[1:]]
