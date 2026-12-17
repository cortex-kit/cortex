# Cortex 2.6.0 | Recette de la branche

La branche `simplification-second-cerveau` part de `26f0d31`. Son commit de mise en œuvre `e6ff305` a été poussé sur `origin/simplification-second-cerveau`. Le second commit joint ce rapport. L’analyse règle par règle se trouve dans [ANALYSE.md](chantiers/simplification-second-cerveau/ANALYSE.md).

| Périmètre | 2.5.0 | 2.6.0 |
|---|---:|---:|
| Commandes de parcours dans skills/ | 10 | 1 |
| Skills du plugin, annexe stop-slop comprise | 11 | 2 |
| Fichiers sous skills/ | 91 | 8 |
| Fichiers SKILL.md de tout le dépôt, fabricant compris | 20 | 3 |
| Fichiers suivis dans le dépôt, rapport compris | 158 | 78 |

Le diff sans détection de renommage compte 84 retraits, 9 modifications et 4 ajouts. Les ajouts sont la consigne cortex-vault, la recette du fabricant, l’analyse et ce rapport. Les dix anciens maillons et leur atelier cèdent la place à six passes dans une seule skill. Le gabarit du vault, ses huit skills internes, ses deux agents et ses hooks sortent du paquet. Le README, la notice, le guide des outils, les deux manifestes et le fabricant décrivent la version 2.6.0. Le dépôt n’avait pas de changelog produit. Celui de stop-slop appartient à l’annexe.

## Contrôles exécutés

| Commande ou contrôle | Résultat |
|---|---|
| Sur une extraction de `git archive 26f0d31`, `python3 skills/cortex-4-installation/recette/fixtures.py` puis `python3 skills/cortex-4-installation/recette/parcours_blanc.py` | 208 contrôles passés, zéro échec. La recette vérifie le contrat 2.5. |
| Sur la même extraction, `python3 <script> --autotest` pour les 18 scripts qui déclarent cette option via argparse, puis pour cortex_config.py | 19 sorties de code 0. |
| `python3 fabricant/scripts/fabrique.py --autotest`, puis fabrication avec `--sortie` dans le dossier temporaire et `python3 -m zipfile -t` | Zip 2.6.0 lisible, une skill de parcours, une annexe, notice identique à celle du dépôt, provenance présente. |
| `claude plugin validate .` | Validation réussie. Le catalogue signale l’absence d’icône. |
| `python3 fabricant/recette.py <dossier-neuf>` | Contrôles d’empreintes et de chemins de machine passés. Brut intact, liens résolus, deux réponses citées, une lacune. |
| `git diff --cached --check` | Aucune erreur d’espacement. |
| `git fetch origin`, `git merge --no-edit origin/main`, `git push -u origin simplification-second-cerveau` | Base à jour. Création de la branche distante confirmée. |

## Démonstration

Le dossier temporaire contient un avis fictif et un vault. La recette retire le dossier source pendant le test, puis le remet à sa place. Un second processus Python lit les questions et les notes, écarte les notes sous le seuil « vérifié » et retrouve les phrases dans le brut. Ce lecteur déterministe couvre les trois questions de la fixture. La qualité des réponses libres d’un modèle en session interactive reste à tester.

```text
vault/
├── QUESTIONS.md
├── gaps.md
├── notes/
│   ├── jour.md
│   ├── lieu.md
│   ├── navette.md
│   └── tarif.md
├── raw/
│   └── avis.md
└── today.md
```

| Question | Résultat de la lecture à froid |
|---|---|
| Quel jour passe la navette ? | Le jour de passage est le mardi. `notes/jour.md` |
| Quel lieu reçoit la navette ? | Le lieu de collecte est le quai Indigo. `notes/lieu.md` |
| Quel tarif pour la navette ? | Ouverte. L’avis ne donne aucun prix. |

La vérification a rétrogradé `notes/tarif.md`. Cette note attribuait le prix de trois jetons à l’avis. La relecture du texte intégral ne retrouve pas ce prix.

### today.md

```markdown
# 2026-12-17

Entré : raw/avis.md.
Reliées à notes/navette.md : notes/jour.md, notes/lieu.md, notes/tarif.md.
Rétrogradée à « vu » : notes/tarif.md. L’avis ne mentionne aucun tarif.
À relire : notes/jour.md, notes/lieu.md, notes/navette.md.
Arrêt : budget d’un avis atteint. Deux réponses sur trois.
```

### gaps.md

```markdown
# Questions ouvertes

Quel tarif pour la navette ?
Pièce manquante : le barème en vigueur pour la navette.
```

## À finir par Claude

Relire la branche et, si elle est retenue, tester les trois questions en session interactive puis fusionner dans main. La recette et le zip de contrôle sont locaux. La version diffusée reste celle que sert la marketplace.

## À trancher

Aucun arbitrage nécessaire pour utiliser ou tester la branche. La décision de reprendre le développement gelé et de diffuser la 2.6.0 reste ouverte. La branche peut aussi rester disponible pour essai.
