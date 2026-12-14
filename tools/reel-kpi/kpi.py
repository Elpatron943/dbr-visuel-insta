#!/usr/bin/env python3
"""Réel DBR « Un KPI, un métier » : un métier, son KPI qui décide, la question à poser. 9:16, voix Azure.

Usage :
  python3 tools/reel-kpi/kpi.py spec.json sortie.mp4 [--cover cover.jpg] [--voices dossier] [--music piste.mp3]

Sans --music, pas de musique (choix du fondateur, 05/12/2026 : une vraie musique signature ou rien).
Avec --music, la piste est mise en fond, baissée sous la voix, avec fondu d'entrée et de sortie.
Effets sonores sobres posés sur les animations (tools/sfx, kit earshot), coupés par "sfx": false dans le spec.
Voix Azure Speech comme tools/reel-qcm (AZURE_SPEECH_KEY, AZURE_SPEECH_REGION). Voix gardées dans --voices.
"""
import json
import math
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "reel-qcm"))
import qcm  # noqa: E402  (polices, couleurs, voix Azure)
sys.path.insert(0, os.path.join(HERE, "..", "sfx"))
import sfx  # noqa: E402  (effets sonores du motion design, kit earshot)

W, H, FPS, SR = qcm.W, qcm.H, qcm.FPS, qcm.SR
BG, CARD, LINE, EDGE = qcm.BG, qcm.CARD, qcm.LINE, qcm.EDGE
GOLD, GOLD2, WHITE, GREY, RED = qcm.GOLD, qcm.GOLD2, qcm.WHITE, qcm.GREY, qcm.RED
ORANGE = (245, 158, 66)
GREEN = (74, 222, 128)
M = 80
font, ease, fade, wrap, ctext, clamp = qcm.font, qcm.ease, qcm.fade, qcm.wrap, qcm.ctext, qcm.clamp
PAD_IN, PAD_OUT = 0.3, 0.45


def fr_int(n):
    s = f"{int(round(n)):,}".replace(",", " ")
    return s


def backdrop():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W * 0.5) / W) ** 2 + ((yy - H * 0.32) / H) ** 2)
    glow = np.clip(1 - d * 1.9, 0, 1) ** 2
    base = np.array(BG, np.float32)
    col = base + glow[..., None] * (np.array([40, 33, 14], np.float32))
    return Image.fromarray(col.clip(0, 255).astype(np.uint8))


def rrect(d, box, r, fill, outline=None, width=0):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def chrome(img, ctx, spec, t, total):
    d = ImageDraw.Draw(img)
    d.text((M, 150), spec.get("kicker", "UN KPI, UN MÉTIER"), font=font(34), fill=GOLD)
    f = font(30, heavy=False)
    d.text((M, 198), spec["episode"], font=f, fill=GREY)
    img.paste(ctx["logo"], (W - M - 88, 140))
    # barre de progression
    d.rectangle((0, H - 10, W, H), fill=LINE)
    d.rectangle((0, H - 10, int(W * t / total), H), fill=GOLD)


def words_in(d, lines, y, fnt, color, lt, start=0.0, per=0.07, lh=None):
    lh = lh or int(fnt.size * 1.18)
    k = 0
    for li, ln in enumerate(lines):
        x = (W - d.textlength(ln, font=fnt)) / 2
        for w in ln.split(" "):
            a = ease((lt - start - k * per) / 0.35)
            if a > 0.02:
                d.text((x, y + li * lh + (1 - a) * 18), w, font=fnt, fill=fade(color, a))
            x += d.textlength(w + " ", font=fnt)
            k += 1
    return y + len(lines) * lh


