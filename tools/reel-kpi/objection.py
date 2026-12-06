#!/usr/bin/env python3
"""Réel quotidien « L'objection en 5 niveaux » : niveaux 1 et 2 visibles, 3 à 5 floutés vers la page du site.

Usage (depuis la racine du dépôt) :
  python3 tools/reel-kpi/objection.py <date AAAA-MM-JJ> <ecrit.json>

<ecrit.json> contient ce que la session écrit chaque jour (tutoiement, style DBR) :
  {"why1": "pourquoi la réponse 1 étoile, en une phrase, tutoiement",
   "why2": "pourquoi la réponse 2 étoiles, en une phrase, tutoiement",
   "short": ["niveau 1 en 45 caractères au plus", "niveau 2 en 45 caractères au plus"]}
Accroche fixe voulue par Tony (06/12/2026) : « Tu réponds encore <réponse 1 étoile> quand ton client te dit <objection> ? »
Écrit aussi legendes.md (5 réseaux) et ajoute la ligne du jour à objections/registre.json.
L'objection et ses cinq réponses viennent de objections/objections.json (copie de src/data/objectionLevels.ts du
site, base Skills de l'app). Le slug du jour vient de objections/calendrier.json. Musique : tools/reel-kpi/signature.mp3
si le fichier existe, sinon aucune.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


def clean(s):
    return s.replace("’", "'").strip()


def spoken(s):
    return re.sub(r"[«»]", "", clean(s)).replace("  ", " ").strip()


PHASES = {"cold-call": "du cold call", "decouverte": "de la découverte", "qualification": "de la qualification",
          "demonstration": "de la démo", "negociation": "de la négociation", "decision": "de la décision",
          "closing": "du closing"}
TAGS = {"cold-call": "#coldcall #prospection", "decouverte": "#decouverte #questionnement",
        "qualification": "#qualification #decideur", "demonstration": "#demo #avantvente",
        "negociation": "#negociation #prix", "decision": "#closing #decision", "closing": "#closing #decision"}


def hook(obj):
    """Accroche voulue par Tony (06/12/2026) : la réponse 1 étoile, puis l'objection."""
    l1 = clean(obj["levels"][0]["say"])
    return f"Tu réponds encore {l1} quand ton client te dit « {clean(obj['objection']).rstrip('.')} » ?"


def legendes(obj, w):
    o = clean(obj["objection"])
    o_q = o.rstrip(".")
    lv = obj["levels"]
    url = f"https://daily-business-review.com/punchlines/{obj['slug']}/#niveaux"
    ph = PHASES.get(obj.get("phase"), "de la vente")
    tags = TAGS.get(obj.get("phase"), "#vente")
    low = lambda t: t[0].lower() + t[1:]
    h = hook(obj)
    return f"""# L'objection en 5 niveaux : « {o} »

Page des 5 niveaux : {url}

## Instagram
{h}

Ça, c'est le niveau 1 sur 5 : {low(w["why1"])} Au niveau 2, {low(w["why2"])}

Il y a encore trois niveaux au-dessus. Ils sont sur daily-business-review.com, lien en bio.

Et toi, ta réponse vaut combien d'étoiles ? Dis-le en commentaire.

#vente #venteb2b {tags} #objection #commercial #sales #businessdeveloper

## TikTok
{h} Il y a 4 niveaux au-dessus. Les niveaux 3, 4 et 5 sont sous le lien en bio.
#vente {tags} #commercial #sales

## LinkedIn
{h}
Ça, c'est le niveau 1 sur 5.

1 étoile : {clean(lv[0]["say"])} {w["why1"]}
2 étoiles : {clean(lv[1]["say"])} {w["why2"]}

Les niveaux 3, 4 et 5 : {url}

## X
{h} Il y a 4 niveaux au-dessus : {url}

## YouTube Shorts
Titre : « {o_q} » : tu réponds encore au niveau 1 ? #shorts
Description : L'objection {ph}, niveaux 1 et 2 sur 5. Les niveaux 3, 4 et 5 : {url}
#shorts #vente #objection {tags.split()[0]}

Accroche : question qui pique (réponse 1 étoile puis objection), voulue par Tony le 06/12/2026
"""


