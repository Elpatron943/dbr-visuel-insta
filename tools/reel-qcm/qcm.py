#!/usr/bin/env python3
"""Réel DBR « La question du deal » : QCM de rendez-vous client, 9:16, voix Azure.

Usage :
  python3 tools/reel-qcm/qcm.py spec.json sortie.mp4 [--cover cover.jpg] [--voices dossier] [--draft]

Les répliques sont lues par Azure Speech (API REST). Clé : variable AZURE_SPEECH_KEY, ou secret
réseau injecté par le proxy sur l'hôte <région>.tts.speech.microsoft.com. Région : AZURE_SPEECH_REGION
(francecentral par défaut). Les fichiers voix sont gardés dans --voices pour ne pas les refaire.
--draft remplace les voix absentes par du silence de durée estimée (contrôle du montage seulement).

Images Pillow, effets sonores du kit earshot (tools/sfx, repli : bruitages numpy), pas de musique synthétisée, assemblage ffmpeg.
Création originale : aucun nom, logo ni jingle d'émission existante.
"""
import json
import math
import os
import subprocess
import sys
import tempfile
import urllib.request
import wave
from xml.sax.saxutils import escape

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sfx"))
import sfx  # noqa: E402  (effets sonores du motion design, kit earshot)

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "habillage", "fonts")
W, H, FPS, SR = 1080, 1920, 30, 44100
BG = (10, 10, 13)
CARD = (28, 28, 34)
LINE = (38, 38, 46)
EDGE = (82, 82, 91)
GOLD = (245, 197, 66)
GOLD2 = (255, 217, 138)
WHITE = (250, 250, 250)
GREY = (161, 161, 170)
RED = (239, 68, 68)
M = 80

_fcache = {}


def font(size, heavy=True):
    k = (size, heavy)
    if k not in _fcache:
        name = "DBRManrope-Heavy.ttf" if heavy else "DBRManrope-Bold.ttf"
        _fcache[k] = ImageFont.truetype(os.path.join(FONTS, name), size)
    return _fcache[k]


def clamp(x, a=0.0, b=1.0):
    return min(max(x, a), b)


def ease(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def mix(c1, c2, a):
    a = clamp(a)
    return tuple(int(c1[i] + (c2[i] - c1[i]) * a) for i in range(3))


def fade(c, a, bg=BG):
    return mix(bg, c, a)


def wrap(d, text, fnt, width):
    out, cur = [], ""
    # la ponctuation double (? ! : ; ») reste collée au mot précédent, « au mot suivant
    words = []
    for w in text.split(" "):
        if words and w in ("?", "!", ":", ";", "»"):
            words[-1] += " " + w
        elif words and words[-1] == "«":
            words[-1] += " " + w
        else:
            words.append(w)
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=fnt) <= width or not cur:
            cur = test
        else:
            out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


def ctext(d, y, text, fnt, fill):
    d.text(((W - d.textlength(text, font=fnt)) / 2, y), text, font=fnt, fill=fill)


# ---------------------------------------------------------------- voix Azure

def tts(text, voice, path, rate="0%"):
    region = os.environ.get("AZURE_SPEECH_REGION", "francecentral")
    key = os.environ.get("AZURE_SPEECH_KEY", "injecte-par-le-proxy")
    lang = "-".join(voice.split("-")[:2])
    ssml = (f'<speak version="1.0" xml:lang="{lang}"><voice name="{voice}">'
            f'<prosody rate="{rate}">{escape(text)}</prosody></voice></speak>')
    req = urllib.request.Request(
        f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1",
        data=ssml.encode("utf-8"), method="POST",
        headers={"Ocp-Apim-Subscription-Key": key, "Content-Type": "application/ssml+xml",
                 "X-Microsoft-OutputFormat": "riff-24khz-16bit-mono-pcm", "User-Agent": "dbr-reel-qcm"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    with open(path, "wb") as f:
        f.write(data)


def read_wav(path, tempo=1.0):
    if abs(tempo - 1.0) > 1e-3:
        fast = tempfile.mktemp(suffix=".wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-af", f"atempo={tempo}", fast], check=True)
        path = fast
    with wave.open(path) as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64) / 32768
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    if sr != SR:
        x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
    # retire les silences de tête et de queue
    nz = np.where(np.abs(x) > 0.01)[0]
    if len(nz):
        x = x[max(nz[0] - 400, 0):nz[-1] + 2000]
    return x


# ---------------------------------------------------------------- décor