def s_hook(img, sc, lt, dur):
    """Accroche provocatrice : la question, la carte « Ta solution » barrée, la relance."""
    d = ImageDraw.Draw(img)
    multi = len(sc.get("_segs", [])) >= 3
    t1 = sc["_segs"][1] - 0.05 if multi else 1.8
    t2 = sc["_segs"][2] if multi else 3.2
    ft = font(92)
    words_in(d, wrap(d, sc["title"], ft, W - 2 * M), 400, ft, WHITE, lt, start=0.0, per=0.06)
    # carte « Ta solution » qui tombe puis se fait barrer
    a = ease((lt - 0.3) / 0.35)
    top = 760 + (1 - a) * -40
    shake = 10 * math.sin(lt * 60) * clamp(1 - abs(lt - t1 - 0.25) / 0.25) if lt > t1 else 0
    x0, x1 = M + 60 + shake, W - M - 60 + shake
    rrect(d, (x0, top, x1, top + 240), 10, fade(CARD, a), outline=fade(EDGE, a), width=2)
    fc = font(90)
    tw = d.textlength(sc["card"], font=fc)
    d.text(((W - tw) / 2 + shake, top + 62), sc["card"], font=fc, fill=fade(GREY, a))
    s = ease((lt - t1) / 0.3)
    if s > 0:
        cx0, cx1 = (W - tw) / 2 - 30 + shake, (W - tw) / 2 - 30 + (tw + 60) * s + shake
        d.line((cx0, top + 120, cx1, top + 120), fill=RED, width=14)
    p = ease((lt - t1 - 0.15) / 0.25)
    if p > 0:
        fp = font(int(110 + 40 * (1 - p)))
        ctext(d, top + 300, sc["punch"], fp, fade(RED, p))
    q = ease((lt - t2) / 0.35)
    if q > 0:
        ctext(d, top + 500, sc["next"], font(62), fade(GOLD, q))


def s_kpi(img, sc, lt, dur):
    d = ImageDraw.Draw(img)
    a = ease(lt / 0.4)
    top = 520 + (1 - a) * 60
    rrect(d, (M, top, W - M, top + 820), 10, fade(CARD, a), outline=fade(EDGE, a), width=2)
    x0 = M + 60
    # pastille de statut
    st = sc["status"]
    fs = font(34)
    sw = d.textlength(st, font=fs) + 48
    # nom du KPI : la taille baisse tant qu'il touche la pastille
    room = W - M - 60 - sw - 30 - x0
    size = 110
    while size > 80 and d.textlength(sc["name"], font=font(size)) > room:
        size -= 4
    if d.textlength(sc["name"], font=font(size)) <= room:
        d.text((x0, top + 60 + (110 - size) * 0.6), sc["name"], font=font(size), fill=fade(WHITE, a))
    else:  # trop long : deux lignes, la première s'arrête avant la pastille
        size = 64
        while True:
            fn = font(size)
            words, l1 = sc["name"].split(), ""
            while words and d.textlength((l1 + " " + words[0]).strip(), font=fn) <= room:
                l1 = (l1 + " " + words.pop(0)).strip()
            l2 = " ".join(words)
            if size <= 44 or d.textlength(l2, font=fn) <= W - M - 60 - x0:
                break
            size -= 4
        d.text((x0, top + 50), l1, font=fn, fill=fade(WHITE, a))
        d.text((x0, top + 50 + size * 1.12), l2, font=fn, fill=fade(WHITE, a))
    rrect(d, (W - M - 60 - sw, top + 92, W - M - 60, top + 152), 30, fade(ORANGE, a))
    d.text((W - M - 60 - sw + 24, top + 99), st, font=fs, fill=BG)
    for i, ln in enumerate(wrap(d, sc["what"], font(40, heavy=False), W - 2 * M - 120)):
        d.text((x0, top + 210 + i * 52), ln, font=font(40, heavy=False), fill=fade(GREY, a))
    # valeur qui monte
    p = ease((lt - 0.5) / 1.6)
    val = (f"{sc['value'] * p:.{sc['decimals']}f}".replace(".", ",") if sc.get("decimals") else fr_int(sc["value"] * p))
    fv = font(200)
    d.text((x0, top + 300), val, font=fv, fill=fade(GOLD, a))
    d.text((x0 + d.textlength(val, font=fv) + 24, top + 410), sc["unit"], font=font(60), fill=fade(WHITE, a))
    # barre vers l'objectif
    by = top + 590
    rrect(d, (x0, by, W - M - 60, by + 34), 17, fade(LINE, a))
    fw = int((W - M - 60 - x0) * sc["fill"] * p)
    if fw > 34:
        rrect(d, (x0, by, x0 + fw, by + 34), 17, fade(ORANGE, a))
    f2 = font(36, heavy=False)
    d.text((x0, by + 66), sc["target"], font=font(36), fill=fade(WHITE, a))
    d.text((x0, by + 120), sc["alert"], font=f2, fill=fade(GREY, ease((lt - 1.4) / 0.4)))


