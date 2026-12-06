#!/usr/bin/env python3
"""Réel « DBR Training, le jeu » : simulation des écrans du jeu (redessinés d'après les captures des stores,
textes du jeu), avec en bas de l'écran, pendant toute la vidéo, « Gratuit sur iPhone et Android » et les badges
officiels App Store et Google Play (demande de Tony, 06/12/2026).

Usage (depuis la racine du dépôt) :
  python3 tools/reel-kpi/jeu.py <spec.json> <sortie.mp4> [--cover cover.jpg] [--voices dossier] [--music signature.mp3]
Scènes de la spec : home, desk, call, debrief, payslip, end (voir exemples/jeu-*.json).
"""
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kpi  # noqa: E402
from kpi import (W, H, FPS, BG, CARD, EDGE, LINE, GOLD, WHITE, GREY, font, ease, fade, wrap, ctext, clamp,  # noqa: E402
                 rrect, fr_int, seg_t)
import qcm  # noqa: E402

GREEN = (74, 222, 128)
PX0, PY0, PX1, PY1 = 150, 300, W - 150, 1420   # écran du téléphone
IX = PX0 + 44                                   # marge intérieure
IW = PX1 - PX0 - 88


def phone(d):
    rrect(d, (PX0 - 14, PY0 - 14, PX1 + 14, PY1 + 14), 64, (30, 30, 36))
    rrect(d, (PX0, PY0, PX1, PY1), 52, BG, outline=EDGE, width=2)


def header(d, title, back=True, right=None):
    x = IX
    if back:
        d.text((x, PY0 + 50), "<", font=font(44), fill=WHITE)
        x += 50
    d.text((x, PY0 + 52), title, font=font(40), fill=WHITE)
    if right:
        f = font(34)
        d.text((PX1 - 44 - d.textlength(right, font=f), PY0 + 56), right, font=f, fill=GOLD)


def para(d, txt, x, y, f, fill, width, lh=None):
    lh = lh or int(f.size * 1.3)
    lines = wrap(d, txt, f, width)
    for i, ln in enumerate(lines):
        d.text((x, y + i * lh), ln, font=f, fill=fill)
    return y + len(lines) * lh


def tap(d, x, y, lt, t0):
    """Doigt qui touche l'écran à t0 : cercle qui se resserre puis s'efface."""
    k = (lt - t0) / 0.5
    if 0 <= k <= 1:
        r = 70 - 40 * k
        d.ellipse((x - r, y - r, x + r, y + r), outline=fade(WHITE, 1 - k), width=8)


def s_home(img, sc, lt, dur):
    d = ImageDraw.Draw(img)
    phone(d)
    a = ease(lt / 0.3)
    d.text((IX, PY0 + 60), "DBR TRAINING", font=font(30), fill=fade(GREY, a))
    d.text((IX, PY0 + 200), "FAITES-VOUS PARTIE DU", font=font(32), fill=fade(WHITE, a))
    p = ease((lt - 0.2) / 0.5)
    fb = font(int(150 + 40 * (1 - p)))
    d.text((IX, PY0 + 250), "top 1 %", font=fb, fill=fade(GOLD, p))
    d.text((IX, PY0 + 440), "des commerciaux ?", font=font(58), fill=fade(WHITE, a))
    para(d, "Prospection, objections, closing : des clients exigeants, un objectif à tenir. Prouvez-le, un mois après l'autre.",
         IX, PY0 + 540, font(32, heavy=False), fade(GREY, a), IW)
    by = PY0 + 900
    t1 = seg_t(sc, 1)
    pulse = 1 + 0.04 * max(0, 1 - abs(lt - t1) / 0.3)
    bw, bh = IW * pulse, 110 * pulse
    cx = (PX0 + PX1) / 2
    rrect(d, (cx - bw / 2, by, cx + bw / 2, by + bh), 16, fade(GOLD, a))
    ctext(d, int(by + bh / 2 - 22), "Relever le défi", font(40), BG)
    tap(d, cx, by + 55, lt, t1)