def make_backdrop():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # projecteur en haut, halo doux, rayons fins
    cx, cy = W / 2, -200
    dx, dy = xx - cx, yy - cy
    r = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dx, dy)
    rays = (0.5 + 0.5 * np.cos(ang * 26)) ** 6
    cone = np.clip(1 - np.abs(ang) / 0.75, 0, 1)
    halo = np.exp(-((r - 0) / 1500) ** 2)
    a = 0.10 * rays * cone * halo + 0.07 * halo * cone
    # sol : cercle elliptique doré en bas
    e = ((xx - W / 2) / 620) ** 2 + ((yy - 1720) / 120) ** 2
    ring = np.exp(-((e - 1) / 0.05) ** 2) * 0.22
    a = a + ring
    base = np.array(BG, dtype=np.float32)
    gold = np.array(GOLD, dtype=np.float32)
    img = base + (gold - base) * a[..., None]
    # vignette
    v = ((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2
    img *= np.clip(1.15 - 0.55 * v, 0.35, 1)[..., None]
    calm = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    red = np.array(RED, dtype=np.float32)
    edge = np.clip(v - 0.25, 0, 1) ** 1.2
    imgr = img + (red - img) * (0.55 * edge)[..., None]
    tense = Image.fromarray(np.clip(imgr, 0, 255).astype(np.uint8))
    return calm, tense


def chrome(img, logo, spec, t, total):
    d = ImageDraw.Draw(img)
    d.text((M, 172), spec.get("kicker", "LA QUESTION DU DEAL"), font=font(34), fill=GOLD)
    img.paste(logo, (W - M - 88, 152))
    stake = spec.get("stake")
    if stake:
        f = font(30, heavy=False)
        txt = "Enjeu : " + stake
        tw = d.textlength(txt, font=f)
        d.rounded_rectangle([M, 232, M + tw + 44, 288], radius=10, fill=CARD, outline=EDGE, width=2)
        d.text((M + 22, 240), txt, font=f, fill=WHITE)
    d.rectangle([0, H - 8, int(W * clamp(t / total)), H], fill=GOLD)


# ---------------------------------------------------------------- éléments

def answer_rows(n):
    top, h, gap = 700, 150, 28
    return [(top + i * (h + gap), h) for i in range(n)]


def draw_board(img, spec, st, compact=False):
    """st : appear (0..1 par réponse), lock (index ou None), lockp, reveal (0..1)."""
    d = ImageDraw.Draw(img)
    q = spec["question"]
    answers = spec["answers"]
    good = spec["correct"]
    if compact:
        rows = [(560 + i * 92, 78) for i in range(len(answers))]
        fq, fa, fl = font(40), font(30, heavy=False), font(32)
        qy = 440
    else:
        rows = answer_rows(len(answers))
        fq, fa, fl = font(58), font(40, heavy=False), font(46)
        qy = 470
    qa = st.get("qappear", 1)
    if qa > 0:
        lines = wrap(d, q, fq, W - 2 * M - 40)
        lh = fq.size + 12
        y0 = qy + (1 - ease(qa)) * 30
        boxh = len(lines) * lh + 50
        d.rounded_rectangle([M, y0, W - M, y0 + boxh], radius=10, fill=fade(CARD, qa), outline=fade(GOLD, qa), width=3)
        for i, ln in enumerate(lines):
            ctext(d, y0 + 22 + i * lh, ln, fq, fade(WHITE, qa))
    for i, (txt, (y, h)) in enumerate(zip(answers, rows)):
        a = ease(st["appear"][i]) if "appear" in st else 1
        if a <= 0:
            continue
        x0, x1 = M + (1 - a) * -120, W - M + (1 - a) * -120
        letter = "ABCD"[i]
        fill, edge, tcol, lcol, lbg = CARD, EDGE, WHITE, BG, GOLD
        rv = st.get("reveal", 0)
        if st.get("lock") == i:
            lp = st.get("lockp", 1)
            pulse = 0.5 + 0.5 * math.sin(lp * 18) if lp < 1 else 1
            fill = mix(CARD, (70, 56, 20), 0.6 + 0.4 * pulse)
            edge = GOLD2
        if rv > 0:
            if i == good:
                fill = mix(fill, GOLD, rv)
                edge = GOLD2
                tcol = mix(WHITE, BG, rv)
                lbg = mix(GOLD, BG, rv)
                lcol = mix(BG, GOLD, rv)
            else:
                k = 1 - 0.6 * rv
                fill = fade(fill, k)
                edge = fade(EDGE, k)
                tcol = fade(WHITE, k)
                lbg = fade(GOLD, k)
        fill, edge, tcol, lbg = (fade(c, a) for c in (fill, edge, tcol, lbg))
        d.rounded_rectangle([x0, y, x1, y + h], radius=10, fill=fill, outline=edge, width=3)
        bs = h - 34 if not compact else h - 22
        bx, by = x0 + 18, y + (h - bs) / 2
        d.rounded_rectangle([bx, by, bx + bs, by + bs], radius=8, fill=lbg)
        lw = d.textlength(letter, font=fl)
        d.text((bx + (bs - lw) / 2, by + (bs - fl.size) / 2 - 6), letter, font=fl, fill=fade(lcol, a))
        tx = bx + bs + 26
        lines = wrap(d, txt, fa, x1 - tx - (24 if compact else 84))
        lh = fa.size + 6
        ty = y + (h - len(lines) * lh) / 2 - 4
        for k2, ln in enumerate(lines):
            d.text((tx, ty + k2 * lh), ln, font=fa, fill=tcol)
        if rv > 0.5 and i != good and not compact:
            # petite croix rouge discrète
            cx, cy, s = x1 - 46, y + h / 2, 16
            col = fade(RED, (rv - 0.5) * 2)
            d.line([cx - s, cy - s, cx + s, cy + s], fill=col, width=6)
            d.line([cx - s, cy + s, cx + s, cy - s], fill=col, width=6)


def draw_timer(img, remaining, total_s, a=1.0):
    d = ImageDraw.Draw(img)
    cx, cy, r = W / 2, 1505, 108
    frac = clamp(remaining / total_s)
    hot = remaining <= 3.0
    col = RED if hot else GOLD
    sec = math.ceil(remaining - 1e-6)
    beat = remaining - math.floor(remaining)
    scale = 1 + (0.10 * beat ** 3 if hot else 0)
    rr = r * scale
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=fade(CARD, a), outline=fade(LINE, a), width=14)
    if frac > 0:
        d.arc([cx - rr, cy - rr, cx + rr, cy + rr], -90, -90 + 360 * frac, fill=fade(col, a), width=14)
    f = font(int(96 * scale))
    s = str(max(sec, 0))
    tw = d.textlength(s, font=f)
    d.text((cx - tw / 2, cy - f.size * 0.62), s, font=f, fill=fade(WHITE if not hot else RED, a))


def mouth_envelope(sig):
    """Ouverture de la bouche (0 à 1) image par image, tirée du volume de la voix."""
    hop = SR // FPS
    n = max(1, len(sig) // hop)
    rms = np.array([np.sqrt(np.mean(sig[i * hop:(i + 1) * hop] ** 2)) for i in range(n)])
    ref = np.percentile(rms, 90) or 1.0
    x = np.clip((rms / ref - 0.12) / 0.88, 0, 1)
    out = np.zeros(n)
    v = 0.0
    for i in range(n):  # ouverture rapide, fermeture un peu plus lente
        v = x[i] if x[i] > v else v * 0.55 + x[i] * 0.45
        out[i] = v
    return out


# Personnages dessinés (Tony, 9/12 : deux personnes qui se parlent, bouche naturelle,
# rien ne bouge sans raison). Seuls la bouche et les paupières s'animent.
CHAR = {
    "seller": {"skin": (233, 190, 160), "hair": (52, 34, 26), "cloth": (38, 38, 46), "lapel": GOLD,
               "shirt": (245, 240, 232), "long_hair": True},
    "buyer": {"skin": (214, 168, 132), "hair": (88, 84, 82), "cloth": (52, 58, 74), "lapel": (40, 44, 58),
              "shirt": (235, 238, 245), "tie": (120, 32, 40), "long_hair": False},
    "buyer_f": {"skin": (198, 150, 118), "hair": (30, 26, 28), "cloth": (70, 52, 78), "lapel": (92, 70, 100),
                "shirt": (238, 236, 240), "long_hair": True, "bob": True},
}


def draw_character(img, side, cx, cy, scale, mouth, blink, alpha=1.0):
    """Buste centré sur (cx, cy) (centre du visage), hauteur du visage 220 * scale."""
    c = CHAR[side]
    side = side.split("_")[0]
    S = 2  # suréchantillonnage pour des bords propres
    bw, bh = int(560 * scale * S), int(700 * scale * S)
    lay = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    u = scale * S
    ox, oy = bw / 2, 250 * u  # centre du visage dans le calque

    def E(x0, y0, x1, y1, **kw):
        d.ellipse([ox + x0 * u, oy + y0 * u, ox + x1 * u, oy + y1 * u], **kw)

    # cheveux longs derrière
    if c["long_hair"]:
        bottom = 70 if c.get("bob") else 170
        d.rounded_rectangle([ox - 128 * u, oy - 120 * u, ox + 128 * u, oy + bottom * u], radius=int(100 * u), fill=c["hair"])
    # épaules et veste
    d.rounded_rectangle([ox - 250 * u, oy + 165 * u, ox + 250 * u, oy + 460 * u], radius=int(120 * u), fill=c["cloth"])
    d.polygon([(ox - 70 * u, oy + 170 * u), (ox + 70 * u, oy + 170 * u), (ox, oy + 320 * u)], fill=c["shirt"])
    if c.get("tie"):
        d.polygon([(ox - 16 * u, oy + 178 * u), (ox + 16 * u, oy + 178 * u), (ox + 24 * u, oy + 300 * u),
                   (ox, oy + 330 * u), (ox - 24 * u, oy + 300 * u)], fill=c["tie"])
    d.polygon([(ox - 70 * u, oy + 170 * u), (ox - 120 * u, oy + 200 * u), (ox - 8 * u, oy + 340 * u)], fill=c["lapel"])
    d.polygon([(ox + 70 * u, oy + 170 * u), (ox + 120 * u, oy + 200 * u), (ox + 8 * u, oy + 340 * u)], fill=c["lapel"])
    # cou
    d.rounded_rectangle([ox - 40 * u, oy + 90 * u, ox + 40 * u, oy + 185 * u], radius=int(30 * u), fill=tuple(int(v * 0.9) for v in c["skin"]))
    # oreilles et visage
    E(-112, -10, -82, 50, fill=c["skin"])
    E(82, -10, 112, 50, fill=c["skin"])
    E(-100, -120, 100, 130, fill=c["skin"])
    # cheveux du dessus
    if c["long_hair"]:
        d.chord([ox - 108 * u, oy - 132 * u, ox + 108 * u, oy + 40 * u], 180, 360, fill=c["hair"])
        d.polygon([(ox - 104 * u, oy - 50 * u), (ox - 30 * u, oy - 70 * u), (ox - 104 * u, oy + 20 * u)], fill=c["hair"])
    else:
        d.chord([ox - 104 * u, oy - 128 * u, ox + 104 * u, oy + 10 * u], 180, 360, fill=c["hair"])
        d.rectangle([ox - 104 * u, oy - 62 * u, ox - 86 * u, oy - 10 * u], fill=c["hair"])
        d.rectangle([ox + 86 * u, oy - 62 * u, ox + 104 * u, oy - 10 * u], fill=c["hair"])
    # sourcils
    brow = tuple(int(v * 0.8) for v in c["hair"])
    d.line([ox - 62 * u, oy - 30 * u, ox - 24 * u, oy - 34 * u], fill=brow, width=int(8 * u))
    d.line([ox + 24 * u, oy - 34 * u, ox + 62 * u, oy - 30 * u], fill=brow, width=int(8 * u))
    # yeux (clignement)
    for ex in (-43, 43):
        if blink:
            d.line([ox + (ex - 14) * u, oy - 4 * u, ox + (ex + 14) * u, oy - 4 * u], fill=(40, 30, 30), width=int(5 * u))
        else:
            E(ex - 15, -16, ex + 15, 8, fill=(252, 252, 252))
            E(ex - 9, -13, ex + 9, 5, fill=(48, 36, 30))
            E(ex - 3, -10, ex + 2, -5, fill=(255, 255, 255))
    # nez
    d.line([ox, oy + 2 * u, ox - 6 * u, oy + 40 * u, ox + 4 * u, oy + 44 * u], fill=tuple(int(v * 0.8) for v in c["skin"]), width=int(4 * u), joint="curve")
    # bouche : fermée = trait, ouverte = ovale sombre avec dents
    mw = (34 - 6 * mouth) * u
    mh = (4 + 34 * mouth) * u
    my = oy + 76 * u
    lip = (176, 92, 92) if side == "seller" else (150, 88, 80)
    if mouth < 0.06:
        d.arc([ox - mw, my - 10 * u, ox + mw, my + 8 * u], 20, 160, fill=lip, width=int(5 * u))
    else:
        d.ellipse([ox - mw, my - mh / 2, ox + mw, my + mh / 2], fill=(70, 24, 28), outline=lip, width=int(5 * u))
        if mouth > 0.3:
            d.rectangle([ox - mw * 0.6, my - mh / 2 + 3 * u, ox + mw * 0.6, my - mh / 2 + 9 * u], fill=(245, 245, 245))
    lay = lay.resize((bw // S, bh // S), Image.LANCZOS)
    if alpha < 1:
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    img.paste(lay, (int(cx - bw / S / 2), int(cy - 250 * scale)), lay)


def mouth_at(sc, lt):
    env = sc.get("_env")
    off, vd = sc["_voice"]
    if env is None or not (off <= lt <= off + vd):
        return 0.0
    i = int((lt - off) * FPS)
    return float(env[min(i, len(env) - 1)])


def blink_at(lt, seed):
    t = (lt + seed * 0.7) % 3.1
    return t < 0.12


def draw_speaker(img, sc, lt, dur, voice_dur, offset):
    d = ImageDraw.Draw(img)
    who = sc["speaker"]
    a = ease(lt / 0.35)
    top = sc.get("top", 640)
    if sc.get("_chars"):
        return draw_dialogue(img, sc, lt, dur, voice_dur, offset)
    # médaillon : initiale, pas de visage
    cx, cy, r = W / 2, top, 92
    col = GOLD if who.get("side") == "seller" else WHITE
    # ondes quand la personne parle
    speaking = offset <= lt <= offset + voice_dur
    if speaking:
        for k in range(3):
            ph = ((lt * 1.6) + k / 3) % 1
            rr = r + 10 + ph * (30 if sc.get("board") else 70)
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=fade(col, (1 - ph) * 0.5 * a), width=3)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fade(CARD, a), outline=fade(col, a), width=5)
    fi = font(92)
    ini = who["initial"]
    d.text((cx - d.textlength(ini, font=fi) / 2, cy - 64), ini, font=fi, fill=fade(col, a))
    ctext(d, top + r + 30, who["name"], font(44), fade(WHITE, a))
    if who.get("role"):
        ctext(d, top + r + 88, who["role"], font(32, heavy=False), fade(GREY, a))
    # sous-titres mot à mot, calés sur la durée de la voix
    fnt = font(66)
    lines = wrap(d, sc["text"], fnt, W - 2 * M - 20)
    lh = 84
    y0 = top + r + 170
    words = sc["text"].split(" ")
    weights = np.cumsum([len(w) + 2 for w in words])
    p = clamp((lt - offset) / max(voice_dur, 0.1))
    spoken = np.searchsorted(weights / weights[-1], p, side="right") if p > 0 else 0
    if lt > offset + voice_dur:
        spoken = len(words)
    qm = sc.get("quote", True)
    i = 0
    for li, ln in enumerate(lines):
        x = (W - d.textlength(ln, font=fnt)) / 2
        for w in ln.split(" "):
            c = WHITE if i < spoken else (60, 60, 68)
            if i == spoken - 1 and lt <= offset + voice_dur:
                c = GOLD
            d.text((x, y0 + li * lh), w, font=fnt, fill=fade(c, a))
            x += d.textlength(w + " ", font=fnt)
            i += 1
    if sc.get("aside"):
        ctext(d, y0 + len(lines) * lh + 30, sc["aside"], font(34, heavy=False), fade(GREY, a))


def draw_dialogue(img, sc, lt, dur, voice_dur, offset):
    """Les deux personnages face à face ; celui qui parle est net, l'autre écoute en retrait."""
    d = ImageDraw.Draw(img)
    who = sc["speaker"]
    side = who.get("side", "buyer")
    key = {"buyer": sc.get("_buyer", "buyer"), "seller": "seller"}
    mouth = mouth_at(sc, lt)
    if sc.get("board"):  # après le QCM : seul le personnage qui parle, sous le tableau
        cy = sc.get("top", 1050) + 40
        draw_character(img, key[side], W / 2, cy, 0.55, mouth, blink_at(lt, 1))
        y0 = cy + 260
    else:
        cy = 640
        other = "seller" if side == "buyer" else "buyer"
        pos = {"buyer": W * 0.27, "seller": W * 0.73}
        draw_character(img, key[other], pos[other], cy + 20, 0.72, 0.0, blink_at(lt, 2), alpha=0.45)
        draw_character(img, key[side], pos[side], cy, 0.82, mouth, blink_at(lt, 1))
        nx = pos[side]
        f1, f2 = font(40), font(28, heavy=False)
        tw = d.textlength(who["name"], font=f1)
        d.text((nx - tw / 2, cy + 400), who["name"], font=f1, fill=GOLD if side == "seller" else WHITE)
        if who.get("role"):
            tw = d.textlength(who["role"], font=f2)
            d.text((nx - tw / 2, cy + 450), who["role"], font=f2, fill=GREY)
        y0 = cy + 540
    # sous-titres mot à mot
    fnt = font(64)
    lines = wrap(d, sc["text"], fnt, W - 2 * M - 20)
    lh = 82
    words = sc["text"].split(" ")
    weights = np.cumsum([len(w) + 2 for w in words])
    p = clamp((lt - offset) / max(voice_dur, 0.1))
    spoken = np.searchsorted(weights / weights[-1], p, side="right") if p > 0 else 0
    if lt > offset + voice_dur:
        spoken = len(words)
    i = 0
    for li, ln in enumerate(lines):
        x = (W - d.textlength(ln, font=fnt)) / 2
        for w in ln.split(" "):
            c = WHITE if i < spoken else (60, 60, 68)
            if i == spoken - 1 and lt <= offset + voice_dur:
                c = GOLD
            d.text((x, y0 + li * lh), w, font=fnt, fill=c)
            x += d.textlength(w + " ", font=fnt)
            i += 1


# ---------------------------------------------------------------- scènes

def scene_title(img, sc, lt, dur):
    d = ImageDraw.Draw(img)
    size = sc.get("size", 124)
    f1 = font(size)
    lines = sc["lines"]
    y = 620
    fast = 0.5 if not sc.get("say") else 0.25
    for i, ln in enumerate(lines):
        p = ease((lt - 0.15 * i) / fast)
        col = GOLD if i == len(lines) - 1 else WHITE
        ctext(d, y + i * int(size * 1.13) + (1 - p) * 50, ln, f1, fade(col, p))
    if not sc.get("sub"):
        return
    p = ease((lt - 0.6) / 0.5)
    f2 = font(44, heavy=False)
    for i, ln in enumerate(wrap(d, sc["sub"], f2, W - 2 * M)):
        ctext(d, y + len(lines) * 140 + 60 + i * 60, ln, f2, fade(GREY, p))


def scene_text(img, sc, lt, dur):
    d = ImageDraw.Draw(img)
    y = sc.get("y", 640)
    for i, item in enumerate(sc["items"]):
        p = ease((lt - 0.35 * i) / 0.45)
        f = font(item.get("size", 60), heavy=item.get("heavy", True))
        col = {"gold": GOLD, "grey": GREY}.get(item.get("color"), WHITE)
        for ln in wrap(d, item["text"], f, W - 2 * M):
            ctext(d, y + (1 - p) * 30, ln, f, fade(col, p))
            y += f.size + 16
        y += item.get("gap", 30)


def scene_why(img, sc, lt, dur):
    d = ImageDraw.Draw(img)
    ctext(d, 420, sc["title"], font(62), fade(WHITE, ease(lt / 0.4)))
    y = 560
    for i, (letter, txt) in enumerate(sc["items"]):
        p = ease((lt - 0.3 - 0.55 * i) / 0.45)
        good = letter == "ABCD"[sc["correct"]]
        h = 200
        fill = mix(CARD, (60, 48, 16), 0.8) if good else CARD
        d.rounded_rectangle([M, y, W - M, y + h], radius=10, fill=fade(fill, p), outline=fade(GOLD if good else EDGE, p), width=3)
        bs = 76
        d.rounded_rectangle([M + 22, y + 22, M + 22 + bs, y + 22 + bs], radius=8, fill=fade(GOLD, p))
        fl = font(44)
        d.text((M + 22 + (bs - d.textlength(letter, font=fl)) / 2, y + 26), letter, font=fl, fill=BG)
        fa = font(38, heavy=False)
        lines = wrap(d, txt, fa, W - 2 * M - bs - 80)
        for k, ln in enumerate(lines):
            d.text((M + bs + 50, y + 28 + k * 48), ln, font=fa, fill=fade(WHITE if good else GREY, p))
        y += h + 24


def paste_fade(img, im, xy, a):
    if a <= 0:
        return
    im = im.copy()
    al = im.getchannel("A").point(lambda v: int(v * a))
    im.putalpha(al)
    img.paste(im, (int(xy[0]), int(xy[1])), im)


def scene_cta(img, sc, lt, dur, badges):
    d = ImageDraw.Draw(img)
    y = 430
    p = ease(lt / 0.4)
    for ln in wrap(d, sc["text"], font(66), W - 2 * M):
        ctext(d, y + (1 - p) * 30, ln, font(66), fade(WHITE, p))
        y += 82
    y += 45
    for i, blk in enumerate(sc["blocks"]):
        p = ease((lt - 0.4 - 0.7 * i) / 0.45)
        f1, f2 = font(56), font(40, heavy=False)
        l2 = wrap(d, blk.get("sub", ""), f2, W - 2 * M - 80) if blk.get("sub") else []
        h = 60 + f1.size + len(l2) * 52
        if blk.get("free"):
            h += 92
        if blk.get("badges"):
            h += 140
        d.rounded_rectangle([M, y, W - M, y + h], radius=10, fill=fade(CARD, p), outline=fade(GOLD if i == 0 else EDGE, p), width=3)
        yy = y + 28
        ctext(d, yy, blk["title"], f1, fade(WHITE, p))
        yy += f1.size + 22
        if blk.get("free"):
            ff = font(48)
            tw = d.textlength(blk["free"], font=ff)
            d.rounded_rectangle([(W - tw) / 2 - 30, yy, (W + tw) / 2 + 30, yy + 72], radius=10, fill=fade(GOLD, p))
            ctext(d, yy + 6, blk["free"], ff, fade(BG, p) if p > 0.5 else fade(GOLD, p))
            yy += 92
        for ln in l2:
            ctext(d, yy, ln, f2, fade(GOLD if not blk.get("badges") else GREY, p))
            yy += 52
        if blk.get("badges"):
            bh = 104
            ims = [b.resize((int(b.width * bh / b.height), bh), Image.LANCZOS) for b in badges]
            tot = sum(b.width for b in ims) + 36 * (len(ims) - 1)
            x = (W - tot) / 2
            for b in ims:
                paste_fade(img, b, (x, yy + 14), p)
                x += b.width + 36
        y += h + 30


def scene_end(img, sc, lt, dur, logo_big):
    d = ImageDraw.Draw(img)
    p = ease(lt / 0.5)
    f = font(84)
    y = 640
    for ln in wrap(d, sc["text"], f, W - 2 * M):
        ctext(d, y + (1 - p) * 40, ln, f, fade(WHITE, p))
        y += 100
    p2 = ease((lt - 0.5) / 0.5)
    ctext(d, y + 40, sc["sub"], font(46, heavy=False), fade(GOLD, p2))
    p3 = ease((lt - 0.9) / 0.5)
    lg = logo_big
    img.paste(Image.blend(Image.new("RGB", lg.size, BG), lg, p3), ((W - lg.width) // 2, y + 170))
    ctext(d, y + 200 + lg.height, "daily-business-review.com", font(40, heavy=False), fade(WHITE, p3))


# ---------------------------------------------------------------- montage

def build_timeline(spec, voices_dir, draft):
    os.makedirs(voices_dir, exist_ok=True)
    for sc in spec["scenes"]:
        sc["_chars"] = bool(spec.get("characters"))
        sc["_buyer"] = "buyer_f" if spec.get("buyer_gender") == "f" else "buyer"
    voices = spec["voices"]
    clips = []  # (start, signal)
    t = 0.0
    for idx, sc in enumerate(spec["scenes"]):
        sc["_start"] = t
        if sc["type"] == "line":
            who = sc["speaker"]
            v = voices[who["voice"]]
            path = os.path.join(voices_dir, sc.get("voice_file") or f"{idx:02d}-{who['voice']}.wav")
            if not os.path.exists(path):
                if draft:
                    sig = np.zeros(int(SR * (0.25 + len(sc["text"]) / 15)))
                else:
                    tts(sc["text"], v["name"], path, v.get("rate", "0%"))
            if os.path.exists(path):
                sig = read_wav(path, sc.get("tempo", v.get("tempo", 1.0))) * v.get("gain", 1.0)
            off = sc.get("offset", 0.45)
            sc["_voice"] = (off, len(sig) / SR)
            sc["_env"] = mouth_envelope(sig)
            clips.append((t + off, sig))
            sc["_dur"] = off + len(sig) / SR + sc.get("tail", 0.9)
        elif sc["type"] == "title" and sc.get("say"):
            # accroche dite par la narratrice (voix de Sarah)
            v = voices[sc.get("voice", "sarah")]
            path = os.path.join(voices_dir, f"{idx:02d}-accroche.wav")
            if not os.path.exists(path) and not draft:
                tts(sc["say"], v["name"], path, v.get("rate", "0%"))
            sig = read_wav(path, v.get("tempo", 1.0)) if os.path.exists(path) else np.zeros(int(SR * 1.2))
            clips.append((t + 0.1, sig))
            sc["_dur"] = max(sc.get("duration", 1.0), 0.1 + len(sig) / SR + 0.15)
        elif sc["type"] == "qcm":
            sc["_dur"] = sc["appear"] + sc["timer"] + sc["lock"] + sc["reveal"]
        else:
            sc["_dur"] = sc["duration"]
        t += sc["_dur"]
    return t, clips


def board_state(sc, lt, n):
    ap, tm, lk = sc["appear"], sc["timer"], sc["lock"]
    st = {"qappear": clamp(lt / 0.4),
          "appear": [clamp((lt - 0.5 - sc.get("step", 0.55) * i) / 0.35) for i in range(n)]}
    if lt >= ap + tm:
        st["lock"] = sc["locked"]
        st["lockp"] = clamp((lt - ap - tm) / lk)
    if lt >= ap + tm + lk:
        st["reveal"] = clamp((lt - ap - tm - lk) / 0.5)
    return st


# Mode « dynamic » (Tony, 9/12) : plans très courts. Chaque scène est découpée en plans
# de SHOT secondes, coupe franche entre deux plans, cadrage qui change (plan large,
# serré), zoom doux. Pas de flash (Tony, 9/12 : trop agressif).
SHOT = 1.7
FRAMING = {"title": [1.0, 1.06], "line": [1.0, 1.05, 1.025], "text": [1.0, 1.05],
           "why": [1.0, 1.1], "qcm": [1.0, 1.03], "cta": [1.0], "end": [1.0]}


def shots(sc):
    n = max(1, int(round(sc["_dur"] / SHOT)))
    return n, sc["_dur"] / n


def camera(img, sc, lt):
    n, ln = shots(sc)
    i = min(n - 1, int(lt / ln))
    slt = lt - i * ln
    levels = FRAMING.get(sc["type"], [1.0])
    z = levels[i % len(levels)]
    z *= 1 + 0.008 * slt + 0.012 * (1 - ease(slt / 0.3))
    if sc["type"] == "qcm" and sc["appear"] <= lt < sc["appear"] + sc["timer"]:
        rem = sc["timer"] - (lt - sc["appear"])
        if rem <= 3:  # le cadre se resserre sur les dernières secondes
            z *= 1 + 0.008 * (3 - rem)
    if z > 1.001:
        cx = W / 2 + (0 if i % 3 == 0 else (24 if i % 2 else -24))
        cy = H * 0.47
        w, h = W / z, H / z
        x0 = min(max(cx - w / 2, 0), W - w)
        y0 = min(max(cy - h / 2, 0), H - h)
        img = img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))
    return img


def render_frame(spec, ctx, t, total):
    scenes = spec["scenes"]
    k = max(i for i, s in enumerate(scenes) if s["_start"] <= t + 1e-9)
    sc = scenes[k]
    lt, dur = t - sc["_start"], sc["_dur"]
    tension = 0.0
    if sc["type"] == "qcm":
        ap, tm = sc["appear"], sc["timer"]
        tension = clamp((lt - ap) / tm) if lt < ap + tm else max(0.0, 1 - (lt - ap - tm) / 0.8)
    img = Image.blend(ctx["calm"], ctx["tense"], tension * 0.9) if tension > 0 else ctx["calm"].copy()
    if sc["type"] == "qcm" and sc["appear"] <= lt < sc["appear"] + sc["timer"]:
        rem = sc["timer"] - (lt - sc["appear"])
        if rem <= 3:
            beat = rem - math.floor(rem)
            img = Image.blend(img, ctx["tense"], (0.2 if spec.get("dynamic") else 0.6) * beat ** 2)
    dyn = spec.get("dynamic")
    if not dyn:
        chrome(img, ctx["logo"], spec, t, total)
    n = len(spec["answers"])
    if sc["type"] == "title":
        scene_title(img, sc, lt, dur)
    elif sc["type"] == "text":
        scene_text(img, sc, lt, dur)
    elif sc["type"] == "why":
        scene_why(img, sc, lt, dur)
    elif sc["type"] == "end":
        scene_end(img, sc, lt, dur, ctx["logo_big"])
    elif sc["type"] == "cta":
        scene_cta(img, sc, lt, dur, ctx["badges"])
    elif sc["type"] == "line":
        off, vd = sc["_voice"]
        if sc.get("board"):
            draw_board(img, spec, {"lock": spec["correct"], "reveal": 1}, compact=True)
        draw_speaker(img, sc, lt, dur, vd, off)
    elif sc["type"] == "qcm":
        st = board_state(sc, lt, n)
        draw_board(img, spec, st)
        ap, tm = sc["appear"], sc["timer"]
        d = ImageDraw.Draw(img)
        if lt < ap + tm:
            rem = tm if lt < ap else tm - (lt - ap)
            draw_timer(img, rem, tm, a=ease((lt - ap + 0.6) / 0.6))
            if lt >= ap:
                ctext(d, 1630, sc.get("prompt", "Ta réponse en commentaire"), font(36, heavy=False), fade(GREY, ease((lt - ap) / 0.5)))
        else:
            letter = "ABCD"[sc["locked"]]
            msg = "Réponse " + letter + ", verrouillée." if "reveal" not in st else "Bonne réponse : " + "ABCD"[spec["correct"]]
            ctext(d, 1450, msg, font(56), GOLD)
    if dyn:
        img = camera(img, sc, lt)
        chrome(img, ctx["logo"], spec, t, total)
        return img
    # fondu entre scènes
    if dur - lt < 0.25 and k < len(scenes) - 1 and not sc.get("cut"):
        img = Image.blend(img, ctx["calm"], ease((0.25 - (dur - lt)) / 0.25))
    return img


# ---------------------------------------------------------------- son

def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def add(out, start, sig, gain=1.0):
    a = int(start * SR)
    if a >= len(out) or a + len(sig) <= 0:
        return
    b = min(a + len(sig), len(out))
    out[a:b] += gain * sig[:b - a]


def tone(f, dur, decay=4.0, harm=(1, 0.3, 0.12)):
    s = np.arange(int(dur * SR)) / SR
    x = sum(h * np.sin(2 * np.pi * f * (k + 1) * s) for k, h in enumerate(harm))
    att = np.minimum(1, s / 0.01)
    return x * att * np.exp(-s * decay)


def chord(notes, dur, decay=1.5):
    return sum(tone(midi(n), dur, decay) for n in notes) / len(notes)


def kick(amp=1.0):
    s = np.arange(int(0.4 * SR)) / SR
    return amp * np.sin(2 * np.pi * (45 + 100 * np.exp(-s * 28)) * s) * np.exp(-s * 8)


def heartbeat():
    return np.concatenate([kick(1.0)[:int(0.18 * SR)], kick(0.7)])


def tick(rng, hi=True):
    L = int(0.04 * SR)
    s = np.arange(L) / SR
    n = rng.standard_normal(L)
    n = n - np.convolve(n, np.ones(4) / 4, mode="same")
    return (n * 0.6 + 0.6 * np.sin(2 * np.pi * (2400 if hi else 1800) * s)) * np.exp(-s * 140)


def riser(dur, rng):
    L = int(dur * SR)
    s = np.arange(L) / SR
    n = rng.standard_normal(L)
    n = np.convolve(n, np.ones(8) / 8, mode="same")
    sweep = np.sin(2 * np.pi * np.cumsum(200 + 900 * (s / dur) ** 2) / SR)
    return (0.6 * n + 0.4 * sweep) * (s / dur) ** 2


def whoosh(rng, dur=0.22):
    m = int(dur * SR)
    x = rng.standard_normal(m)
    x = np.convolve(x, np.ones(9) / 9, mode="same")
    env = np.sin(np.linspace(0, np.pi, m)) ** 2
    return x * env * 0.5


def soundtrack(spec, total, clips):
    rng = np.random.default_rng(spec.get("seed", 7))
    n = int(total * SR) + SR
    mus = np.zeros(n)
    sfx_track = np.zeros(n)
    vox = np.zeros(n)
    for st, sig in clips:
        add(vox, st, sig)
    # nappe grave continue (ré mineur), plus dense pendant le QCM
    tt = np.arange(n) / SR
    drone = 0.05 * (np.sin(2 * np.pi * midi(38) * tt) + 0.5 * np.sin(2 * np.pi * midi(45) * tt)
                    + 0.3 * np.sin(2 * np.pi * midi(50) * tt * 1.001))
    lvl = np.full(n, 0.7)
    scenes = spec["scenes"]
    for sc in scenes:
        s0 = sc["_start"]
        a, b = int(s0 * SR), int((s0 + sc["_dur"]) * SR)
        if sc["type"] == "qcm":
            ap, tm = sc["appear"], sc["timer"]
            ramp = np.clip((tt[a:b] - s0 - ap) / tm, 0, 1)
            lvl[a:b] = 0.8 + 0.9 * ramp
            # silence net au verrouillage
            c = int((s0 + ap + tm) * SR)
            e = int((s0 + ap + tm + sc["lock"]) * SR)
            lvl[c:e] = 0.0
        if sc["type"] in ("why", "end", "cta"):
            lvl[a:b] = 0.5
    mus += drone * lvl[:n]
    # effets du kit earshot (tools/sfx) : sobres, à la place des bruitages synthétisés
    kit = sfx.available() and spec.get("sfx", True)
    cues = sfx.transitions(scenes, g=0.8) if kit else []
    # pulsation : battements plus serrés à l'approche du verrouillage
    for sc in scenes:
        s0, d = sc["_start"], sc["_dur"]
        if sc["type"] == "qcm":
            ap, tm, lk = sc["appear"], sc["timer"], sc["lock"]
            t = s0
            while t < s0 + ap + tm - 0.05:
                prog = clamp((t - s0 - ap) / tm)
                add(mus, t, heartbeat(), 0.55 + 0.35 * prog)
                t += 0.9 - 0.45 * prog
            # une seconde = un tic, plus fort sur la fin
            for k in range(int(tm)):
                tk = s0 + ap + k
                if kit:
                    cues += [(tk, "tick", 0.75 + 0.06 * k), (tk + 0.5, "tock", 0.6 + 0.05 * k)]
                else:
                    add(sfx_track, tk, tick(rng, True), 0.25 + 0.04 * k)
                    add(sfx_track, tk + 0.5, tick(rng, False), 0.12 + 0.02 * k)
            if kit:  # les réponses qui s'affichent, une à une
                cues += [(s0 + 0.5 + sc.get("step", 0.55) * i, "pop", 0.6) for i in range(len(spec["answers"]))]
            # arpège qui monte
            notes = [62, 65, 69, 72, 74, 77, 81]
            t, step, i = s0 + 0.2, 0.25, 0
            while t < s0 + ap + tm:
                prog = clamp((t - s0 - ap) / tm)
                add(mus, t, tone(midi(notes[i % len(notes)] + (12 if prog > 0.6 else 0)), 0.3, 9), 0.06 + 0.06 * prog)
                t += step * (1 - 0.45 * prog)
                i += 1
            # verrouillage : impact, puis révélation : accord majeur lumineux
            if kit:
                cues += [(s0 + ap + tm, "riser", 1.0, "end"), (s0 + ap + tm, "impact", 1.0),
                         (s0 + ap + tm + lk, "success", 1.0)]
            else:
                add(sfx_track, s0 + ap + tm - 2.2, riser(2.2, rng), 0.25)
                add(sfx_track, s0 + ap + tm, kick(1.0), 0.9)
                add(sfx_track, s0 + ap + tm, chord([38, 45, 50], 1.2, 2.5), 0.5)
            add(mus, s0 + ap + tm + lk, chord([62, 66, 69, 74, 78], 3.0, 1.2), 0.5)
            add(mus, s0 + ap + tm + lk, chord([50, 57], 3.0, 1.0), 0.4)
        elif sc["type"] == "title":
            add(mus, s0, kick(1.0), 0.8)
            add(mus, s0, chord([50, 53, 57, 62], 2.5, 1.4), 0.45)
            if kit:
                cues.append((s0 + 0.05, "impact", 0.6))
            else:
                add(sfx_track, s0 + d - 0.8, riser(0.8, rng), 0.12)
        elif sc["type"] in ("line", "text", "why"):
            t = s0
            while t < s0 + d:
                add(mus, t, kick(0.5), 0.35)
                t += 1.25
        elif sc["type"] in ("end", "cta"):
            add(mus, s0, chord([50, 57, 62, 65, 69], 3.5, 0.9), 0.4)
            if kit and sc["type"] == "cta":
                cues.append((s0 + 0.4, "appear", 0.8))
    if not spec.get("music", True):
        mus[:] = 0  # règle de Tony : pas de musique synthétisée
    if spec.get("dynamic"):  # souffle bref sur chaque coupe
        for sc in scenes:
            ns, ln = shots(sc)
            for i in range(ns):
                tc = sc["_start"] + i * ln
                if tc > 0 and kit and i > 0:
                    cues.append((tc - 0.1, "whoosh", 0.6))
                elif tc > 0 and not kit:
                    add(sfx_track, tc - 0.06, whoosh(rng), 0.12)
    if cues:
        sfx_track += sfx.render(cues, n, SR, ref=np.max(np.abs(vox))) / 0.8  # le mélange multiplie les effets par 0,8
    # baisse la musique sous les voix
    env = np.abs(vox)
    win = int(0.15 * SR)
    env = np.convolve(env, np.ones(win) / win, mode="same")
    duck = 1 - 0.55 * np.clip(env / 0.03, 0, 1)
    out = (mus * duck + sfx_track * (0.6 + 0.4 * duck)) * 0.8 + vox * 1.0
    fo = int(1.2 * SR)
    out[:n][-fo:] *= np.linspace(1, 0, fo)
    out = out[:int(total * SR)]
    return out / max(1e-9, np.max(np.abs(out))) * 0.9


def write_wav(path, x):
    data = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(np.stack([data, data], axis=1).tobytes())


def main():
    args = sys.argv[1:]
    opts = {}
    for flag in ("--cover", "--voices"):
        if flag in args:
            i = args.index(flag)
            opts[flag] = args[i + 1]
            del args[i:i + 2]
    draft = "--draft" in args
    if draft:
        args.remove("--draft")
    spec_path, out_path = args
    spec = json.load(open(spec_path, encoding="utf-8"))
    voices_dir = opts.get("--voices") or os.path.join(os.path.dirname(os.path.abspath(out_path)), "voix")
    total, clips = build_timeline(spec, voices_dir, draft)
    logo = Image.open(os.path.join(HERE, "logo-dbr.png")).convert("RGB")
    calm, tense = make_backdrop()
    ctx = {"logo": logo.resize((88, 88), Image.LANCZOS), "logo_big": logo.resize((150, 150), Image.LANCZOS),
           "calm": calm, "tense": tense,
           "badges": [Image.open(os.path.join(HERE, f)).convert("RGBA") for f in ("badge-app-store.png", "badge-google-play.png")]}
    tmp = tempfile.mkdtemp()
    wav = os.path.join(tmp, "mix.wav")
    write_wav(wav, soundtrack(spec, total, clips))
    nframes = int(round(total * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", wav, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "20",
           "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", "-shortest", out_path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(nframes):
        p.stdin.write(render_frame(spec, ctx, f / FPS, total).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        sys.exit("ffmpeg a échoué")
    if "--cover" in opts:
        sc = next(s for s in spec["scenes"] if s["type"] == "qcm")
        t = sc["_start"] + sc["appear"] + 1.5
        render_frame(spec, ctx, t, total).save(opts["--cover"], quality=92)
    print(f"{out_path} : {total:.1f} s, {nframes} images")


if __name__ == "__main__":
    main()
