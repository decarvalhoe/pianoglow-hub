"""Construit data/morceaux.json à partir des .musicxml de content/morceaux/.

Usage : python scripts/construire_index.py
"""
import json
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "content" / "morceaux"
OUT = ROOT / "data" / "morceaux.json"

STEP_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
ACC = {-1: "♭", 0: "", 1: "♯"}
PACK_NAMES = {
    "echauffement": "Échauffement",
    "tonalites-majeures": "Tonalités majeures",
    "tonalites-mineures": "Tonalités mineures",
    "jazz": "Jazz",
    "bossa-nova": "Bossa nova",
}


def midi(pitch):
    step = pitch.findtext("step")
    alter = int(float(pitch.findtext("alter") or 0))
    return (int(pitch.findtext("octave")) + 1) * 12 + STEP_PC[step] + alter


def chord_name(h):
    root = h.find("root")
    name = root.findtext("root-step") + ACC[int(float(root.findtext("root-alter") or 0))]
    name += h.find("kind").get("text", "")
    bass = h.find("bass")
    if bass is not None:
        name += "/" + bass.findtext("bass-step") + ACC[int(float(bass.findtext("bass-alter") or 0))]
    return name


def describe(path, meta):
    tree = ET.parse(path).getroot()
    measures = tree.findall("./part/measure")
    notes = [midi(p) for p in tree.iter("pitch")]
    chords = []
    for h in tree.iter("harmony"):
        c = chord_name(h)
        if c not in chords:
            chords.append(c)
    sound = tree.find(".//sound[@tempo]")
    rel = path.relative_to(SRC).as_posix()
    pack = rel.split("/")[0]
    info = meta.get(rel, {})
    return {
        "id": rel.removesuffix(".musicxml"),
        "pack": pack,
        "packName": PACK_NAMES.get(pack, pack),
        "title": tree.findtext("./work/work-title") or path.stem,
        "name": info.get("name") or path.stem,
        "file": "content/morceaux/" + rel,
        "time": f'{tree.findtext(".//time/beats")}/{tree.findtext(".//time/beat-type")}',
        "fifths": int(tree.findtext(".//key/fifths") or 0),
        "tempo": int(float(sound.get("tempo"))) if sound is not None else None,
        "measures": len(measures),
        "low": min(notes),
        "high": max(notes),
        "keysNeeded": max(notes) - min(notes) + 1,
        "chords": chords,
        "difficulty": info.get("difficulty"),
        "credit": info.get("credit"),
        "titleEn": info.get("titleEn"),
    }


def main():
    meta_file = SRC / "meta.json"
    meta = json.loads(meta_file.read_text(encoding="utf-8")) if meta_file.exists() else {}
    songs = [describe(p, meta) for p in sorted(SRC.rglob("*.musicxml"))]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(songs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(songs), "morceaux dans", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
