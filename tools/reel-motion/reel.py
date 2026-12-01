#!/usr/bin/env python3
"""Réel DBR sans personnage : motion design typographique 9:16 et bande son générée.

Usage :
  python3 tools/reel-motion/reel.py spec.json sortie.mp4 [--cover cover.jpg]

spec.json :
{
  "kicker": "PHRASE FAUSSE, PHRASE JUSTE",
  "scenes": [
    {"type": "hook", "lines": ["Le client ne défend", "pas ton calcul."], "gold": ["sien"], "duration": 3.5},
    {"type": "quote", "label": "La phrase fausse", "tone": "wrong", "text": "...", "note": "...", "duration": 4.5},
    {"type": "list", "title": "Trois questions", "gold": ["questions"], "items": [{"title": "...", "text": "..."}], "duration": 7},
    {"type": "statement", "text": "...", "gold": ["..."], "duration": 3.5},
    {"type": "end", "text": "Et toi, ... ?", "cta": "daily-business-review.com", "duration": 3.5}
  ],
  "music": {"bpm": 96, "seed": 1}
}

Tout est produit en local : images Pillow, musique synthétisée par numpy (aucune piste tierce,
donc aucun droit à céder), assemblage ffmpeg. Polices Manrope (SIL Open Font License).
"""
import json
import math
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "habillage", "fonts")
W, H, FPS = 1080, 1920, 30
BG = (10, 10, 13)
CARD = (28, 28, 34)
LINE = (38, 38, 46)
GOLD = (245, 197, 66)
WHITE = (250, 250, 250)
GREY = (161, 161, 170)
RED = (239, 68, 68)
MARGIN = 90
SR = 44100


def font(size, heavy=False):
    name = "DBRManrope-Heavy.ttf" if heavy else "DBRManrope-Bold.ttf"
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def ease_out(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    t = min(max(t, 0.0), 1.0)
    return 3 * t * t - 2 * t * t * t


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=fnt) <= width or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def blend(c, a, bg=BG):
    return tuple(int(bg[i] + (c[i] - bg[i]) * a) for i in range(3))


def is_gold(word, gold):
    w = word.strip(".,;:!?«»  ").lower()
    return any(w == g.lower() for g in gold)


# ---------- décor ----------

def background(t, total):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # faisceau de courbes or, en haut à droite, qui ondule lentement
    for k in range(22):
        a = 0.10 + 0.25 * (k / 22)
        col = blend(GOLD, a * 0.55)
        pts = []
        phase = t * 0.35 + k * 0.12
        for s in range(0, 41):
            u = s / 40
            x = 520 + u * 700
            y = -40 + (u ** 1.6) * (520 + k * 14) + math.sin(u * 3.2 + phase) * 22
            pts.append((x, y))
        d.line(pts, fill=col, width=2)
    # bande or diagonale en bas à droite, qui glisse doucement
    off = 30 * math.sin(t * 0.4)
    x0 = 1000 + off
    d.polygon([(x0, 1500), (x0 + 60, 1500), (x0 - 140, 1920), (x0 - 200, 1920)], fill=blend(GOLD, 0.85))
    # barre de progression
    p = min(t / total, 1)
    d.rectangle([0, H - 10, int(W * p), H], fill=GOLD)
    return img


def chrome(img, logo, kicker, a=1.0):
    d = ImageDraw.Draw(img)
    f = font(30)
    d.text((MARGIN, 182), kicker, font=f, fill=blend(GOLD, a))
    lg = logo.resize((96, 96))
    img.paste(lg, (W - MARGIN - 96, 160))
    f2 = font(30)
    d.text((MARGIN, H - 300), "DBR", font=f2, fill=blend(WHITE, 0.9))
    x = MARGIN + d.textlength("DBR", font=f2)
    d.text((x, H - 300), " · daily-business-review.com", font=f2, fill=blend(GREY, 0.9))


# ---------- scènes ----------

def draw_words(img, lines, fnt, x, y, lh, t, gold, start=0.0, step=0.11, color=WHITE):
    """Mots qui montent un par un. Renvoie la hauteur utilisée."""
    d = ImageDraw.Draw(img)
    i = 0
    for li, line in enumerate(lines):
        cx = x
        for w in line.split(" "):
            p = ease_out((t - start - i * step) / 0.45)
            if p > 0:
                col = GOLD if is_gold(w, gold) else color
                d.text((cx, y + li * lh + (1 - p) * 40), w, font=fnt, fill=blend(col, p))
            cx += d.textlength(w + " ", font=fnt)
            i += 1
    return len(lines) * lh


def scene_hook(img, s, t, dur):
    d = ImageDraw.Draw(img)
    fnt = font(118, heavy=True)
    lines = s.get("lines") or wrap(d, s["text"], fnt, W - 2 * MARGIN)
    lh = 132
    top = 820 - len(lines) * lh // 2
    bar = ease_out(t / 0.5)
    d.rectangle([MARGIN, top - 70, MARGIN + int(120 * bar), top - 62], fill=GOLD)
    draw_words(img, lines, fnt, MARGIN, top, lh, t, s.get("gold", []), start=0.1, step=0.13)


