#!/usr/bin/env python3
"""Construit reels.json et copie couvertures et vidéos pour l'artefact « Réels DBR ».

Usage : python3 tools/reel-motion/catalogue/build.py  (depuis la racine du dépôt)
Lit a-publier/*-reel-*/legendes.md, écrit tools/reel-motion/catalogue/out/ (non commité).
"""
import glob, json, os, re, shutil

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
RAW = "https://raw.githubusercontent.com/elpatron943/dbr-visuel-insta/" + os.environ.get("REEL_BRANCH", "claude/project-thread-rhijjt") + "/"
NETS = ["Instagram", "TikTok", "LinkedIn", "X", "YouTube Shorts"]

os.makedirs(os.path.join(OUT, "media"), exist_ok=True)
reels = []
for d in sorted(glob.glob(os.path.join(ROOT, "a-publier", "*-reel-*"))):
    lg = os.path.join(d, "legendes.md")
    mp4 = glob.glob(os.path.join(d, "reel-*.mp4"))
    cov = glob.glob(os.path.join(d, "cover-*.jpg"))
    if not (os.path.exists(lg) and mp4 and cov):
        continue
    txt = open(lg, encoding="utf-8").read()
    m = re.match(r"#\s*(.+)", txt)
    head = m.group(1).strip() if m else os.path.basename(d)
    title = head if "-qcm-" in d else (head.split(":", 1)[1].strip() if ":" in head else head)
    parts = re.split(r"^##\s+(.+)$", txt, flags=re.M)
    intro = parts[0].split("\n", 1)[1].strip() if "\n" in parts[0] else ""
    caps = {}
    for i in range(1, len(parts), 2):
        name = parts[i].strip()
        if name in NETS:
            caps[name] = parts[i + 1].strip()
    rel = os.path.relpath(d, ROOT)
    date = os.path.basename(d)[:10]
    m4, cv = os.path.basename(mp4[0]), os.path.basename(cov[0])
    key = os.path.basename(d)
    shutil.copy(cov[0], os.path.join(OUT, "media", f"{key}.jpg"))
    shutil.copy(mp4[0], os.path.join(OUT, "media", f"{key}.mp4"))
    reels.append({"date": date, "title": title, "note": intro,
                  "video": RAW + rel + "/" + m4, "cover": RAW + rel + "/" + cv,
                  "thumb": f"media/{key}.jpg", "clip": f"media/{key}.mp4", "key": key,
                  "captions": [{"net": n, "text": caps[n]} for n in NETS if n in caps]})
reels.sort(key=lambda r: (r["date"], "qcm" in r["key"]), reverse=True)
json.dump(reels, open(os.path.join(OUT, "reels.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(reels), "réels")