def s_money(img, sc, lt, dur):
    d = ImageDraw.Draw(img)
    a = ease(lt / 0.4)
    ctext(d, 620, sc["top"], font(80), fade(WHITE, a))
    p = ease((lt - 0.8) / 2.2)
    fa = font(176)
    txt = fr_int(sc["amount"] * p) + sc["suffix"]
    ctext(d, 790, txt, fa, fade(GOLD, ease((lt - 0.6) / 0.3)))
    ctext(d, 1030, sc["label"], font(64), fade(WHITE, ease((lt - 1.2) / 0.4)))
    ctext(d, 1180, sc["note"], font(32, heavy=False), fade(GREY, ease((lt - 1.6) / 0.4)))


def s_ask(img, sc, lt, dur):
    d = ImageDraw.Draw(img)
    a = ease(lt / 0.4)
    ctext(d, 560, sc["title"], font(62), fade(GOLD, a))
    fq = font(76)
    lines = wrap(d, sc["question"], fq, W - 2 * M - 100)
    lh = int(fq.size * 1.2)
    top = 700
    b = ease((lt - 0.3) / 0.4)
    rrect(d, (M, top, W - M, top + len(lines) * lh + 120), 10, fade(CARD, b), outline=fade(GOLD, b), width=3)
    words_in(d, lines, top + 60, fq, WHITE, lt, start=0.5, per=0.09, lh=lh)


def s_grid(img, sc, lt, dur):
    d = ImageDraw.Draw(img)
    segs = [s - sc["_segs"][0] for s in sc["_segs"]]
    ctext(d, 330, sc["title"], font(84), fade(WHITE, ease(lt / 0.35)))
    gw, gh, gap = (W - 2 * M - 30) // 2, 190, 26
    for k, (name, val, rank) in enumerate(sc["tiles"]):
        col, row = k % 2, k // 2
        x0, y0 = M + col * (gw + 30), 480 + row * (gh + gap)
        a = ease((lt - 0.15 - 0.05 * k) / 0.35)
        if a <= 0:
            continue
        tile = Image.new("RGB", (gw, gh), BG)
        td = ImageDraw.Draw(tile)
        shown = rank > 0 and lt >= segs[min(rank - 1, len(segs) - 1)] + (0 if rank == 1 else 0.1)
        hi = rank > 1 and shown and lt - segs[rank - 1] < 0.6
        td.rounded_rectangle((0, 0, gw - 1, gh - 1), 10, fill=CARD, outline=GOLD if hi or (shown and rank > 0) else EDGE, width=3 if hi else 2)
        fn = font(36)
        lines = wrap(td, name, fn, gw - 50)[:2]
        for li, ln in enumerate(lines):
            td.text((26, 22 + li * 42), ln, font=fn, fill=WHITE)
        td.text((26, gh - 78), val, font=font(50), fill=GOLD)
        if not shown:
            tile = tile.filter(ImageFilter.GaussianBlur(16))
            td = ImageDraw.Draw(tile)
            fq = font(80)
            td.text(((gw - td.textlength("?", font=fq)) / 2, (gh - 100) / 2), "?", font=fq, fill=GOLD)
        img.paste(Image.blend(Image.new("RGB", tile.size, BG), tile, a), (x0, y0))
    e = ease((lt - segs[-1] - 1.4) / 0.35)
    if e > 0:
        ctext(d, 480 + 4 * (gh + gap) + 40, sc["hidden"], font(56), fade(GOLD, e))


def seg_t(sc, k):
    segs = sc["_segs"]
    return segs[min(k, len(segs) - 1)] - PAD_IN + 0.3


def stars(d, x, y, n, total=5, size=44, a=1.0):
    for k in range(total):
        cx, cy, r = x + k * (size + 14) + size / 2, y + size / 2, size / 2
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        d.polygon(pts, fill=fade(GOLD if k < n else EDGE, a))


def gauge(d, x, y, n, total=5, size=44, a=1.0):
    """Jauge d'impact : barres de plus en plus hautes, n remplies (or)."""
    bw, gap = size * 0.55, size * 0.3
    for k in range(total):
        h = size * (0.35 + 0.65 * (k + 1) / total)
        x0 = x + k * (bw + gap)
        d.rounded_rectangle((x0, y + size - h, x0 + bw, y + size), max(2, int(bw / 4)), fill=fade(GOLD if k < n else EDGE, a))


def gauge_w(size, total=5):
    return total * size * 0.55 + (total - 1) * size * 0.3


