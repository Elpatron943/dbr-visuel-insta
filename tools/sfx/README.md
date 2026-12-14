# Effets sonores des réels (motion design)

Kit d'effets sobres posé automatiquement sur les animations des réels DBR (`tools/reel-kpi`, `tools/reel-qcm`).
Toujours sans musique (règle du fondateur du 05/12/2026 : une vraie musique signature ou rien).

## Sources (outils vus le 14/12/2026)
- **earshot** (github.com/Leonxlnx/earshot, licence MIT) : rend le kit à partir d'une demande en mots. Tout ce qu'il
  rend est libre d'usage, commercial compris, sans crédit ; les sons réalistes viennent d'enregistrements CC0 ou du
  domaine public. Installé seulement pour refaire le kit (`build_kit.sh`, base sans modèle ni réseau).
- **Placement automatique** (rôle de « real-sfx », dépôt introuvable sur GitHub au 14/12) : `sfx.py`. Chaque outil
  donne les temps exacts de ses animations, `render()` pose les sons.
- **Openverse** (github.com/WordPress/openverse) : moteur de recherche de médias sous licence libre (api.openverse.org).
  Pour chercher une musique signature CC0 ou un son précis ; l'API n'est pas joignable depuis l'environnement cloud.
  Toujours vérifier la licence de chaque fichier (CC0 ou CC BY avec crédit dans la légende).

## Kit (`kit/`, 48 kHz, peu de place)
| nom | son earshot | usage |
|---|---|---|
| whoosh | whoosh/soft | changement de scène |
| pop | pop/soft | carte ou ligne qui apparaît |
| appear | thump/appear | carte posée |
| tick, tock | tick/wood, tick/soft | minuteur, compteur |
| riser | rise/reverse | montée avant verrouillage |
| impact | boom/deep | punchline, verrouillage |
| success | success/fifth | bonne réponse, logo de fin |
| blur | whoosh/airy | tuiles floutées |
| click, sting | click/trackpad, sting/reveal | réserve |

Gains dans `sfx.py` (`GAIN`), réglés bas pour rester sous la voix. Un réel peut couper les effets avec
`"sfx": false` dans son spec.