def scene_statement(img, s, t, dur):
    d = ImageDraw.Draw(img)
    size = s.get("size", 92)
    fnt = font(size, heavy=True)
    lines = s.get("lines") or wrap(d, s["text"], fnt, W - 2 * MARGIN)
    lh = int(size * 1.16)
    top = 860 - len(lines) * lh // 2
    draw_words(img, lines, fnt, MARGIN, top, lh, t, s.get("gold", []), start=0.05, step=0.09)


def scene_quote(img, s, t, dur):
    d = ImageDraw.Draw(img)
    wrong = s.get("tone") == "wrong"
    accent = RED if wrong else GOLD
    pl = ease_out(t / 0.4)
    lab = s["label"].upper()
    fl = font(40)
    d.text((MARGIN, 560 + (1 - pl) * 20), lab, font=fl, fill=blend(accent, pl))
    fq = font(76, heavy=True)
    text = "« " + s["text"] + " »"
    lines = wrap(d, text, fq, W - 2 * MARGIN)
    lh = 94
    y0 = 650
    h = draw_words(img, lines, fq, MARGIN, y0, lh, t, [], start=0.25, step=0.06,
                   color=WHITE if not wrong else (225, 225, 230))
    n_words = len(text.split())
    t_full = 0.25 + n_words * 0.06 + 0.4
    if wrong:
        # le stylo rouge barre la phrase ligne par ligne
        ps = (t - t_full - 0.2) / 0.5
        for li, line in enumerate(lines):
            p = ease_in_out(ps * len(lines) - li)
            if p > 0:
                ly = y0 + li * lh + 50
                lw = d.textlength(line, font=fq)
                d.rectangle([MARGIN, ly, MARGIN + int(lw * p), ly + 9], fill=RED)
    else:
        ps = ease_out((t - t_full) / 0.5)
        if ps > 0:
            d.rectangle([MARGIN - 34, y0 + 6, MARGIN - 26, y0 + 6 + int(h * ps) - 20], fill=GOLD)
    if s.get("note"):
        fn = font(44)
        pn = ease_out((t - t_full - 0.6) / 0.5)
        if pn > 0:
            for li, line in enumerate(wrap(d, s["note"], fn, W - 2 * MARGIN)):
                d.text((MARGIN, y0 + h + 60 + li * 60 + (1 - pn) * 20), line, font=fn, fill=blend(GREY, pn))


def scene_list(img, s, t, dur):
    d = ImageDraw.Draw(img)
    ft = font(80, heavy=True)
    tl = wrap(d, s["title"], ft, W - 2 * MARGIN)
    draw_words(img, tl, ft, MARGIN, 400, 94, t, s.get("gold", []), step=0.08)
    y = 400 + len(tl) * 94 + 70
    items = s["items"]
    per = (dur - 1.2) / len(items)
    fi, fx, fn = font(50, heavy=True), font(40), font(40, heavy=True)
    for k, it in enumerate(items):
        p = ease_out((t - 0.5 - k * per) / 0.5)
        tx = wrap(d, it.get("text", ""), fx, W - 2 * MARGIN - 170)
        hh = 80 + 52 * len(tx) + 40
        if p > 0:
            x = MARGIN + (1 - p) * 80
            d.rounded_rectangle([x, y, x + W - 2 * MARGIN, y + hh], radius=16,
                                fill=blend(CARD, p), outline=blend(LINE, p), width=2)
            d.rounded_rectangle([x + 34, y + 40, x + 104, y + 110], radius=12, fill=blend(GOLD, p))
            num = str(k + 1)
            d.text((x + 69 - d.textlength(num, font=fn) / 2, y + 50), num, font=fn, fill=blend(BG, p, GOLD))
            d.text((x + 140, y + 30), it["title"], font=fi, fill=blend(WHITE, p))
            for li, line in enumerate(tx):
                d.text((x + 140, y + 100 + li * 52), line, font=fx, fill=blend(GREY, p))
        y += hh + 26


def scene_end(img, s, t, dur, logo):
    d = ImageDraw.Draw(img)
    fq = font(86, heavy=True)
    lines = wrap(d, s["text"], fq, W - 2 * MARGIN)
    draw_words(img, lines, fq, MARGIN, 640, 104, t, s.get("gold", []), step=0.09)
    p = ease_out((t - 1.2) / 0.6)
    if p > 0 and s.get("cta"):
        fc = font(44, heavy=True)
        y = 640 + len(lines) * 104 + 90
        tw = d.textlength(s["cta"], font=fc)
        d.rounded_rectangle([MARGIN, y, MARGIN + tw + 80, y + 96], radius=14, fill=blend(GOLD, p))
        d.text((MARGIN + 40, y + 20), s["cta"], font=fc, fill=blend(BG, p, GOLD))


