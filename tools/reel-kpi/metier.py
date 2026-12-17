#!/usr/bin/env python3
"""Réel « Un KPI, un métier » : rend l'épisode d'un métier à partir de son tableau de bord (metiers/dash/<slug>.json,
copie des visuels des articles KPI du blog) et d'un petit fichier écrit chaque jour.

Usage (depuis la racine du dépôt) :
  python3 tools/reel-kpi/metier.py <date AAAA-MM-JJ> <ecrit.json>

<ecrit.json> (tutoiement, style DBR, texte lu sans sigle sauf CRM, DAF, DSI, nombres en lettres) :
  {"slug": "kpi-daf",                      article du blog et tableau de bord
   "episode": 1,                           numéro dans la série
   "metier": "DAF",                        nom court affiché (« Tu veux signer avec un DAF ? »)
   "metier_say": "un DAF",                 tel que dit par la voix (avec l'article)
   "kpi": 2,                               index de la tuile principale dans le tableau de bord
   "kpi_name": "DSO", "kpi_what": "Délai moyen d'encaissement client",   affichés (optionnels)
   "kpi_say": "Son délai d'encaissement client : cinquante-huit jours, pour un objectif de cinquante.",
   "money": {"top": "8 jours de trop", "amount": 880000, "suffix": " €", "label": "de trésorerie bloquée",
             "note": "Exemple fictif : PME de 40 M€ de chiffre d'affaires", "say": "..."},   optionnel
   "question": "« Combien de jours mon projet vous fait-il gagner ? »",
   "question_say": "La question à lui poser : combien de jours mon projet vous fait-il gagner ?",
   "reveal": [6, 1],                       deux autres tuiles dévoilées dans le tableau
   "reveal_say": ["Le délai de clôture de ses comptes.", "Le cash qu'il génère après investissements."],
   "tile_short": {"Fiabilité de la paie": "98,4 %"}}   optionnel : valeur affichée dans la grille si elle déborde
Les autres tuiles restent floutées (« Les N autres sont sous le lien »). Musique : tools/reel-kpi/signature.mp3 si présent.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
NUM = ["zéro", "un", "deux", "trois", "quatre", "cinq", "six", "sept", "huit", "neuf", "dix"]


def main():
    date, written = sys.argv[1], sys.argv[2]
    w = json.load(open(written, encoding="utf-8"))
    plan = json.load(open(os.path.join(HERE, "metiers", "planning.json"), encoding="utf-8"))
    ep = next(i for i, x in enumerate(plan) if x["date"] == date)
    pe = plan[ep]
    w.setdefault("slug", pe["article"])
    w.setdefault("episode", ep + 1)
    w.setdefault("question", "« " + pe["question_5_etoiles"].replace("\u2019", "'") + " »")
    dash = json.load(open(os.path.join(HERE, "metiers", "dash", w["slug"] + ".json"), encoding="utf-8"))
    tiles = dash["tiles"]
    names = [x[0] for x in tiles]
    if "kpi" not in w:
        w["kpi"] = names.index(pe["kpi"]["nom"])
    w["reveal"] = [names.index(r) if isinstance(r, str) else r for r in w["reveal"]]
    t = tiles[w["kpi"]]
    val, unit = (t[1].split("|") + [""])[:2]
    try:
        num = float(val.replace(",", ".").replace(" ", "").replace(" ", ""))
    except ValueError:
        num = 0
    status = {"alert": "En alerte", "watch": "À surveiller", "ok": "Dans l'objectif"}.get(t[5], "À surveiller")
    order = [w["kpi"]] + list(w["reveal"]) + [i for i in range(len(tiles)) if i not in [w["kpi"]] + list(w["reveal"])]
    grid = []
    for rank, i in enumerate(order):
        v, u = (tiles[i][1].split("|") + [""])[:2]
        shown = w.get("tile_short", {}).get(tiles[i][0], f"{v} {u}".strip())   # valeur raccourcie si elle déborde de la tuile
        grid.append([w.get("kpi_name") if i == w["kpi"] and w.get("kpi_name") else tiles[i][0], shown, rank + 1 if rank < 3 else 0])
    rest = len(tiles) - 3
    scenes = [
        {"type": "hook", "title": f"Tu veux signer avec un {w['metier']} ?", "card": "Ta solution", "punch": "Il s'en fout.",
         "next": "Voici ce qui l'intéresse",
         "say": [f"Tu veux signer avec {w['metier_say']} ?", "Il se fout de ta solution.", "Voici ce qui l'intéresse."]},
        {"type": "kpi", "name": w.get("kpi_name", t[0]), "what": w.get("kpi_what", t[7]),
         "value": num, "decimals": len(val.split(",")[1]) if "," in val else 0, "unit": unit, "target": t[2], "alert": t[3],
         "fill": max(0.05, min(1.0, t[6] / 100)), "status": status, "say": w["kpi_say"]},
    ]
    if w.get("money"):
        scenes.append(dict({"type": "money"}, **w["money"]))
    scenes += [
        {"type": "ask", "title": "La question à lui poser", "question": w["question"], "say": w["question_say"]},
        {"type": "grid", "title": f"Ses {len(tiles)} KPI", "tiles": grid, "hidden": f"Les {rest} autres sont sous le lien",
         "say": [f"Il en suit {NUM[len(tiles) - 1] if len(tiles) - 1 <= 10 else len(tiles) - 1} autres."] + list(w["reveal_say"])},
        {"type": "end", "warn": "Ta solution ne touche aucun de ses KPI ?", "warn2": "Aucune sensibilité.",
         "line": "Ses priorités 2027 et ses KPI", "site": "daily-business-review.com", "cta": "Lien en bio",
         "say": "Si ta solution ne touche aucun de ses indicateurs, il n'aura aucune sensibilité. Ses priorités 2027 sont sous ce lien."},
    ]
    spec = {"slug": w["slug"], "kicker": "UN KPI, UN MÉTIER", "episode": f"Métier {w['episode']}/72",
            "voice": "fr-FR-Soleil:MAI-Voice-2-Flash", "rate": "+12%", "scenes": scenes}
    name = w["slug"].replace("kpi-", "")
    folder = os.path.join(ROOT, "a-publier", f"{date}-kpi-metier-{name}")
    os.makedirs(folder, exist_ok=True)
    spec_path = os.path.join(HERE, "exemples", f"{date}-kpi-metier-{name}.json")
    json.dump(spec, open(spec_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    cmd = [sys.executable, os.path.join(HERE, "kpi.py"), spec_path, os.path.join(folder, f"reel-{date}-kpi-metier-{name}.mp4"),
           "--cover", os.path.join(folder, f"cover-{date}-kpi-metier-{name}.jpg"),
           "--voices", os.path.join(HERE, "voix", f"{date}-kpi-metier-{name}")]
    if os.path.exists(os.path.join(HERE, "signature.mp3")):
        cmd += ["--music", os.path.join(HERE, "signature.mp3")]
    subprocess.run(cmd, check=True)
    url = pe["lien_article"]
    kv = f"{val} {unit}".strip()
    q = w["question"]
    m = w["metier_say"]
    leg = f"""# Un KPI, un métier : {pe['metier']} (épisode {w['episode']})

