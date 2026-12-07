#!/usr/bin/env python3
"""Réel quotidien « L'objection en 5 niveaux » : niveaux 1 et 2 visibles, 3 à 5 floutés vers la page du site.

Usage (depuis la racine du dépôt) :
  python3 tools/reel-kpi/objection.py <date AAAA-MM-JJ> <ecrit.json>

<ecrit.json> contient ce que la session écrit chaque jour (tutoiement, style DBR) :
  {"why1": "pourquoi la réponse 1 étoile, en une phrase, tutoiement",
   "why2": "pourquoi la réponse 2 étoiles, en une phrase, tutoiement",
   "short": ["niveau 1 en 45 caractères au plus", "niveau 2 en 45 caractères au plus"],
   "plus2": "ce que la réponse 2 apporte, une phrase courte, tutoiement (Tony 07/12)",
   "manque2": "ce qu'il manque encore à la réponse 2, une phrase courte, qui annonce les niveaux du dessus"}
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


def low1(t):
    return t[0].lower() + t[1:]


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
    return f"""# Les réponses qui font basculer : « {o} »

Page des réponses : {url}

## Instagram
{h}

Elle a un impact faible sur sa décision : {low(w["why1"])} La suivante change déjà sa trajectoire : {low(w["why2"])}

Les trois réponses qui font vraiment basculer sa décision, celles des commerciaux les plus avancés, sont sur daily-business-review.com, lien en bio.

Et toi, ta réponse change-t-elle sa décision ? Dis-le en commentaire.

#vente #venteb2b {tags} #objection #commercial #sales #businessdeveloper

## TikTok
{h} Les plus avancés répondent autrement. Leurs trois réponses sont sous le lien en bio.
#vente {tags} #commercial #sales

## LinkedIn
{h}
Chaque réponse change un peu plus la trajectoire de sa décision.

Impact faible : {clean(lv[0]["say"])} {w["why1"]}
Sa décision commence à bouger : {clean(lv[1]["say"])} {w["why2"]}

Les trois réponses qui la font basculer, celles des commerciaux les plus avancés : {url}

## X
{h} Les plus avancés répondent autrement : {url}

## YouTube Shorts
Titre : « {o_q} » : tu réponds encore comme ça ? #shorts
Description : L'objection {ph} : deux réponses, de plus en plus d'impact sur la décision. Les trois des plus avancés : {url}
#shorts #vente #objection {tags.split()[0]}

Accroche : question qui pique (réponse faible puis objection), cadrage impact sur la décision, voulu par Tony le 06/12/2026
"""


def main():
    date, written = sys.argv[1], sys.argv[2]
    cal = json.load(open(os.path.join(HERE, "objections", "calendrier.json"), encoding="utf-8"))
    slug = next(c["slug"] for c in cal if c["date"] == date)
    obj = next(o for o in json.load(open(os.path.join(HERE, "objections", "objections.json"), encoding="utf-8")) if o["slug"] == slug)
    w = json.load(open(written, encoding="utf-8"))
    lv = obj["levels"]
    V = {"commercial": "fr-FR-Soleil:MAI-Voice-2-Flash", "client": "fr-FR-HenriNeural"}
    n = sum(1 for c in cal if c["date"] <= date)
    o_bare = clean(obj["objection"]).rstrip(".")
    hidden_txt = [spoken(lv[k]["say"])[:44] for k in range(5)]
    spec = {
        "slug": slug, "kicker": "LES RÉPONSES QUI FONT BASCULER", "episode": f"Épisode {n}",
        "voice": "fr-FR-Soleil:MAI-Voice-2-Flash", "voices": V, "rate": "+4%",
        "scenes": [
            {"type": "open", "title": "Tu réponds encore :", "card": clean(lv[0]["say"]), "card_size": 66,
             "punch": "quand ton client te dit « " + o_bare + " » ?", "next": "Les plus avancés répondent autrement.",
             "punch_seg": 1, "next_seg": 2,
             "say": ["Tu réponds encore :", {"who": "commercial", "text": spoken(lv[0]["say"])},
                     "Les plus avancés répondent autrement."]},
            {"type": "level", "gauge": True, "stars": 1, "label": "Impact faible", "answer": clean(lv[0]["say"]),
             "why": w["why1"], "answer_start": 0.2,
             "say": ["Impact faible.", w["why1"]]},
            {"type": "level", "gauge": True, "stars": 2, "label": "Sa décision commence à bouger",
             "answer": clean(lv[1]["say"]), "why": w["why2"],
             "plus": w.get("plus2"), "minus": w.get("manque2"),
             "say": ["Celle-ci change déjà sa trajectoire.", {"who": "commercial", "text": spoken(lv[1]["say"])}]
                    + (["Ce qu'elle t'apporte : " + low1(w["plus2"]), "Ce qu'il lui manque : " + low1(w["manque2"])] if w.get("plus2") else [])},
            {"type": "ladder", "gauge": True, "title": "De plus en plus d'impact",
             "hidden": "Les 3 réponses des plus avancés : sous le lien",
             "rows": [[1, w["short"][0], True], [2, w["short"][1], True], [3, hidden_txt[2], False],
                      [4, hidden_txt[3], False], [5, hidden_txt[4], False]],
             "say": ["Les trois qui font basculer sa décision,",
                     "celles des plus avancés, sont sous ce lien."]},
            {"type": "close", "line": "Et toi, ta réponse change-t-elle sa décision ?", "sub": "Dis-le en commentaire",
             "sub_seg": 1, "site_seg": 1, "site": "daily-business-review.com", "cta": "Lien en bio",
             "say": ["Et toi, ta réponse change-t-elle sa décision ?", "Dis-le en commentaire."]},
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
