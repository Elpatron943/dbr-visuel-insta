# Réel « Un KPI, un métier »

`python3 tools/reel-kpi/kpi.py tools/reel-kpi/exemples/<date>-<metier>.json sortie.mp4 --cover cover.jpg --voices tools/reel-kpi/voix/<metier> [--music piste.mp3]`

Une série tirée des articles KPI du blog (un réel par métier, 72 métiers) : accroche avec le métier, le KPI qui le fait signer (tuile animée), l'argent en jeu, la question à poser en rendez-vous, fin vers l'article. Voix Azure (fonctions de tools/reel-qcm/qcm.py), 9:16, environ 25 à 30 s. Sans `--music`, pas de musique (voir MUSIQUES.md). Valeurs fictives reprises du tableau de bord de l'article, toujours signalées. Dans `say`, pas de sigle hors CRM, DAF, DSI : écrire le KPI en toutes lettres.
