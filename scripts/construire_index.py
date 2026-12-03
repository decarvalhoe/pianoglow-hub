"""Construit data/morceaux.json à partir des .musicxml et .mid de content/morceaux/.

Usage : python scripts/construire_index.py
"""
import json
import math
import struct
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


def read_midi(path):
    """Notes, mesure, armure, tempo et durée d'un fichier MIDI (sans dépendance)."""
    b = path.read_bytes()
    div = struct.unpack(">H", b[12:14])[0]
    i, notes, end, info = 14, [], 0, {"time": "4/4", "fifths": 0, "tempo": None, "title": None}
    while i < len(b):
        size = struct.unpack(">I", b[i + 4:i + 8])[0]
        j, stop, tick, status = i + 8, i + 8 + size, 0, None
        i = stop
        while j < stop:
            delta, j = vlq(b, j)
            tick += delta
            if b[j] == 0xFF:
                kind, (length, j) = b[j + 1], vlq(b, j + 2)
                data, j = b[j:j + length], j + length
                if kind == 0x03 and info["title"] is None:
                    info["title"] = data.decode("utf-8", "replace")
                elif kind == 0x58:
                    info["time"] = f"{data[0]}/{2 ** data[1]}"
                elif kind == 0x59:
                    info["fifths"] = struct.unpack("b", data[:1])[0]
                elif kind == 0x51 and info["tempo"] is None:
                    info["tempo"] = round(60_000_000 / int.from_bytes(data, "big"))
                continue
            if b[j] in (0xF0, 0xF7):
                length, j = vlq(b, j + 1)
                j += length
                continue
            if b[j] & 0x80:
                status, j = b[j], j + 1
            if status & 0xF0 in (0xC0, 0xD0):
                j += 1
                continue
            if status & 0xF0 == 0x90 and b[j + 1] > 0:
                notes.append(b[j])
            j += 2
            end = max(end, tick)
    beats, unit = map(int, info["time"].split("/"))
    info["measures"] = math.ceil(end / (div * beats * 4 / unit) - 0.01)
    return notes, info


def vlq(b, i):
    value = 0
    while True:
        value, i = (value << 7) | (b[i] & 0x7F), i + 1
        if b[i - 1] < 0x80:
            return value, i


def describe(path, meta):
    rel = path.relative_to(SRC).as_posix()
    pack = rel.split("/")[0]
    info = meta.get(rel, {})
    chords = []
    if path.suffix == ".mid":
        notes, m = read_midi(path)
        head = {"format": "MIDI", "title": info.get("name") or m["title"] or path.stem,
                "time": m["time"], "fifths": m["fifths"], "tempo": m["tempo"], "measures": m["measures"]}
    else:
        tree = ET.parse(path).getroot()
        notes = [midi(p) for p in tree.iter("pitch")]
        for h in tree.iter("harmony"):
            c = chord_name(h)
            if c not in chords:
                chords.append(c)
        sound = tree.find(".//sound[@tempo]")
        head = {
            "format": "MusicXML",
            "title": tree.findtext("./work/work-title") or path.stem,
            "time": f'{tree.findtext(".//time/beats")}/{tree.findtext(".//time/beat-type")}',
            "fifths": int(tree.findtext(".//key/fifths") or 0),
            "tempo": int(float(sound.get("tempo"))) if sound is not None else None,
            "measures": len(tree.findall("./part/measure")),
        }
    return {
        "id": rel.removesuffix(path.suffix),
        "pack": pack,
        "packName": PACK_NAMES.get(pack, pack),
        "title": head["title"],
        "name": info.get("name") or path.stem,
        "file": "content/morceaux/" + rel,
        "format": head["format"],
        "time": head["time"],
        "fifths": head["fifths"],
        "tempo": head["tempo"],
        "measures": head["measures"],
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
    files = sorted(p for p in SRC.rglob("*") if p.suffix in (".musicxml", ".mid"))
    songs = [describe(p, meta) for p in files]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(songs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(songs), "morceaux dans", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
