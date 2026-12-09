# La question du deal : ligne éditoriale des réels QCM

Un réel par jour, moins de 30 s. Une commerciale (Sarah, voix Ariane) face à un client (voix Henri). Une phrase du client crée un dilemme, quatre réponses A B C D, 7 secondes de minuteur, puis la bonne réponse et pourquoi. Fin : DBR Training gratuit (App Store, Google Play), puis « teste tes propres deals sur daily-business-review.com ».

## La promesse

Chaque jour, le commercial repart avec une phrase qu'il peut dire dès son prochain rendez-vous. La bonne réponse est toujours une question ou une phrase réutilisable, jamais une astuce de manipulation. La fin explique en une ligne pourquoi elle marche.

## Depuis le 9 décembre 2026 : le réel décline l'article de blog de la veille

Décidé avec Tony le 3 décembre 2026. Cette section passe avant l'étape 1 de la tâche quotidienne et avant le calendrier ci-dessous. Règles complètes : `editorial/REGLES.md`.

1. Lire `editorial/REGLES.md`, `editorial/calendrier-articles.json` et `editorial/registre.json` (même branche).
2. Trouver l'article publié la veille (heure de Paris) : l'entrée du calendrier dont `date_formats` est la date du jour et `statut` « publié », sinon l'article du blog publié la veille dans Sanity (projet mlmsq89t, dataset production, type blog, lecture seule). Lire l'article sur `https://daily-business-review.com/blog/<slug>`.
3. Si la colonne `reel` de l'entrée vaut « Oui » (ou si l'article donne une scène de vente) : la situation vient de l'article. C'est toujours une situation commerciale (commerciale face à un client, ou manager face à un commercial). La bonne réponse est le principe de l'article.
4. Sinon, la variante indiquée, avec la même voix, le même minuteur et la même fin :
   - « Devinez le chiffre » : un calcul ou un indicateur de l'article, quatre résultats, le bon et comment on l'obtient ;
   - « Vrai ou faux » : une idée reçue, deux réponses (Vrai, Faux), puis la règle de l'article ;
   - « L'erreur à repérer » : un tableau, un rapport ou un plan avec une erreur, quatre propositions, la bonne et la correction.
   Le titre du réel garde « La question du deal » sauf pour une variante, où il prend son nom.
5. Le carrousel du même jour décline le même article sous l'angle de la méthode : le réel met en scène, il ne reprend pas l'accroche du carrousel.
6. Légendes : le lien `https://daily-business-review.com/blog/<slug>` en fin de légende LinkedIn et X ; sur Instagram, TikTok et YouTube Shorts, l'adresse écrite en fin de légende (et dans la description des Shorts) avec « lien en bio ».
7. Anti doublon : lire aussi `editorial/registre.json`. Pas la même situation, ni la même accroche, ni la même bonne réponse à moins de 60 jours. L'interlocuteur change d'un jour à l'autre (DG, DAF, achats, manager, commercial).
8. Après le commit, ajouter une ligne à `editorial/registre.json` : date, format « réel », sujet, slug de l'article, accroche, situation, bonne réponse, variante, dossier ; en plus de `tools/reel-qcm/registre.json`.
9. Le carrousel du jour ne peut pas écrire dans cette branche : s'il existe un dossier a-publier/<date>-*/ (hors reel-qcm) dans la branche claude/project-thread-ut7eie et que son legendes.md porte une ligne de registre (JSON, format « carrousel »), la recopier dans `editorial/registre.json` si elle n'y est pas déjà, dans le même commit. À faire aussi les jours où le réel est déjà produit.
10. Pas d'article publié la veille : on reprend le calendrier ci-dessous, sans lien d'article.

Les réels du 3 au 8 décembre 2026, déjà produits, ne changent pas.

## Depuis le 10 décembre 2026 : ce que l'audit d'audience change

Validé par Tony le 9 décembre 2026 (audit YouTube, Reddit et réseaux du 9/12). Ces règles s'appliquent à tous les réels QCM, en plus de la section précédente : l'article de la veille reste le point de départ, elles disent comment le mettre en scène.