def s_open(img, sc, lt, dur):
    """Accroche générique : titre, carte (barrée ou non), chute en rouge, relance en or, calées sur la voix."""
    d = ImageDraw.Draw(img)
    ft = font(88)
    words_in(d, wrap(d, sc["title"], ft, W - 2 * M), 400, ft, WHITE, lt, start=0.0, per=0.06)
    a = ease((lt - 0.3) / 0.35)
    top = 720
    if sc.get("card") and a > 0:
        fc = font(sc.get("card_size", 84))
        lines = wrap(d, sc["card"], fc, W - 2 * M - 120)
        lh = int(fc.size * 1.2)
        rrect(d, (M, top, W - M, top + len(lines) * lh + 110), 10, fade(CARD, a), outline=fade(sc.get("card_edge") and GOLD or EDGE, a), width=3)
        for i, ln in enumerate(lines):
            ctext(d, top + 55 + i * lh, ln, fc, fade(WHITE, a))
        top += len(lines) * lh + 110
    tp = seg_t(sc, sc.get("punch_seg", 1))
    p = ease((lt - tp) / 0.25)
    if p > 0:
        fp = font(int(96 + 30 * (1 - p)))
        for i, ln in enumerate(wrap(d, sc["punch"], fp, W - 2 * M)):
            ctext(d, top + 60 + i * int(fp.size * 1.15), ln, fp, fade(RED, p))
    if sc.get("next"):
        q = ease((lt - seg_t(sc, sc.get("next_seg", 2))) / 0.35)
        if q > 0:
            ny = top + 330
            if sc.get("punch"):
                fp = font(96)
                ny = max(ny, top + 60 + len(wrap(d, sc["punch"], fp, W - 2 * M)) * int(96 * 1.15) + 50)
            for i, ln in enumerate(wrap(d, sc["next"], font(60), W - 2 * M)):
                ctext(d, ny + i * 72, ln, font(60), fade(GOLD, q))


def s_level(img, sc, lt, dur):
    d = ImageDraw.Draw(img)
    a = ease(lt / 0.3)
    if sc.get("gauge"):
        gauge(d, (W - gauge_w(84)) / 2, 370, sc["stars"], size=84, a=a)
    else:
        stars(d, (W - (5 * 58 + 5 * 14)) / 2 + 20, 380, sc["stars"], size=72 if sc["stars"] else 72, a=a)
    ctext(d, 480, sc["label"], font(56), fade(GOLD, a))
    fq = font(64)
    lines = wrap(d, sc["answer"], fq, W - 2 * M - 100)
    lh = int(fq.size * 1.22)
    top = 620
    b = ease((lt - 0.2) / 0.3)
    rrect(d, (M, top, W - M, top + len(lines) * lh + 110), 10, fade(CARD, b), outline=fade(GOLD if sc["stars"] >= 5 else EDGE, b), width=3)
    words_in(d, lines, top + 55, fq, WHITE, lt, start=sc.get("answer_start", seg_t(sc, 1)), per=0.12 if "answer_start" not in sc else 0.03, lh=lh)
    if sc.get("plus"):  # puces : ce que la réponse apporte, ce qu'il lui manque
        y = top + len(lines) * lh + 150
        for k, (lab, txt, col) in enumerate([("Ce qu'elle apporte", sc["plus"], GREEN), ("Ce qu'il lui manque", sc["minus"], RED)]):
            e = ease((lt - seg_t(sc, 2 + k)) / 0.3)
            if e <= 0:
                break
            d.text((M, y), lab, font=font(40), fill=fade(col, e))
            y += 60
            fb = font(46, heavy=False)
            bl = wrap(d, txt, fb, W - 2 * M - 50)
            d.ellipse((M + 4, y + 20, M + 22, y + 38), fill=fade(col, e))
            for i, ln in enumerate(bl):
                d.text((M + 50, y + i * 60), ln, font=fb, fill=fade(WHITE, e))
            y += len(bl) * 60 + 40
        return
    w = ease((lt - dur + 1.6) / 0.35)
    if w > 0:
        fw = font(44, heavy=False)
        for i, ln in enumerate(wrap(d, sc["why"], fw, W - 2 * M)):
            ctext(d, top + len(lines) * lh + 160 + i * 56, ln, fw, fade(GREY, w))