def render_frame(spec, logo, t, total, starts):
    img = background(t, total)
    k = max(i for i, st in enumerate(starts) if st <= t + 1e-9)
    k = min(k, len(spec["scenes"]) - 1)
    s = spec["scenes"][k]
    lt = t - starts[k]
    dur = s["duration"]
    chrome(img, logo, spec.get("kicker", ""))
    layer = Image.new("RGB", (W, H), BG)
    layer.paste(img)
    fn = {"hook": scene_hook, "statement": scene_statement, "quote": scene_quote, "list": scene_list}
    if s["type"] == "end":
        scene_end(img, s, lt, dur, logo)
    else:
        fn[s["type"]](img, s, lt, dur)
    # fondu de sortie de scène (sauf la dernière)
    out = (lt - (dur - 0.35)) / 0.35
    if out > 0 and k < len(spec["scenes"]) - 1:
        img = Image.blend(img, layer, ease_in_out(out))
    return img


# ---------- musique ----------

def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def synth_music(total, bpm=96, seed=1, transitions=()):
    rng = np.random.default_rng(seed)
    n = int(total * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    beat = 60 / bpm
    bar = beat * 4
    # La mineur, Fa, Do, Sol : nappe douce
    chords = [[57, 60, 64], [53, 57, 60], [48, 55, 60], [55, 59, 62]]
    bass = [45, 41, 48, 43]
    i = 0
    tb = 0.0
    while tb < total:
        a, b = int(tb * SR), min(int((tb + bar) * SR), n)
        seg = t[a:b] - tb
        env = np.minimum(1, seg / 0.6) * np.minimum(1, (bar - seg) / 0.4)
        for note in chords[i % 4]:
            f = midi(note)
            for det in (-0.12, 0.12):
                ff = f * 2 ** (det / 12)
                out[a:b] += 0.035 * env * (np.sin(2 * np.pi * ff * seg) + 0.25 * np.sin(4 * np.pi * ff * seg))
        fb = midi(bass[i % 4] - 12)
        out[a:b] += 0.09 * env * np.sin(2 * np.pi * fb * seg)
        i += 1
        tb += bar
    # pulsation : grosse caisse douce, charleston discret, petites notes pluck
    nb = int(total / beat) + 1
    arp = [69, 72, 76, 72]
    for k in range(nb):
        tk = k * beat
        a = int(tk * SR)
        if a >= n:
            break
        L = min(int(0.35 * SR), n - a)
        s = np.arange(L) / SR
        kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-s * 30)) * s) * np.exp(-s * 9)
        out[a:a + L] += 0.30 * kick * (1 if k % 2 == 0 else 0.6)
        h = int((tk + beat / 2) * SR)
        if h < n:
            Lh = min(int(0.05 * SR), n - h)
            out[h:h + Lh] += 0.035 * rng.standard_normal(Lh) * np.exp(-np.arange(Lh) / SR * 80)
        ch = chords[(k // 4) % 4]
        note = ch[k % 3] + 12
        Lp = min(int(0.5 * SR), n - a)
        sp = np.arange(Lp) / SR
        out[a:a + Lp] += 0.045 * np.sin(2 * np.pi * midi(note) * sp) * np.exp(-sp * 7)
    # souffles aux changements de scène
    for tt in transitions:
        a = int(max(tt - 0.25, 0) * SR)
        L = min(int(0.5 * SR), n - a)
        if L <= 0:
            continue
        noise = rng.standard_normal(L)
        noise = np.convolve(noise, np.ones(30) / 30, mode="same")
        envw = np.sin(np.linspace(0, np.pi, L)) ** 2
        out[a:a + L] += 0.25 * noise * envw
    # fondu d'entrée et de sortie
    fade = np.ones(n)
    fi, fo = int(0.3 * SR), int(1.5 * SR)
    fade[:fi] = np.linspace(0, 1, fi)
    fade[-fo:] = np.linspace(1, 0, fo)
    out *= fade
    out /= max(1e-9, np.max(np.abs(out))) / 0.8
    return out


def write_wav(path, x):
    data = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    st = np.stack([data, data], axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(st.tobytes())


def main():
    args = sys.argv[1:]
    cover = None
    if "--cover" in args:
        i = args.index("--cover")
        cover = args[i + 1]
        del args[i:i + 2]
    spec_path, out_path = args
    spec = json.load(open(spec_path, encoding="utf-8"))
    logo = Image.open(os.path.join(HERE, "logo-dbr.png")).convert("RGB")
    starts, acc = [], 0.0
    for s in spec["scenes"]:
        starts.append(acc)
        acc += s["duration"]
    total = acc
    tmp = tempfile.mkdtemp()
    wav = os.path.join(tmp, "music.wav")
    m = spec.get("music", {})
    write_wav(wav, synth_music(total, m.get("bpm", 96), m.get("seed", 1), transitions=starts[1:]))
    nframes = int(round(total * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", wav,
           "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "18",
           "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", "-shortest", out_path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(nframes):
        p.stdin.write(render_frame(spec, logo, f / FPS, total, starts).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        sys.exit("ffmpeg a échoué")
    if cover:
        # couverture : la scène d'accroche entièrement affichée
        k = 0
        img = render_frame(spec, logo, starts[k] + spec["scenes"][k]["duration"] - 0.4, total, starts)
        img.save(cover, quality=92)
    print(f"{out_path} : {total:.1f} s, {nframes} images")


if __name__ == "__main__":
    main()
