# Ligne éditoriale commune : un article par jour et ses déclinaisons

Décidé avec Tony le 3 décembre 2026. La ligne éditoriale SEO du blog ne change pas (thèmes, pages piliers, règle du volume mesuré). Ce dossier ajoute un calendrier daté et la façon dont les autres formats déclinent chaque article.

## Fichiers

- `calendrier-articles.json` : une entrée par jour (`date_article`, `date_formats`, `theme`, `sujet`, `requete`, `volume`, `reel`, `statut`). Lisible aussi en `calendrier-articles.md`.
- `registre.json` : tout ce qui a été produit, pour ne jamais refaire le même contenu.

## 1. L'article du jour (tâche « Article du jour du blog DBR », 11 h 37)

1. Prendre l'entrée dont `date_article` est la date du jour (heure de Paris).
2. Le sujet est une proposition : la tâche garde sa règle (intention de recherche, volume, cannibalisation). Si le volume est « à mesurer », le mesurer d'abord. Si le sujet ne passe pas (volume nul, même intention qu'un article publié), prendre la prochaine entrée « prévu » du même thème et noter l'échange.
3. Après publication : mettre `statut` à « publié » avec le `slug` et l'`url`, et ajouter une ligne au registre (format « article »).
4. S'il ne reste plus d'entrée « prévu », appliquer la règle habituelle et prévenir Tony que le calendrier est épuisé.

## 2. Le réel et le carrousel du lendemain

Ils déclinent l'article publié la veille (entrée dont `date_formats` est la date du jour, statut « publié »). Si l'article de la veille n'est pas publié, ils reprennent leur propre calendrier et ne mettent pas de lien.

- Réel QCM : toujours une situation commerciale (commerciale face à un client, manager face à un commercial). Si la colonne `reel` vaut « Oui », la scène vient de l'article. Sinon, une variante :
  - « Devinez le chiffre » : un calcul ou un indicateur de l'article, quatre résultats, le bon et comment on l'obtient ;
  - « Vrai ou faux » : une idée reçue, puis la règle de l'article ;
  - « L'erreur à repérer » : un tableau, un rapport ou un plan avec une erreur, quatre propositions, la bonne et la correction.
  Même fin que le QCM (DBR Training gratuit, daily-business-review.com).
- Carrousel : la méthode de l'article en 6 à 9 images (la liste, la grille, le calcul, les questions à poser).
- Les deux traitent le même sujet avec deux angles : le réel met en scène, le carrousel donne la méthode.
- Légendes : le lien de l'article (`https://daily-business-review.com/blog/<slug>`) en fin de légende sur LinkedIn et X ; sur Instagram, TikTok et YouTube Shorts, l'adresse écrite en fin de légende et « lien en bio ».

## 3. Ne jamais refaire le même contenu

Avant d'écrire, lire `registre.json` et `tools/reel-qcm/registre.json`.

1. Un sujet d'article ne sert qu'une fois. Même intention de recherche qu'un article publié : on met à jour l'article existant, on n'en écrit pas un nouveau.
2. Pas deux fois la même situation de réel. Pas la même accroche ni la même bonne réponse à moins de 60 jours.
3. Le calendrier ne met jamais le même thème deux jours de suite, ni la même variante de réel. L'interlocuteur du réel change d'un jour à l'autre (DG, DAF, achats, manager, commercial).
4. Le registre garde pour chaque contenu : date, format (article, réel, carrousel), sujet, slug de l'article, accroche, situation, bonne réponse, variante, dossier.

## Style

Règles DBR habituelles : vouvoiement dans l'article, tutoiement du lecteur sur Instagram et TikTok ; pas de tiret long ni demi-cadratin, pas de flèche, pas d'emoji ; « pipeline », jamais « pipe ». Aucun chiffre, client ni témoignage inventé.