def s_ladder(img, sc, lt, dur):
    d = ImageDraw.Draw(img)
    ctext(d, 360, sc["title"], font(76), fade(WHITE, ease(lt / 0.35)))
    for k, (n, txt, shown) in enumerate(sc["rows"]):
        a = ease((lt - 0.15 - 0.12 * k) / 0.35)
        if a <= 0:
            continue
        y = 500 + k * 190
        tile = Image.new("RGB", (W - 2 * M, 165), BG)
        td = ImageDraw.Draw(tile)
        td.rounded_rectangle((0, 0, W - 2 * M - 1, 164), 10, fill=CARD, outline=GOLD if shown else EDGE, width=2)
        mark = gauge if sc.get("gauge") else stars
        mark(td, 28, 22, n, size=40 if sc.get("gauge") else 34)
        td.text((28, 78), txt, font=font(38, heavy=False), fill=WHITE)
        if not shown:
            tile = tile.filter(ImageFilter.GaussianBlur(14))
            td = ImageDraw.Draw(tile)
            mark(td, 28, 22, n, size=40 if sc.get("gauge") else 34)
            fq = font(70)
            td.text((W - 2 * M - 110, 40), "?", font=fq, fill=GOLD)
        img.paste(Image.blend(Image.new("RGB", tile.size, BG), tile, a), (M, y))
    e = ease((lt - seg_t(sc, 1)) / 0.35)
    if e > 0:
        for i, ln in enumerate(wrap(d, sc["hidden"], font(54), W - 2 * M)):
            ctext(d, 500 + len(sc["rows"]) * 190 + 30 + i * 66, ln, font(54), fade(GOLD, e))


def s_translate(img, sc, lt, dur):
    d = ImageDraw.Draw(img)
    a = ease(lt / 0.3)
    d.text((M, 360), "IL DIT", font=font(40), fill=fade(GREY, a))
    fq = font(70)
    lines = wrap(d, sc["said"], fq, W - 2 * M - 100)
    lh = int(fq.size * 1.2)
    rrect(d, (M, 420, W - M, 420 + len(lines) * lh + 100), 10, fade(CARD, a), outline=fade(EDGE, a), width=2)
    words_in(d, lines, 470, fq, WHITE, lt, start=0.1, per=0.08, lh=lh)
    y = 420 + len(lines) * lh + 160
    t1 = seg_t(sc, 1)
    b = ease((lt - t1) / 0.3)
    if b > 0:
        d.text((M, y), "IL VEUT DIRE", font=font(40), fill=fade(RED, b))
        fm = font(74)
        ml = wrap(d, sc["meant"], fm, W - 2 * M)
        words_in(d, ml, y + 64, fm, GOLD, lt, start=t1 + 0.1, per=0.08, lh=int(fm.size * 1.2))
        y += 64 + len(ml) * int(fm.size * 1.2) + 70
    t2 = seg_t(sc, 2)
    c = ease((lt - t2) / 0.3)
    if c > 0 and sc.get("reply"):
        d.text((M, y), "TA RÉPONSE", font=font(40), fill=fade(GREY, c))
        fr = font(48, heavy=False)
        for i, ln in enumerate(wrap(d, sc["reply"], fr, W - 2 * M)):
            d.text((M, y + 60 + i * 60), ln, font=fr, fill=fade(WHITE, c))


