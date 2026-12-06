# Calendrier alterné des réels (artefact)

Artefact « Calendrier des réels DBR » : https://claude.ai/artifact/NNVEpSr4WdUtn89Dkoo2Pg (slug `ad0feef7-89d4-4c38-a0e4-4cea99059c37`).
Étoiles les jours impairs (ordre de `tools/reel-kpi/objections/calendrier.json`, posés à partir du 7/12),
métier les jours pairs (`tools/reel-kpi/metiers/planning.json`, dès le 8/12).

Après chaque production (fin de la tâche quotidienne des réels) :

1. `python3 tools/calendrier-reels/build.py --out /home/user/calendrier-reels-out`
   (les vidéos sont prises dans `/mnt/project-files/a-publier/<date>-objection-*/` et `<date>-kpi-metier-*/` : `reel*.mp4`, `cover*.jpg`, `legendes.md`).
2. `get_artifact` sur le slug pour lire `version`.
3. `publish_files` avec `slug`, `base_version`, et `files` = le contenu de `/home/user/calendrier-reels-out/files.json`
   (l'outil refuse les fichiers sous /tmp : garder la sortie sous /home/user). Pas de `title` ni d'`icon`.