1. **Accroche : la phrase du client d'abord.** La phrase exacte du client est à l'écran (et dite par la voix du client) dans les 2 premières secondes, avant tout titre ou contexte. Sur YouTube en français, les titres qui citent le client font environ 174 000 vues en médiane, contre 104 000 pour les titres en « Comment... ».
2. **Les objections les plus fréquentes passent en premier.** Quand l'article ou le calendrier laisse le choix de la phrase du client, prendre en priorité, dans cet ordre : « Ça ne m'intéresse pas », « Ce n'est pas pour nous », « On n'a pas de budget », « Ce n'est pas moi qui gère », « Envoyez-moi un mail », puis « Je dois réfléchir » et « C'est trop cher » (selon Gong, les cinq premières font 74 % des objections entendues). Toujours sous une forme nouvelle (interlocuteur, secteur, moment du deal) : le registre anti doublon s'applique.
3. **Série « Le signal à ne pas rater »** (format du réel d'essai du 9/12, `tools/reel-qcm/exemples/2026-12-09-essai-signal-je-gere-en-interne.json`). Le client dit une phrase banale qui annonce un deal perdu ; le kicker est « LE SIGNAL À NE PAS RATER » ; la bonne réponse est la question qui remet le deal sur ses rails. Situations à puiser, une seule fois chacune : le faux champion (« Je gère en interne »), le silence après la démo, l'appel d'offres des achats qui arrive tard, la remise qui fait perdre la confiance, le prix demandé dès le premier appel, le forecast « à l'intuition », le décideur qui change. Elle remplace la mise en scène classique le mercredi (Décideurs) et le samedi (Closing) quand l'article de la veille s'y prête, au plus deux fois par semaine.
4. **Série « Les 10 premières secondes »** : l'ouverture d'un appel à froid, en QCM. Le prospect décroche ou coupe (« C'est pour quoi ? », « Je n'ai pas le temps », « Vous vendez quoi ? ») ; quatre premières phrases possibles ; la bonne parle du problème du client avant le produit. Le lundi (Prospection), quand l'article de la veille ne donne pas de scène de vente. C'est le sujet le plus demandé en vidéo et l'offre récente en français est presque vide.
5. **Un « chiffre d'autorité » par semaine.** Une fois par semaine, la variante « Devinez le chiffre » porte sur un chiffre public et sourcé (étude Gong, Salesforce, HubSpot, LinkedIn...), de préférence celui de l'article. La source est dite à l'écran à la révélation et écrite dans chaque légende. Sans source vérifiable, pas de chiffre : la règle « aucun chiffre présenté comme une statistique réelle » reste vraie pour tout le reste.
6. **Titres des YouTube Shorts** (et première ligne des légendes Instagram et TikTok) : « Le client dit "<phrase>". Tu réponds quoi ? », ou pour la série du point 3 « Ton client dit "<phrase>". Le deal est en danger. » Moins de 100 caractères.
7. **Pas de jargon dans les titres ni à l'écran.** Pas de MEDDIC, forecast, revue de pipeline, BANT, champion dans l'accroche : on raconte la situation (« Ton commercial te jure que ça signe ce mois-ci »). Ces mots peuvent apparaître dans la leçon finale ou la légende LinkedIn.
8. **Personnages animés, rien ne bouge sans raison** (Tony, 9/12). Chaque spec porte `"characters": true`, `"music": false` et PAS de `dynamic` (pas de zoom ni de flash). Les deux personnages (Sarah et le client, dessinés par l'outil, sans HeyGen) se font face ; seule la bouche de celui qui parle bouge, calée sur sa voix, et les yeux clignent. Cliente : `"buyer_gender": "f"`. Ouverture : une accroche PROVOCATRICE de 6 mots au plus sur deux lignes (`lines`, `size` 100, champ `say` lu par la narratrice), qui nomme le danger ou la faute (« Le DAF attend que tu te plantes. », « Cette phrase tue tes démos. », « Bonne nouvelle ? Ton deal coule. »), jamais un simple titre de rubrique ; la phrase du client arrive juste après. Rythme : réplique avec `offset` 0,1 à 0,15 et `tail` 0,25, QCM `appear` 1,4, `step` 0,25, minuteur 5 s, `lock` 0,5, `reveal` 0,8, leçon 2,4 s, fin 4 s. Durée visée : 18 à 23 s. Réponses de 60 caractères au plus. Modèles : `tools/reel-qcm/exemples/2026-12-1*-nouveau-format.json`.
9. **Récits tirés de Reddit** : ils inspirent des situations, jamais présentés comme vécus par Aryana ou par DBR, ni cités mot pour mot.

## Une étape de vente par jour de la semaine

| Jour | Étape | Ce que le réel apprend |
|---|---|---|
| Lundi | Prospection | Passer les premières secondes, le barrage, le « envoyez-moi un mail » |
| Mardi | Découverte | Faire parler le vrai problème, chiffrer, trouver l'urgence |
| Mercredi | Décideurs | Champion, décideur absent, achats, DSI, comité |
| Jeudi | Proposition et valeur | Démo, pilote, concurrent, références, preuve |
| Vendredi | Négociation | Remise, budget, contrepartie, conditions |
| Samedi | Closing | Silence, report, signature qui glisse, juridique |
| Dimanche | Pilotage | Le manager face à son commercial : forecast, pipeline, coaching |

## Les règles anti doublon

1. Une situation (la phrase du client) n'est jamais reprise. Le registre `tools/reel-qcm/registre.json` liste tout ce qui a été fait. On le lit avant d'écrire et on le complète après.
2. Pas la même objection ni la même bonne réponse en moins de 60 jours, même formulée autrement.
3. Pas le même sujet que le carrousel du jour. S'ils se recoupent, on prend la situation suivante de la même étape dans le calendrier.
4. Les quatre réponses suivent toujours le même schéma, dans un ordre qui change : céder (baisser, accepter), fuir (repousser, « j'en parle à ma direction »), forcer (argumenter, tenir tête), et la bonne question. La bonne lettre change d'un jour à l'autre et ne revient pas trois jours de suite.
5. On fait varier l'interlocuteur (DG, DAF, DSI, achats, directeur commercial, opérationnel), le secteur et l'enjeu (de 8 000 € à 400 000 €).

## Calendrier

Le calendrier complet tient sur 365 jours, du 3/12/2026 au 2/12/2027 : `tools/reel-qcm/calendrier.md` (lisible) et `tools/reel-qcm/calendrier.json` (pour la tâche quotidienne). On y trouve 365 situations toutes différentes, et une même idée de bonne réponse ne revient jamais à moins de 60 jours. La tâche du jour prend la ligne de sa date, puis vérifie le registre et le carrousel du jour. Si le carrousel traite le même sujet, elle échange la situation avec celle de la semaine suivante pour la même étape et note l'échange dans le registre. Les situations restent rangées par étape dans `tools/reel-qcm/calendrier/<étape>.txt`, et `python3 tools/reel-qcm/calendrier/build.py` reconstruit le calendrier.

Voici le mois de décembre pour mémoire :

| Date | Étape | Le client dit | Bonne réponse (idée) |
|---|---|---|---|
| jeu. 3/12 | Proposition | « Envoyez-moi une proposition, je regarde. » | « Volontiers. Pour qu'elle vous serve, qui d'autre la lira ? » |
| ven. 4/12 | Négociation | « Un geste sur les délais de paiement et on avance. » | « Et de votre côté, que pourriez-vous faire en échange ? » |
| sam. 5/12 | Closing | Plus de réponse depuis trois semaines après la démo. | « Dois-je comprendre que le projet n'est plus prioritaire ? » |
| dim. 6/12 | Pilotage | Le commercial annonce 90 % pour la fin du mois, sans date de comité. | « Quelle est la prochaine étape datée côté client ? » |
| lun. 7/12 | Prospection | « Envoyez-moi une plaquette par mail. » | « Je vous l'envoie. Pour choisir les bonnes pages, comment gérez-vous ce sujet aujourd'hui ? » |
| mar. 8/12 | Découverte | « Il nous faut juste un module de reporting. » | « Qu'est-ce qui vous fait dire que c'est le reporting qui manque ? » |
| mer. 9/12 | Décideurs | « Je convaincrai le DG moi-même, pas besoin de le voir. » | « Préparons-le ensemble : quelle question vous posera-t-il en premier ? » |
| jeu. 10/12 | Proposition | « Votre concurrent a une fonction que vous n'avez pas. » | « Qu'est-ce que cette fonction vous permettrait de faire ? » |
| ven. 11/12 | Négociation | « Notre budget est de 30 000 €, pas plus. » | « Ce budget a été fixé avant ou après avoir chiffré le problème ? » |
| sam. 12/12 | Closing | « On signe en janvier, c'est sûr. » | « Qu'est-ce qui doit se passer d'ici là pour que ce soit sûr ? » |
| dim. 13/12 | Pilotage | Un deal stagne depuis 60 jours, le commercial veut le garder. | « Qu'a fait le client, lui, depuis 60 jours ? » |
| lun. 14/12 | Prospection | « On a déjà un prestataire, ça se passe bien. » | « Tant mieux. Si vous pouviez changer une seule chose chez lui, ce serait quoi ? » |
| mar. 15/12 | Découverte | « On n'a pas vraiment de problème, on regarde. » | « Qu'est-ce qui vous a fait regarder maintenant ? » |
| mer. 16/12 | Décideurs | Le DG annule la réunion de décision la veille. | « Qu'est-ce qui a changé dans ses priorités depuis notre dernier échange ? » |
| jeu. 17/12 | Proposition | « Faites-nous un pilote gratuit de trois mois. » | « Quels résultats, mesurés comment, déclencheraient la commande ? » |
| ven. 18/12 | Négociation | Les achats : « Dernier tour, il faut 15 % de plus. » | « Si j'y réponds, est-ce la dernière condition avant la signature ? » |
| sam. 19/12 | Closing | Le juridique ajoute des clauses la veille de la signature. | « Lesquelles bloquent vraiment, et qui peut les arbitrer chez vous ? » |
| dim. 20/12 | Pilotage | Le forecast de l'équipe est à 140 % en début de trimestre. | « Lesquels de ces deals ont un décideur identifié et une date ? » |
| lun. 21/12 | Prospection | « Rappelez-moi en janvier. » | « Avec plaisir. Qu'est-ce qui aura changé en janvier ? » |
| mar. 22/12 | Découverte | « Ça nous ferait gagner du temps. » | « Combien de temps, pour qui, et pour en faire quoi ? » |
| mer. 23/12 | Décideurs | Le contact change de poste en plein deal. | « Avant votre départ, pouvez-vous me présenter à celui qui reprend ? » |
| jeu. 24/12 | Proposition | « Avez-vous des références dans notre secteur ? » (aucune) | « Pas encore. Qu'est-ce que ces références devraient vous prouver ? » |
| ven. 25/12 | Négociation | « Sur trois ans, vous baissez de 20 % ? » | « Quelle part de cet engagement est ferme ? » |
| sam. 26/12 | Closing | Le champion : « C'est validé de mon côté ! » | « Merci. Qui signe, et que doit-il voir pour le faire ? » |
| dim. 27/12 | Pilotage | Un commercial perd trois deals de suite au même stade. | « Que s'est-il passé chez le client juste avant chaque perte ? » |
| lun. 28/12 | Prospection | L'assistante : « C'est à quel sujet ? » | Le problème précis, en une phrase, sans le nom du produit. |
| mar. 29/12 | Découverte | Deux interlocuteurs se contredisent en réunion. | « Que se passe-t-il si vous ne faites rien ? » |
| mer. 30/12 | Décideurs | Le DAF veut vous voir seul, sans votre champion. | « Avec plaisir. Je préviens votre collègue pour qu'il ne soit pas surpris ? » |

Les réels du 3/12 au 8/12 sont déjà produits (fil « Préparer les six prochains réels QCM », 2/12) : la tâche quotidienne ne les refait pas, elle les remet seulement si on le lui demande.

Après le 2/12/2027, on écrit l'année suivante avec les mêmes règles, en relisant le registre.

## Le texte

- Style DBR : pas de tiret long ni demi-cadratin, pas de flèche, pas d'emoji, « pipeline » et jamais « pipe ». Le client vouvoie Sarah. La légende tutoie le lecteur sur Instagram et TikTok, et le vouvoie sur LinkedIn et X.
- Sigles prononcés : seulement CRM, DAF, DSI. Les montants sont écrits en lettres dans le texte lu par la voix.
- Pas de nom de vraie entreprise, aucun chiffre présenté comme une statistique réelle.