def s_close(img, sc, lt, dur, ctx):
    d = ImageDraw.Draw(img)
    fw = font(68)
    y = words_in(d, wrap(d, sc["line"], fw, W - 2 * M), 380, fw, WHITE, lt, start=0.0, per=0.06)
    if sc.get("sub"):
        r = ease((lt - seg_t(sc, sc.get("sub_seg", 1))) / 0.3)
        if r > 0:
            for i, ln in enumerate(wrap(d, sc["sub"], font(60), W - 2 * M)):
                ctext(d, y + 30 + i * 74, ln, font(60), fade(GOLD, r))
    b = ease((lt - seg_t(sc, sc.get("site_seg", 1)) - 0.3) / 0.4)
    lb = ctx["logo_big"]
    if b > 0:
        img.paste(Image.blend(Image.new("RGB", lb.size, BG), lb, b), ((W - lb.size[0]) // 2, 900))
        fs = font(64)
        tw = d.textlength(sc["site"], font=fs)
        rrect(d, ((W - tw) / 2 - 44, 1110, (W + tw) / 2 + 44, 1230), 10, fade(GOLD, b))
        ctext(d, 1132, sc["site"], fs, BG)
        ctext(d, 1280, sc["cta"], font(44, heavy=False), fade(GREY, b))


def s_end(img, sc, lt, dur, ctx):
    d = ImageDraw.Draw(img)
    a = ease(lt / 0.4)
    fw = font(64)
    y = words_in(d, wrap(d, sc["warn"], fw, W - 2 * M), 330, fw, WHITE, lt, start=0.0, per=0.06)
    r = ease((lt - 2.9) / 0.3)
    if r > 0:
        ctext(d, y + 20, sc["warn2"], font(84), fade(RED, r))
    b = ease((lt - 4.2) / 0.4)
    lb = ctx["logo_big"]
    if b > 0:
        img.paste(Image.blend(Image.new("RGB", lb.size, BG), lb, b), ((W - lb.size[0]) // 2, 760))
    fl = font(56)
    yy = 980
    for ln in wrap(d, sc["line"], fl, W - 2 * M):
        if b > 0:
            ctext(d, yy, ln, fl, fade(GOLD, b))
        yy += 70
    c = ease((lt - 4.6) / 0.4)
    fs = font(64)
    tw = d.textlength(sc["site"], font=fs)
    yb = yy + 40
    if c > 0:
        rrect(d, ((W - tw) / 2 - 44, yb, (W + tw) / 2 + 44, yb + 120), 10, fade(GOLD, c))
        ctext(d, yb + 22, sc["site"], fs, BG)
    e = ease((lt - 5.0) / 0.4)
    if e > 0:
        ctext(d, yb + 170, sc["cta"], font(44, heavy=False), fade(GREY, e))


def tighten(x, keep=0.3):
    """Raccourcit les silences entre phrases (Azure laisse près d'une seconde) pour garder du rythme."""
    env = np.convolve(np.abs(x), np.ones(441) / 441, mode="same")
    quiet = env < 0.004
    out, i, n, k = [], 0, len(x), int(keep * SR)
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            out.append(x[i:i + min(j - i, k)])
            i = j
        else:
            j = i
            while j < n and not quiet[j]:
                j += 1
            out.append(x[i:j])
            i = j
    return np.concatenate(out)


def build(spec, voices_dir):
    os.makedirs(voices_dir, exist_ok=True)
    t, clips = 0.0, []
    for i, sc in enumerate(spec["scenes"]):
        says = sc["say"] if isinstance(sc["say"], list) else [sc["say"]]
        parts, segs, pos = [], [], 0.0
        for j, txt in enumerate(says):
            voice = spec["voice"]
            if isinstance(txt, dict):
                voice, txt = spec.get("voices", {}).get(txt["who"], spec["voice"]), txt["text"]
            p = os.path.join(voices_dir, f"{i:02d}.wav" if len(says) == 1 else f"{i:02d}-{j}.wav")
            key = f"{voice}|{spec.get('rate', '0%')}|{txt}"
            kp = p[:-4] + ".txt"
            if not os.path.exists(p) or (os.path.exists(kp) and open(kp, encoding="utf-8").read() != key):
                qcm.tts(txt, voice, p, spec.get("rate", "0%"))
            open(kp, "w", encoding="utf-8").write(key)
            seg = tighten(qcm.read_wav(p))
            segs.append(PAD_IN + pos)
            parts += [seg, np.zeros(int(0.28 * SR))]
            pos += len(seg) / SR + 0.28
        x = np.concatenate(parts[:-1])
        sc["_segs"] = segs
        vd = len(x) / SR
        sc["_start"], sc["_dur"] = t, PAD_IN + vd + (PAD_OUT if i < len(spec["scenes"]) - 1 else 1.6)
        clips.append((t + PAD_IN, x))
        t += sc["_dur"]
    return t, clips


def load_music(path, n):
    tmp = tempfile.mktemp(suffix=".raw")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f64le", tmp], check=True)
    x = np.fromfile(tmp, dtype=np.float64)
    if len(x) < n:
        x = np.tile(x, n // max(len(x), 1) + 1)
    return x[:n]


def sfx_cues(spec):
    """Repères des effets sonores, calés sur les animations de chaque scène (voir s_hook, s_kpi...)."""
    scenes = spec["scenes"]
    cues = sfx.transitions(scenes)
    for sc in scenes:
        s0, typ = sc["_start"], sc["type"]
        segs = [x - PAD_IN for x in sc.get("_segs", [0.0])]
        if typ == "hook":
            multi = len(sc.get("_segs", [])) >= 3
            t1 = sc["_segs"][1] - 0.05 if multi else 1.8
            t2 = sc["_segs"][2] if multi else 3.2
            cues += [(s0 + 0.3, "appear"), (s0 + t1, "impact"), (s0 + t2, "pop", 0.8)]
        elif typ == "kpi":
            cues.append((s0 + 0.05, "appear"))
            t = 0.5
            while t < 2.0:  # compteur qui monte : tics de plus en plus espacés, très bas
                cues.append((s0 + t, "tock", 0.5 + 0.5 * (t - 0.5) / 1.5))
                t += 0.11 + 0.12 * (t - 0.5) / 1.5
            cues.append((s0 + 2.1, "tick", 0.9))
        elif typ == "money":
            cues.append((s0 + 0.6, "pop"))
        elif typ == "ask":
            cues.append((s0 + 0.3, "appear"))
        elif typ == "grid":
            g0 = sc["_segs"][0]
            for k, st in enumerate(sc["_segs"][1:]):
                cues.append((s0 + st - g0 + 0.1, "pop", 0.9))
            cues.append((s0 + sc["_segs"][-1] - g0 + 1.4, "blur", 0.8))
        elif typ == "end":
            cues += [(s0 + 2.9, "impact", 0.7), (s0 + 4.2, "success")]
        elif typ == "close":
            cues.append((s0 + seg_t(sc, sc.get("site_seg", 1)) + 0.3, "success"))
        elif typ in ("open", "level", "ladder", "translate"):
            cues.append((s0 + 0.1, "pop", 0.7))
            for st in segs[1:]:
                cues.append((s0 + PAD_IN + st, "tock", 0.8))
    return cues


def mixdown(total, clips, music, spec=None):
    n = int(total * SR)
    vox = np.zeros(n)
    for st, sig in clips:
        a = int(st * SR)
        b = min(n, a + len(sig))
        vox[a:b] += sig[:b - a]
    out = vox.copy()
    if spec is not None and spec.get("sfx", True):
        out += sfx.render(sfx_cues(spec), n, SR, ref=np.max(np.abs(vox)))
    if music:
        mus = load_music(music, n)
        mus = mus / max(1e-9, np.sqrt(np.mean(mus ** 2))) * 0.05
        env = np.convolve(np.abs(vox), np.ones(int(0.3 * SR)) / (0.3 * SR), mode="same")
        duck = 1 - 0.5 * np.clip(env / 0.02, 0, 1)
        fi, fo = int(0.8 * SR), int(1.5 * SR)
        mus[:fi] *= np.linspace(0, 1, fi)
        mus[-fo:] *= np.linspace(1, 0, fo)
        out += mus * duck
    return out / max(1e-9, np.max(np.abs(out))) * 0.9


def frame(spec, ctx, t, total):
    img = ctx["bg"].copy()
    for sc in spec["scenes"]:
        if sc["_start"] <= t < sc["_start"] + sc["_dur"] or sc is spec["scenes"][-1] and t >= sc["_start"]:
            lt, dur = t - sc["_start"], sc["_dur"]
            fn = {"hook": s_hook, "kpi": s_kpi, "money": s_money, "ask": s_ask, "grid": s_grid, "open": s_open, "level": s_level, "ladder": s_ladder, "translate": s_translate}.get(sc["type"])
            if sc["type"] == "close":
                s_close(img, sc, lt, dur, ctx)
            elif fn:
                fn(img, sc, lt, dur)
            else:
                s_end(img, sc, lt, dur, ctx)
            # fondu de sortie vers le fond
            if sc is not spec["scenes"][-1] and dur - lt < 0.25:
                img = Image.blend(img, ctx["bg"], clamp(1 - (dur - lt) / 0.25))
            break
    chrome(img, ctx, spec, t, total)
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
    total, clips = build(spec, voices)
    logo = Image.open(os.path.join(HERE, "logo-dbr.png")).convert("RGB")
    ctx = {"bg": backdrop(), "logo": logo.resize((88, 88), Image.LANCZOS), "logo_big": logo.resize((170, 170), Image.LANCZOS)}
    tmp = tempfile.mkdtemp()
    wav = os.path.join(tmp, "mix.wav")
    qcm.write_wav(wav, mixdown(total, clips, opts.get("--music"), spec))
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