def s_desk(img, sc, lt, dur):
    d = ImageDraw.Draw(img)
    phone(d)
    header(d, "Mon bureau", back=False, right="Profil")
    a = ease(lt / 0.3)
    y = PY0 + 150
    rrect(d, (IX, y, PX1 - 44, y + 600), 20, fade(CARD, a))
    x = IX + 34
    d.text((x, y + 30), "Commercial junior", font=font(46), fill=fade(GOLD, a))
    d.text((x, y + 90), "Kalyx, start-up de logiciels", font=font(30, heavy=False), fill=fade(GREY, a))
    d.text((x, y + 130), "Jeudi 1er octobre", font=font(30, heavy=False), fill=fade(GREY, a))
    rrect(d, (x, y + 190, x + 170, y + 300), 14, fade(LINE, a))
    d.text((x + 50, y + 200), "22", font=font(56), fill=fade(GOLD, a))
    d.text((x + 18, y + 266), "jours restants", font=font(22, heavy=False), fill=fade(GREY, a))
    d.text((x, y + 330), "OBJECTIF D'OCTOBRE 2026", font=font(28), fill=fade(GOLD, a))
    p = ease((lt - 0.6) / 1.2)
    d.text((x, y + 375), fr_int(28000 * p) + " €", font=font(80), fill=fade(WHITE, a))
    f2 = font(34)
    d.text((PX1 - 78 - d.textlength("0 € signés", font=f2), y + 405), "0 € signés", font=f2, fill=fade(WHITE, a))
    para(d, "Reste 28 000 € à signer. Pipeline ouvert : 22 000 €.", x, y + 490, font(32), fade(WHITE, a), IW - 70)
    b = ease((lt - seg_t(sc, 1)) / 0.4)
    y2 = y + 640
    rrect(d, (IX, y2, PX1 - 44, y2 + 100), 16, fade(LINE, b), outline=fade(EDGE, b), width=2)
    ctext(d, y2 + 28, "Appeler une entreprise", font(38), fade(WHITE, b))
    tap(d, (PX0 + PX1) / 2, y2 + 50, lt, dur - 0.7)


def s_call(img, sc, lt, dur):
    d = ImageDraw.Draw(img)
    phone(d)
    header(d, "Prospection")
    a = ease(lt / 0.3)
    y = PY0 + 140
    cx, cy, r = IX + 70, y + 70, 66
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fade((60, 52, 30), a), outline=fade(GOLD, a), width=5)
    ini = sc["initials"]
    fi = font(54)
    d.text((cx - d.textlength(ini, font=fi) / 2, cy - 36), ini, font=fi, fill=fade(GOLD, a))
    d.text((IX + 170, y + 20), sc["name"], font=font(40), fill=fade(WHITE, a))
    para(d, sc["role"], IX + 170, y + 72, font(28, heavy=False), fade(GREY, a), IW - 170)
    y += 170
    y = para(d, sc["context"], IX, y, font(30, heavy=False), fade(GREY, a), IW) + 20
    b = ease((lt - seg_t(sc, 1)) / 0.3)
    ql = wrap(d, sc["line"], font(38), IW - 60)
    rrect(d, (IX, y, PX1 - 44, y + len(ql) * 50 + 50), 16, fade(LINE, b))
    for i, ln in enumerate(ql):
        d.text((IX + 30, y + 25 + i * 50), ln, font=font(38), fill=fade(WHITE, b))
    y += len(ql) * 50 + 80
    c = ease((lt - seg_t(sc, 2)) / 0.3)
    d.text((IX, y), "Que répondez-vous ?", font=font(32), fill=fade(GOLD, c))
    y += 60
    t_pick = seg_t(sc, sc.get("pick_seg", 3))
    for k, opt in enumerate(sc["options"]):
        e = ease((lt - seg_t(sc, 2) - 0.25 * k) / 0.3)
        if e <= 0:
            continue
        f = font(32)
        ol = wrap(d, opt, f, IW - 60)
        h = len(ol) * 42 + 40
        chosen = k == sc["good"] and lt >= t_pick
        rrect(d, (IX, y, PX1 - 44, y + h), 16, fade(CARD, e), outline=fade(GOLD if chosen else EDGE, e), width=4 if chosen else 2)
        for i, ln in enumerate(ol):
            d.text((IX + 30, y + 20 + i * 42), ln, font=f, fill=fade(WHITE, e))
        if k == sc["good"]:
            tap(d, (PX0 + PX1) / 2, y + h / 2, lt, t_pick)
        y += h + 20


