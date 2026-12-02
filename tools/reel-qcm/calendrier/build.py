#!/usr/bin/env python3
"""Assemble le calendrier QCM sur 365 jours (3/12/2026 au 2/12/2027).

Sources : registre.json (réels déjà produits), le tableau de décembre de LIGNE-EDITORIALE.md,
puis calendrier/<étape>.txt (« interlocuteur | le client dit | bonne réponse »), pris dans l'ordre.
Écrit calendrier.json et calendrier.md. Contrôle les doublons de situation et de bonne réponse.
"""
import datetime as dt, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STAGES = ["Prospection", "Découverte", "Décideurs", "Proposition", "Négociation", "Closing", "Pilotage"]
FILES = dict(zip(STAGES, ["prospection", "decouverte", "decideurs", "proposition", "negociation", "closing", "pilotage"]))
JOURS = ["lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim."]
START, DAYS = dt.date(2026, 12, 3), 365

fixed = {}
for r in json.load(open(os.path.join(ROOT, "registre.json"), encoding="utf-8")):
    d = dt.date.fromisoformat(r["date"])
    fixed[d] = {"etape": r["etape"], "interlocuteur": r.get("interlocuteur", ""), "situation": r["situation"],
                "bonne_reponse": r["bonne_reponse"], "statut": "produit"}
for line in open(os.path.join(ROOT, "LIGNE-EDITORIALE.md"), encoding="utf-8"):
    m = re.match(r"\| \w+\. (\d+)/12 \| ([^|]+) \| ([^|]+) \| ([^|]+) \|", line)
    if m:
        d = dt.date(2026, 12, int(m.group(1)))
        fixed.setdefault(d, {"etape": m.group(2).strip().replace("Proposition et valeur", "Proposition"),
                             "interlocuteur": "", "situation": m.group(3).strip(),
                             "bonne_reponse": m.group(4).strip(), "statut": "prévu"})
pools = {s: [l.split(" | ") for l in open(os.path.join(HERE, FILES[s] + ".txt"), encoding="utf-8").read().splitlines() if l.strip()]
         for s in STAGES}
cal = []
for i in range(DAYS):
    d = START + dt.timedelta(days=i)
    if d in fixed:
        e = fixed[d]
    else:
        st = STAGES[d.weekday()]
        it, sit, rep = pools[st].pop(0)
        e = {"etape": st, "interlocuteur": it, "situation": sit, "bonne_reponse": rep, "statut": "prévu"}
    cal.append({"date": d.isoformat(), **e})
left = {s: len(p) for s, p in pools.items() if p}
assert not left, f"situations en trop : {left}"

def norm(s):
    return set(w for w in re.findall(r"[a-zàâçéèêëîïôûùüÿœ]+", s.lower()) if len(w) > 3)
warn = 0
seen = {}
for i, a in enumerate(cal):
    key = a["situation"].lower()
    assert key not in seen, f"situation en double : {a['date']} et {seen[key]}"
    seen[key] = a["date"]
    for b in cal[max(0, i - 60):i]:
        for f in ("situation", "bonne_reponse"):
            x, y = norm(a[f]), norm(b[f])
            if x and y and len(x & y) / len(x | y) > 0.5:
                print("proche :", b["date"], a["date"], f, "|", b[f], "|", a[f]); warn += 1
json.dump(cal, open(os.path.join(ROOT, "calendrier.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
MOIS = ["", "janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
out = ["# Calendrier des réels QCM « La question du deal »", "",
       f"{len(cal)} situations différentes, du 3 décembre 2026 au 2 décembre 2027. Une étape de vente par jour de la semaine (voir LIGNE-EDITORIALE.md). Statut : produit (réel déjà fait) ou prévu.", ""]
cur = None
for e in cal:
    d = dt.date.fromisoformat(e["date"])
    if (d.year, d.month) != cur:
        cur = (d.year, d.month)
        out += ["", f"## {MOIS[d.month].capitalize()} {d.year}", "", "| Date | Étape | Interlocuteur | Le client dit | Bonne réponse (idée) | Statut |", "|---|---|---|---|---|---|"]
    out.append(f"| {JOURS[d.weekday()]} {d.day}/{d.month} | {e['etape']} | {e['interlocuteur']} | {e['situation']} | {e['bonne_reponse']} | {e['statut']} |")
open(os.path.join(ROOT, "calendrier.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
from collections import Counter
print(len(cal), "jours,", warn, "alertes,", Counter(e["etape"] for e in cal))