def main():
    date, written = sys.argv[1], sys.argv[2]
    cal = json.load(open(os.path.join(HERE, "objections", "calendrier.json"), encoding="utf-8"))
    slug = next(c["slug"] for c in cal if c["date"] == date)
    obj = next(o for o in json.load(open(os.path.join(HERE, "objections", "objections.json"), encoding="utf-8")) if o["slug"] == slug)
    w = json.load(open(written, encoding="utf-8"))
    lv = obj["levels"]
    V = {"commercial": "fr-CH-ArianeNeural", "client": "fr-FR-HenriNeural"}
    n = sum(1 for c in cal if c["date"] <= date)
    o_bare = clean(obj["objection"]).rstrip(".")
    hidden_txt = [spoken(lv[k]["say"])[:44] for k in range(5)]
    spec = {
        "slug": slug, "kicker": "L'OBJECTION EN 5 NIVEAUX", "episode": f"Épisode {n}",
        "voice": "fr-FR-DeniseNeural", "voices": V, "rate": "+4%",
        "scenes": [
            {"type": "open", "title": "Tu réponds encore :", "card": clean(lv[0]["say"]), "card_size": 66,
             "punch": "quand ton client te dit « " + o_bare + " » ?", "next": "Il y a 4 niveaux au-dessus.",
             "punch_seg": 2, "next_seg": 4,
             "say": ["Tu réponds encore :", {"who": "commercial", "text": spoken(lv[0]["say"])},
                     "quand ton client te dit :", {"who": "client", "text": spoken(obj["objection"])},
                     "Il y a quatre niveaux au-dessus."]},
            {"type": "level", "stars": 1, "label": "1 étoile", "answer": clean(lv[0]["say"]), "why": w["why1"], "answer_start": 0.2,
             "say": ["Ça, c'est le niveau un.", w["why1"]]},
            {"type": "level", "stars": 2, "label": "2 étoiles", "answer": clean(lv[1]["say"]), "why": w["why2"],
             "say": ["Deux étoiles.", {"who": "commercial", "text": spoken(lv[1]["say"])}]},
            {"type": "ladder", "title": "Les 5 niveaux", "hidden": "Niveaux 3, 4 et 5 : sous le lien",
             "rows": [[1, w["short"][0], True], [2, w["short"][1], True], [3, hidden_txt[2], False],
                      [4, hidden_txt[3], False], [5, hidden_txt[4], False]],
             "say": ["Et les niveaux trois, quatre et cinq ?", "Ils sont sous ce lien, avec toutes les autres objections."]},
            {"type": "close", "line": "Et toi, ta réponse vaut combien d'étoiles ?", "sub": "Dis-le en commentaire",
             "sub_seg": 1, "site_seg": 1, "site": "daily-business-review.com", "cta": "Lien en bio",
             "say": ["Et toi, ta réponse vaut combien d'étoiles ?", "Dis-le en commentaire."]},
        ],
    }
    folder = os.path.join(ROOT, "a-publier", f"{date}-objection-{slug}")
    os.makedirs(folder, exist_ok=True)
    spec_path = os.path.join(HERE, "exemples", f"{date}-objection-{slug}.json")
    json.dump(spec, open(spec_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    cmd = [sys.executable, os.path.join(HERE, "kpi.py"), spec_path, os.path.join(folder, f"reel-{date}-objection-{slug}.mp4"),
           "--cover", os.path.join(folder, f"cover-{date}-objection-{slug}.jpg"),
           "--voices", os.path.join(HERE, "voix", f"{date}-objection-{slug}")]
    music = os.path.join(HERE, "signature.mp3")
    if os.path.exists(music):
        cmd += ["--music", music]
    subprocess.run(cmd, check=True)
    open(os.path.join(folder, "legendes.md"), "w", encoding="utf-8").write(legendes(obj, w))
    reg_p = os.path.join(HERE, "objections", "registre.json")
    reg = [r for r in json.load(open(reg_p, encoding="utf-8")) if r["date"] != date]
    reg.append({"date": date, "slug": slug, "accroche": hook(obj), "structure": "question qui pique",
                "dossier": f"a-publier/{date}-objection-{slug}"})
    json.dump(sorted(reg, key=lambda r: r["date"]), open(reg_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(folder)
    print(f"https://daily-business-review.com/punchlines/{slug}/#niveaux")


if __name__ == "__main__":
    main()
