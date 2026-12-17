#!/usr/bin/env python3
"""Assemble le zip local des skills Cortex."""

import argparse
import json
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

_ICI = Path(__file__).resolve().parent
PAQUET = _ICI.parent                 # <dépôt>/fabricant
SKILLS = PAQUET.parent / "skills"    # <dépôt>/skills : maillons et annexes


def maillons():
    return sorted(p.name for p in SKILLS.glob("cortex-*") if p.is_dir())


EXCLUS = shutil.ignore_patterns("__pycache__", ".DS_Store", ".git")


def _pluriel(n, mot):
    return f"{n} {mot}" + ("s" if n > 1 else "")


def _erreur(msg):
    print(f"[bloquant] {msg}", file=sys.stderr)
    return 2


def _kit():
    manifeste = PAQUET / "kit.txt"
    lignes = [l.strip() for l in manifeste.read_text(encoding="utf-8").splitlines()]
    return [l for l in lignes if l and not l.startswith("#")]


def controle_provenance(kit):
    """Chaque emprunt couvert, verdict positif. Rend la liste des défauts."""
    provenance = (PAQUET.parent / "PROVENANCE.md").read_text(encoding="utf-8")
    defauts = []
    for skill in kit:
        m = re.search(rf"^\|\s*{re.escape(skill)}\s*\|(.+)\|\s*$",
                      provenance, re.M)
        if not m:
            defauts.append(f"provenance : {skill} sans ligne dans PROVENANCE.md")
        elif "Oui" not in m.group(1).rsplit("|", 1)[-1]:
            defauts.append(f"provenance : {skill} sans verdict de "
                           "redistribution positif")
    return defauts


def controle_completude(dossiers):
    """Chaque dossier existe et porte un SKILL.md avec name et description."""
    defauts = []
    for nom in dossiers:
        skill_md = SKILLS / nom / "SKILL.md"
        if not skill_md.is_file():
            defauts.append(f"completude : {nom}/SKILL.md absent")
            continue
        lignes = skill_md.read_text(encoding="utf-8").splitlines()
        if not lignes or lignes[0].strip() != "---":
            defauts.append(f"completude : {nom}/SKILL.md sans frontmatter")
            continue
        try:
            fin = next(i for i, l in enumerate(lignes[1:], 1) if l.strip() == "---")
        except StopIteration:
            defauts.append(f"completude : {nom}/SKILL.md frontmatter non clos")
            continue
        cles = {l.split(":", 1)[0].strip() for l in lignes[1:fin] if ":" in l}
        for cle in ("name", "description"):
            if cle not in cles:
                defauts.append(f"completude : {nom}/SKILL.md sans `{cle}`")
    return defauts


def controle_profondeur(racine):
    """Aucun SKILL.md sous <dossier>/SKILL.md, y compris dans les annexes."""
    defauts = []
    for p in Path(racine).rglob("SKILL.md"):
        rel = p.relative_to(racine).as_posix()
        if len(rel.split("/")) == 2:
            continue                       # <dossier>/SKILL.md : la bonne place
        defauts.append(f"profondeur : {rel} serait invisible pour Claude Code")
    return defauts


def fabriquer(sortie, version=None):
    manifest = PAQUET.parent / ".claude-plugin" / "plugin.json"
    version = version or json.loads(manifest.read_text(encoding="utf-8"))["version"]
    kit = _kit()
    MAILLONS = maillons()
    if not MAILLONS:
        return _erreur("aucun maillon cortex-* dans skills/")

    for nom, defauts in (("provenance", controle_provenance(kit)),
                         ("completude", controle_completude(MAILLONS + kit))):
        if defauts:
            for d in defauts:
                print(f"[bloquant] {d}", file=sys.stderr)
            return 2

    with tempfile.TemporaryDirectory(prefix="cortex-fabrique-") as tmp:
        scene = Path(tmp) / "cortex"
        scene.mkdir()
        for nom in MAILLONS + kit:
            shutil.copytree(SKILLS / nom, scene / nom, ignore=EXCLUS)
        shutil.copyfile(PAQUET.parent / "PROVENANCE.md", scene / "PROVENANCE.md")

        shutil.copyfile(PAQUET.parent / "notice" / "LISEZ-MOI.html", scene / "LISEZ-MOI.html")

        defauts = controle_profondeur(scene)
        if defauts:
            for d in defauts:
                print(f"[bloquant] {d}", file=sys.stderr)
            return 2

        sortie = Path(sortie)
        with zipfile.ZipFile(sortie, "w", zipfile.ZIP_DEFLATED) as z:
            for p in sorted(scene.rglob("*")):
                z.write(p, p.relative_to(scene))

    dossiers = len(MAILLONS) + len(kit)
    print(f"OK — {sortie} : {_pluriel(dossiers, 'dossier')} "
          f"({_pluriel(len(MAILLONS), 'maillon')} + {_pluriel(len(kit), 'annexe')}), "
          f"LISEZ-MOI.html, PROVENANCE.md, version {version}")
    return 0


def _autotest():
    with tempfile.TemporaryDirectory() as tmp:
        z = Path(tmp) / "t.zip"
        assert fabriquer(z, version="autotest") == 0
        with zipfile.ZipFile(z) as zf:
            noms = zf.namelist()
        dossiers = {n.split("/")[0] for n in noms if "/" in n}
        assert dossiers == set(maillons()) | set(_kit()), dossiers
        assert {n for n in noms if "/" not in n} == {"LISEZ-MOI.html", "PROVENANCE.md"}
        with zipfile.ZipFile(z) as zf:
            assert zf.read("LISEZ-MOI.html") == (PAQUET.parent / "notice" / "LISEZ-MOI.html").read_bytes()
            assert zf.testzip() is None
    # Défaut 8 : singulier quand il n'y en a qu'un.
    assert _pluriel(1, "annexe") == "1 annexe" and _pluriel(2, "annexe") == "2 annexes"
    print("fabrique.py : auto-test OK")
    return 0


def main():
    p = argparse.ArgumentParser(description="Fabrique le zip Cortex.")
    p.add_argument("--sortie", default="cortex.zip", help="zip à produire")
    p.add_argument("--version", help="version du paquet (défaut : manifeste)")
    p.add_argument("--autotest", action="store_true")
    a = p.parse_args()
    if a.autotest:
        return _autotest()
    return fabriquer(a.sortie, a.version)


if __name__ == "__main__":
    sys.exit(main())
