"""Importe un dossier d'exercices (format PianoGlow-Exercices) dans content/morceaux/.

Usage : python scripts/importer.py "C:/Users/.../PianoGlow-Exercices"

Copie chaque .musicxml et .mid sous un nom sans espaces ni accents et reprend la
difficulté et l'auteur original depuis les fiches Workshop, s'il y en a, ou depuis
content/meta-manuel.json pour les fichiers sans fiche (contributions MIDI).
"""
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "content" / "morceaux"
MANUEL = ROOT / "content" / "meta-manuel.json"
PACKS = {
    "1 - Echauffement": "echauffement",
    "2 - Tonalites majeures": "tonalites-majeures",
    "3 - Tonalites mineures": "tonalites-mineures",
    "4 - Jazz": "jazz",
    "5 - Bossa nova": "bossa-nova",
}


def slug(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def read_fiches(src):
    """FICHIER -> {difficulty, credit, titleEn} depuis Workshop/**/fiches/*.txt."""
    meta = {}
    for f in (src / "Workshop").rglob("fiches/*.txt"):
        text = f.read_text(encoding="utf-8")
        fields = dict(re.findall(r"^(FICHIER|DIFFICULTÉ|TITRE)\s*:\s*(.+)$", text, re.M))
        if "FICHIER" not in fields:
            continue
        credit = re.search(r"Original tune by (.+?)[.(]", text)
        meta[fields["FICHIER"].strip()] = {
            "difficulty": fields.get("DIFFICULTÉ", "").strip() or None,
            "credit": credit.group(1).strip() if credit else None,
            "titleEn": fields["TITRE"].split(" | ")[0].strip() if "TITRE" in fields else None,
        }
    return meta


def main():
    src = Path(sys.argv[1])
    fiches = read_fiches(src)
    if MANUEL.exists():
        fiches.update(json.loads(MANUEL.read_text(encoding="utf-8")))
    meta = {}
    for folder, pack in PACKS.items():
        out = DEST / pack
        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)
        for f in sorted(p for p in (src / folder).iterdir() if p.suffix in (".musicxml", ".mid")):
            name = slug(f.stem) + f.suffix
            shutil.copyfile(f, out / name)
            meta[f"{pack}/{name}"] = {"name": f.stem[5:], **fiches.get(f"{folder}/{f.name}", {})}
    (DEST / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(meta), "morceaux importés")


if __name__ == "__main__":
    main()