def s_debrief(img, sc, lt, dur):
    d = ImageDraw.Draw(img)
    phone(d)
    header(d, "Débrief")
    a = ease(lt / 0.3)
    cx, cy, r = (PX0 + PX1) / 2, PY0 + 260, 90
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fade((60, 52, 30), a), outline=fade(GREEN, a), width=6)
    fi = font(64)
    d.text((cx - d.textlength(sc["initials"], font=fi) / 2, cy - 42), sc["initials"], font=fi, fill=fade(GOLD, a))
    y = PY0 + 400
    b = ease((lt - 0.3) / 0.35)
    f = font(36, heavy=False)
    body = wrap(d, sc["text"], f, IW - 70)
    h = 120 + len(body) * 48
    rrect(d, (IX, y, PX1 - 44, y + h), 18, fade((20, 40, 28), b), outline=fade(GREEN, b), width=3)
    d.text((IX + 34, y + 30), sc["title"], font=font(48), fill=fade(GREEN, b))
    for i, ln in enumerate(body):
        d.text((IX + 34, y + 100 + i * 48), ln, font=f, fill=fade(WHITE, b))
    y += h + 30
    c = ease((lt - seg_t(sc, 1)) / 0.35)
    rrect(d, (IX, y, PX1 - 44, y + 110), 16, fade(CARD, c))
    para(d, sc["result"], IX + 34, y + 20, font(34), fade(WHITE, c), IW - 70, lh=40)


def s_payslip(img, sc, lt, dur):
    d = ImageDraw.Draw(img)
    phone(d)
    header(d, "Bilan du mois", back=False)
    a = ease(lt / 0.3)
    y = PY0 + 140
    rrect(d, (IX, y, PX1 - 44, y + 330), 20, fade(CARD, a))
    ctext(d, y + 30, "Bilan d'octobre 2026, Kalyx", font(28, heavy=False), fade(GREY, a))
    p = ease((lt - 0.4) / 1.4)
    ctext(d, y + 80, fr_int(35840 * p) + " €", font(96), fade(GOLD, a))
    ctext(d, y + 200, "sur un objectif de 28 000 €", font(30, heavy=False), fade(WHITE, a))
    bw = (PX1 - 44 - 34) - (IX + 34)
    rrect(d, (IX + 34, y + 255, IX + 34 + bw, y + 271), 8, fade(LINE, a))
    rrect(d, (IX + 34, y + 255, IX + 34 + int(bw * min(1, 1.28 * p)), y + 271), 8, fade(GOLD, a))
    y += 370
    rows = [("Fixe, commercial junior", "2 500 €"), ("Variable (objectif atteint à 100 %)", "1 250 €"),
            ("Accélérateur (128 % de l'objectif)", "700 €")]
    t1 = seg_t(sc, 1)
    rrect(d, (IX, y, PX1 - 44, y + 400), 20, fade(CARD, a))
    d.text((IX + 34, y + 30), "Votre paie du mois", font=font(32), fill=fade(GOLD, a))
    for k, (lab, val) in enumerate(rows):
        e = ease((lt - t1 - 0.5 * k) / 0.3)
        yy = y + 100 + k * 70
        d.text((IX + 34, yy), lab, font=font(30, heavy=False), fill=fade(WHITE, e))
        f = font(32)
        d.text((PX1 - 78 - d.textlength(val, font=f), yy), val, font=f, fill=fade(WHITE, e))
    e = ease((lt - t1 - 1.6) / 0.3)
    d.line((IX + 34, y + 320, PX1 - 78, y + 320), fill=fade(EDGE, e), width=2)
    d.text((IX + 34, y + 335), "Total", font=font(36), fill=fade(GOLD, e))
    f = font(40)
    d.text((PX1 - 78 - d.textlength("4 450 €", font=f), y + 332), "4 450 €", font=f, fill=fade(GOLD, e))


