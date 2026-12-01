# Réel sans personnage (motion design)

`python3 tools/reel-motion/reel.py spec.json reel.mp4 --cover cover.jpg`

- Vidéo 1080 x 1920, 30 images/s, typographie Manrope animée mot par mot, charte DBR (fond #0A0A0D, or #F5C542), barre de progression or.
- Scènes du `spec.json` : `hook` (accroche, mots en or via `gold`), `quote` (`tone` : `wrong` barre la phrase en rouge, `right` trait or ; `note` en gris), `list` (titre et 2 à 4 cartes numérotées), `statement`, `end` (question finale et bouton `cta`). Chaque scène a une `duration` en secondes. Viser 20 à 30 s au total.
- Bande son générée par numpy (nappe la mineur, fa, do, sol, pulsation douce, souffles aux transitions), normalisée à -16 LUFS. Aucune piste tierce : pas de droit à vérifier. `music.seed` et `music.bpm` la font varier.
- Prérequis : Python 3, Pillow, numpy, ffmpeg (libx264). Exemple : `a-publier/2026-12-01-reel-le-client-defend-son-calcul/spec.json`.
- Textes : espace insécable avant `? ! : ; »` et après `«`. Pas de tiret long, de flèche ni d'emoji.
