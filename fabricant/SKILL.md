---
name: fabricant
description: Assemble et contrôle le zip local de Cortex quand on demande de fabriquer le paquet.
---

# Fabriquer le zip

Depuis la racine du dépôt, exécuter `python3 fabricant/scripts/fabrique.py --autotest`, puis `python3 fabricant/scripts/fabrique.py --sortie cortex.zip`.

Le script vérifie la provenance des annexes de `kit.txt`, le frontmatter des skills et leur profondeur dans le zip. Il joint la notice du dépôt et les licences. La version vient du manifeste du plugin.