def s_endgame(img, sc, lt, dur, ctx):
    d = ImageDraw.Draw(img)
    phone(d)
    a = ease(lt / 0.4)
    ic = ctx["icon"]
    img.paste(Image.blend(Image.new("RGB", ic.size, BG), ic, a), ((W - ic.size[0]) // 2, PY0 + 220))
    ctext(d, PY0 + 560, "DBR Training", font(72), fade(WHITE, a))
    for i, ln in enumerate(wrap(d, sc["line"], font(44), IW)):
        ctext(d, PY0 + 670 + i * 58, ln, font(44), fade(GOLD, ease((lt - 0.5) / 0.4)))


def banner(img, ctx, t):
    """Bandeau permanent : gratuit + badges officiels."""
    d = ImageDraw.Draw(img)
    y = 1490
    ctext(d, y, "GRATUIT sur iPhone et Android", font(52), GOLD)
    b1, b2 = ctx["badges"]
    gap = 40
    x = (W - b1.width - b2.width - gap) // 2
    img.paste(b1, (x, y + 90), b1)
    img.paste(b2, (x + b1.width + gap, y + 90), b2)


SCENES = {"home": s_home, "desk": s_desk, "call": s_call, "debrief": s_debrief, "payslip": s_payslip}


def frame(spec, ctx, t, total):
    img = ctx["bg"].copy()
    for sc in spec["scenes"]:
        if sc["_start"] <= t < sc["_start"] + sc["_dur"] or sc is spec["scenes"][-1] and t >= sc["_start"]:
            lt, dur = t - sc["_start"], sc["_dur"]
            if sc["type"] == "end":
                s_endgame(img, sc, lt, dur, ctx)
            else:
                SCENES[sc["type"]](img, sc, lt, dur)
            if sc is not spec["scenes"][-1] and dur - lt < 0.2:
                img = Image.blend(img, ctx["bg"], clamp(1 - (dur - lt) / 0.2))
            break
    kpi.chrome(img, ctx, spec, t, total)
    banner(img, ctx, t)
    return img


def main():
    args = sys.argv[1:]
    opts = {}
    for flag in ("--cover", "--voices", "--music"):
        if flag in args:
            i = args.index(flag)
            opts[flag] = args[i + 1]
            del args[i:i + 2]
    spec_path, out_path = args
    spec = json.load(open(spec_path, encoding="utf-8"))
    voices = opts.get("--voices") or os.path.join(os.path.dirname(os.path.abspath(out_path)), "voix")
    total, clips = kpi.build(spec, voices)
    logo = Image.open(os.path.join(HERE, "logo-dbr.png")).convert("RGB")
    bh = 120
    badges = []
    for f in ("badge-app-store-fr.png", "badge-google-play-fr.png"):  # badges officiels français (site, /dbr-training)
        b = Image.open(os.path.join(HERE, f)).convert("RGBA")
        badges.append(b.resize((int(b.width * bh / b.height), bh), Image.LANCZOS))
    icon = Image.open(os.path.join(HERE, "icone-dbr-training.png")).convert("RGB").resize((280, 280), Image.LANCZOS)
    ctx = {"bg": kpi.backdrop(), "logo": logo.resize((88, 88), Image.LANCZOS), "badges": badges, "icon": icon}
    tmp = tempfile.mkdtemp()
    wav = os.path.join(tmp, "mix.wav")
    qcm.write_wav(wav, kpi.mixdown(total, clips, opts.get("--music")))
    nframes = int(round(total * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", wav, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "20",
           "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", "-shortest", out_path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(nframes):
        p.stdin.write(frame(spec, ctx, f / FPS, total).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        sys.exit("ffmpeg a échoué")
    if "--cover" in opts:
        sc = spec["scenes"][0]
        frame(spec, ctx, sc["_start"] + sc["_dur"] - 0.4, total).save(opts["--cover"], quality=92)
    print(f"{out_path} : {total:.1f} s, {nframes} images")


if __name__ == "__main__":
    main()
