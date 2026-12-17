"""Recette locale. python3 fabricant/recette.py DOSSIER_NEUF crée un lot fictif."""
import argparse
import hashlib
import re
import subprocess
import sys
import unicodedata
from datetime import date
from pathlib import Path


def ecrire(path, texte):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(texte, encoding="utf-8")


def lire(path):
    return path.read_text(encoding="utf-8")


def liens(path):
    return [path.parent / lien for lien in re.findall(r"\[[^\]]+\]\(([^)]+)\)", lire(path))]


def repondre(vault):
    """Lecteur à froid pour ces questions factuelles à terme distinctif."""
    consigne = lire(vault / "QUESTIONS.md").partition("\n## Réponses")[0]
    questions = [ligne for ligne in consigne.splitlines() if ligne.endswith("?")]
    reponses = []
    lacunes = []
    for question in questions:
        mots = set(re.findall(r"\w{4,}", question.lower())) - {"quel", "quelle", "pour", "navette"}
        preuves = []
        for note in sorted((vault / "notes").glob("*.md")):
            texte = lire(note)
            if "confiance: vérifié\n" not in texte:
                continue
            brut, voisine = liens(note)
            if not voisine.is_file():
                continue
            for phrase in re.findall(r"^(.+?\.) \[Avis,", texte, re.M):
                if mots.intersection(re.findall(r"\w+", phrase.lower())) and phrase in lire(brut):
                    preuves.append(f"{phrase} [{note.stem}]({note.relative_to(vault).as_posix()})")
        if len(preuves) == 1:
            reponses.extend([question, preuves[0], ""])
        else:
            lacunes.append(question)
    return "\n".join(reponses), lacunes


def controle_distribution():
    racine = Path(__file__).resolve().parents[1]
    # Empreintes du contrôle C8 de la recette 2.5.
    interdit = {
        "2d697f1957a17471", "1e194652dcdd105b", "4025a3e9f03aa9b1", "6cd31a74b6e31ff0",
    "f597568fba670b35", "06349320320a2272", "be428d22548ae2ea", "e3dfc76ed288d592",
        "4cbe19716b1aa73a", "35f85825b9016fcc", "93a8567601604723", "2be94190c1fc7991",
    }
    chemins_machine = re.compile(r"(/Users/[^/\s]+/|/home/[^/\s]+/|\b[A-Z]:\\[A-Za-z])")
    for fichier in sorted(racine.rglob("*")):
        if fichier.suffix not in {".md", ".html", ".json", ".py"}:
            continue
        if fichier.relative_to(racine).parts[0] not in {"skills", "notice", "outils", "README.md", ".claude-plugin"}:
            continue
        for ligne in lire(fichier).splitlines():
            assert not chemins_machine.search(ligne), fichier
            normal = unicodedata.normalize("NFKD", ligne.lower())
            mots = re.findall(r"[a-z0-9]+", "".join(c for c in normal if not unicodedata.combining(c)))
            for i in range(len(mots)):
                for n in (1, 2, 3):
                    forme = " ".join(mots[i:i+n])
                    assert hashlib.sha256(forme.encode()).hexdigest()[:16] not in interdit, fichier


def demonstration(dossier):
    dossier.mkdir()  # Un nouveau dossier pour chaque exécution.
    depot = dossier / "sources"
    vault = dossier / "vault"
    jour = date.today().isoformat()
    faits = [
        ("jour", "Le jour de passage est le mardi."),
        ("lieu", "Le lieu de collecte est le quai Indigo."),
        ("tarif", "Le tarif est de trois jetons."),
    ]
    source = depot / "avis.md"
    ecrire(source, "# Avis de la navette\n\n" + "\n".join(f for _, f in faits[:2]) + "\n")
    brut = vault / "raw/avis.md"
    ecrire(brut, f"Date de collecte : {jour}\nOrigine : régie fictive de la navette\n"
           f"Fichier : ../sources/avis.md (depuis la racine du vault)\n\n" + lire(source))
    capture = brut.read_bytes()
    questions = ["Quel jour passe la navette ?", "Quel lieu reçoit la navette ?", "Quel tarif pour la navette ?"]
    ecrire(vault / "QUESTIONS.md", "# Questions\n\nBudget : un avis. Écriture dans le vault seul.\n\n"
           + "\n".join(questions) + "\n")
    index = vault / "notes/navette.md"
    ecrire(index, "# Navette\n\n" + "\n".join(f"- [{k}]({k}.md)" for k, _ in faits) + "\n")
    retro = []
    for nom, fait in faits:
        note = vault / f"notes/{nom}.md"
        # Cas de reprise : la troisième note porte à tort une confiance vérifiée.
        niveau = "vérifié" if nom == "tarif" else "vu"
        texte = (f"---\ndate: {jour}\nsource: raw/avis.md\nconfiance: {niveau}\n"
                 f"derniere_lecture: {jour}\n---\n# {nom.capitalize()} de la navette\n\n"
                 f"{fait} [Avis, texte](../raw/avis.md)\n\nVoir [Navette](navette.md).\n")
        ecrire(note, texte)
        extrait = lire(brut).split("# Avis de la navette\n", 1)[1]
        confiance = "vérifié" if fait in extrait else "vu"
        if niveau == "vérifié" and confiance == "vu":
            retro.append(note.relative_to(vault).as_posix())
        ecrire(note, lire(note).replace(f"confiance: {niveau}", f"confiance: {confiance}"))
    assert retro == ["notes/tarif.md"]
    # Reprise dans un processus neuf. Il lit le vault après retrait du dossier source.
    depot.rename(dossier / "sources-hors-test")
    try:
        relecture = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--lecture", "."],
                                   cwd=vault, capture_output=True, text=True, check=True)
    finally:
        (dossier / "sources-hors-test").rename(depot)
    reponses, lacunes = relecture.stdout.split("\n---\n")
    assert reponses.count("](notes/") == 2 and lacunes.strip() == questions[2]
    assert all(f in reponses for _, f in faits[:2])
    ecrire(vault / "QUESTIONS.md", lire(vault / "QUESTIONS.md") + "\n## Réponses\n\n" + reponses + "\n")
    ecrire(vault / "gaps.md", "# Questions ouvertes\n\n" + lacunes.strip()
           + "\nPièce manquante : le barème en vigueur pour la navette.\n")
    bilan = (f"# {jour}\n\nEntré : raw/avis.md.\n"
             "Reliées à notes/navette.md : notes/jour.md, notes/lieu.md, notes/tarif.md.\n"
             f"Rétrogradée à « vu » : {retro[0]}. L’avis ne mentionne aucun tarif.\n"
             "À relire : notes/jour.md, notes/lieu.md, notes/navette.md.\n"
             "Arrêt : budget d’un avis atteint. Deux réponses sur trois.\n")
    ecrire(vault / "today.md", bilan)
    assert len(bilan.splitlines()) < 20 and brut.read_bytes() == capture
    for fichier in vault.rglob("*"):
        if fichier.is_file():
            assert fichier.suffix == ".md" and all(cible.is_file() for cible in liens(fichier)), fichier
    print("Capture intacte, liens résolus, deux réponses citées, une rétrogradation, une lacune.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dossier", type=Path)
    parser.add_argument("--lecture", action="store_true")
    args = parser.parse_args()
    if args.lecture:
        reponses, lacunes = repondre(args.dossier)
        print(reponses + "\n---\n" + "\n".join(lacunes))
    else:
        controle_distribution()
        demonstration(args.dossier)
