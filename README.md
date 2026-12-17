# Cortex

Cortex transforme les sources que vous choisissez en notes Markdown. Pour savoir si le dossier vous sert, donnez-lui les questions auxquelles vous voulez pouvoir répondre. Une autre session devra y répondre en citant vos notes. Version 2.6.0.

## Commencer

Ouvrez un dossier avec un agent qui sait lire et écrire des fichiers. Donnez-lui la [consigne en six passes](skills/cortex-vault/SKILL.md). Dans Claude Code équipé de Cortex, dites « installe mon second cerveau ».

> Mon vault est dans `atelier/`. Tu peux y écrire. Lis les deux avis que je joins. Quand part la collecte ? Qui reçoit les caisses ? Limite-toi à ces deux sources. Laisse les originaux en place.

L’agent garde le texte dans `raw/`, écrit une idée par note, relie les notes, puis rouvre chaque passage avant de le déclarer vérifié. Chaque matin, `today.md` propose trois notes à relire. Après 90 jours sans lecture, les notes rejoignent l’archive.

Ouvrez une session neuve dans le dossier. Demandez-lui de répondre aux questions de `QUESTIONS.md` avec les seules notes du vault et un chemin par phrase. Vous trouverez dans `gaps.md` les questions encore ouvertes et la source qui permettrait de répondre.

Pour installer la version diffusée sur la marketplace, utilisez `claude plugin marketplace add cortex-kit/cortex` puis `claude plugin install cortex@cortex-kit`. Pour essayer la version 2.6.0 depuis cette branche, suivez la [notice locale](notice/LISEZ-MOI.html). Le [guide des outils](outils/OUTILS.md) précise ce qu’il faut sur le poste.