Article : {url}

## Instagram
Tu veux signer avec {m} ? Il se fout de ta solution. Voici ce qui l'intéresse.

Son KPI du moment : {w.get('kpi_name', t[0])}, à {kv} ({t[2].lower()}). La question à lui poser en rendez-vous : {q}

Si ta solution ne touche aucun de ses KPI, il n'aura aucune sensibilité. Ses {len(tiles)} KPI et ses priorités 2027 : daily-business-review.com, lien en bio.

Valeurs d'exemple fictives.

#vente #venteb2b #KPI #prospection #commercial #sales #businessdeveloper

## TikTok
Tu veux signer avec {m} ? Il se fout de ta solution. Voici ce qui l'intéresse. Ses {len(tiles)} KPI : lien en bio.
#vente #venteb2b #KPI #commercial #sales

## LinkedIn
Tu veux signer avec {m} ? Il se fout de ta solution.
Voici ce qui l'intéresse vraiment.

Son KPI du moment : {w.get('kpi_name', t[0])}, à {kv} ({t[2].lower()}, exemple fictif).
La question à lui poser : {q}

Si ta solution ne touche aucun de ses KPI, il n'aura aucune sensibilité. Ses {len(tiles)} KPI et ses priorités 2027 :
{url}

## X
Tu veux signer avec {m} ? Il se fout de ta solution. Lui, il regarde son {w.get('kpi_name', t[0]).lower()}. Ses {len(tiles)} KPI : {url}

## YouTube Shorts
Titre : Tu veux signer avec {m} ? Voici ce qui l'intéresse #shorts
Description : Son KPI du moment et la question à lui poser en rendez-vous. Ses {len(tiles)} KPI et ses priorités 2027 : {url}
#shorts #vente #KPI #commercial
"""
    open(os.path.join(folder, "legendes.md"), "w", encoding="utf-8").write(leg)
    print(folder)
    print(f"https://daily-business-review.com/blog/{w['slug']}")


if __name__ == "__main__":
    main()
