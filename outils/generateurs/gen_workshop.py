"""Prépare miniatures et fiches de publication Workshop pour les exercices PianoGlow."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONT = "C:/Windows/Fonts/segoeuib.ttf"
FONT_L = "C:/Windows/Fonts/segoeui.ttf"

PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
EN_ACC = {-1: "♭", 0: "", 1: "♯"}
FR = {"C": "Do", "D": "Ré", "E": "Mi", "F": "Fa", "G": "Sol", "A": "La", "B": "Si"}
FR_ACC = {-1: " bémol", 0: "", 1: " dièse"}

MAJOR = [("C", 0, "Beginner"), ("G", 0, "Beginner"), ("D", 0, "Normal"), ("A", 0, "Normal"),
         ("E", 0, "Normal"), ("B", 0, "Intermediate"), ("F", 1, "Intermediate"), ("D", -1, "Intermediate"),
         ("A", -1, "Intermediate"), ("E", -1, "Normal"), ("B", -1, "Normal"), ("F", 0, "Beginner")]
MINOR = [("A", 0, "Beginner"), ("E", 0, "Beginner"), ("B", 0, "Normal"), ("F", 1, "Intermediate"),
         ("C", 1, "Intermediate"), ("G", 1, "Intermediate"), ("E", -1, "Intermediate"), ("B", -1, "Intermediate"),
         ("F", 0, "Normal"), ("C", 0, "Normal"), ("G", 0, "Normal"), ("D", 0, "Beginner")]
STOPS = [(0x00, 0x33, 0xFF), (0x99, 0x33, 0xFF), (0xFF, 0x00, 0x80)]


def lerp(t):
    a, b = (STOPS[0], STOPS[1]) if t < .5 else (STOPS[1], STOPS[2])
    t = t * 2 if t < .5 else (t - .5) * 2
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def font(size, bold=True):
    return ImageFont.truetype(FONT if bold else FONT_L, size)


def thumbnail(path, kicker, big, sub, lit, footer):
    W = H = 512
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(10 + 14 * k), int(10 + 4 * k), int(32 + 30 * k)))
    d.rectangle([0, 0, W, 6], fill=None)
    for x in range(W):
        d.line([(x, 0), (x, 5)], fill=lerp(x / W))
    d.text((32, 30), kicker, font=font(22, False), fill=(190, 190, 230))
    size = 84
    while d.textlength(big, font=font(size)) > W - 64:
        size -= 4
    d.text((32, 64), big, font=font(size), fill="white")
    d.text((32, 64 + size + 14), sub, font=font(30, False), fill=(215, 205, 255))

    # Clavier de 2 octaves (14 touches blanches) avec notes allumées
    kx, ky, kw, kh = 32, 300, (W - 64) / 14, 150
    whites = [0, 2, 4, 5, 7, 9, 11]
    for i in range(14):
        midi = (i // 7) * 12 + whites[i % 7]
        x0 = kx + i * kw
        on = midi in lit
        fill = lerp(i / 13) if on else (235, 235, 245)
        d.rounded_rectangle([x0 + 2, ky, x0 + kw - 2, ky + kh], radius=6, fill=fill)
    for i in range(14):
        if i % 7 in (2, 6):
            continue
        midi = (i // 7) * 12 + whites[i % 7] + 1
        if i == 13:
            continue
        x0 = kx + (i + 1) * kw - kw * .32
        on = midi in lit
        fill = lerp((i + .5) / 13) if on else (25, 22, 40)
        d.rounded_rectangle([x0, ky, x0 + kw * .64, ky + kh * .62], radius=4, fill=fill,
                            outline=(255, 255, 255) if on else None, width=2 if on else 0)
    d.text((32, H - 46), footer, font=font(20, False), fill=(170, 170, 210))
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, optimize=True)


def keyset(pc, semis):
    base = pc  # première octave du dessin
    return {base + s for s in semis} | {base + s + 12 for s in semis if base + s + 12 < 24}


COMMON_EN = (
    "Fits a 37-key MIDI keyboard (e.g. Akai MPK Mini Plus): every note stays between MIDI 48 and 84, "
    "no octave shifting needed. Standard fingerings are written above the notes. Tempo: quarter = 60 — "
    "use loop and wait mode, then raise the tempo once it's clean."
)
COMMON_FR = (
    "Tient sur un clavier MIDI de 37 touches (ex. Akai MPK Mini Plus) : toutes les notes restent entre "
    "MIDI 48 et 84, sans changer d'octave. Doigtés standards notés au-dessus des notes. Tempo : noire = 60 — "
    "travaille en boucle avec le mode attente, puis accélère quand c'est propre."
)
SERIES_EN = "Part of the series “Scales & Arpeggios for 37 keys” (26 items: warm-ups + all 24 major/minor keys)."
SERIES_FR = "Fait partie de la série « Gammes & arpèges pour 37 touches » (26 éléments : échauffements + les 24 tonalités)."


def key_item(letter, alt, mode, diff):
    en = f"{letter}{EN_ACC[alt]} {'major' if mode == 'maj' else 'minor'}"
    fr = f"{FR[letter]}{FR_ACC[alt]} {'majeur' if mode == 'maj' else 'mineur'}"
    scale_type_en = "" if mode == "maj" else " (harmonic)"
    scale_type_fr = "" if mode == "maj" else " (harmonique)"
    title = f"{en} – Scale, Arpeggio & Chords | {fr} | 37 keys"
    desc = (
        f"[h1]{en} — scale{scale_type_en}, arpeggio, chord inversions[/h1]\n"
        "19 bars, step by step:\n[list]\n"
        f"[*]Scale{scale_type_en}: right hand → left hand → hands together\n"
        "[*]Arpeggio: right hand → left hand → hands together\n"
        "[*]Triad and inversions: right hand → left hand\n[/list]\n"
        f"{COMMON_EN}\n\n{SERIES_EN}\n\n"
        f"[h1]{fr} — gamme{scale_type_fr}, arpège, renversements[/h1]\n"
        "19 mesures, étape par étape :\n[list]\n"
        f"[*]Gamme{scale_type_fr} : main droite → main gauche → mains ensemble\n"
        "[*]Arpège : main droite → main gauche → mains ensemble\n"
        "[*]Accord et renversements : main droite → main gauche\n[/list]\n"
        f"{COMMON_FR}\n\n{SERIES_FR}"
    )
    pc = (PC[letter] + alt) % 12
    semis = [0, 2, 4, 5, 7, 9, 11] if mode == "maj" else [0, 2, 3, 5, 7, 8, 11]
    lit = {(pc + s) % 12 for s in semis}
    lit = {m for m in range(24) if m % 12 in lit}
    kicker = "Scales & Arpeggios · 37 keys"
    return title, desc, diff, (kicker, en, fr, lit)



def main():
    ROOT = Path(sys.argv[1])
    OUT = ROOT / "Workshop"
    items = []
    # Échauffements
    five_title = "5-Finger Positions – all 12 keys | Positions des 5 doigts | 37 keys"
    five_desc = (
        "[h1]5-finger positions in all 12 major keys[/h1]\n"
        "Hands together, up and down the first five notes of each key, around the circle of fifths "
        "(C G D A E B F♯ D♭ A♭ E♭ B♭ F). The key signature changes for every key. A daily warm-up.\n\n"
        f"{COMMON_EN}\n\n{SERIES_EN}\n\n"
        "[h1]Positions des 5 doigts dans les 12 tonalités majeures[/h1]\n"
        "Mains ensemble, on monte et descend les cinq premières notes de chaque tonalité, dans l'ordre du "
        "cycle des quintes. L'armure change à chaque tonalité. Échauffement quotidien.\n\n"
        f"{COMMON_FR}\n\n{SERIES_FR}"
    )
    items.append(("1 - Echauffement/01 - Positions des cinq doigts.musicxml", five_title, five_desc, "Beginner",
                  ("Warm-up · 37 keys", "5-Finger", "Positions des 5 doigts", {0, 2, 4, 5, 7, 12, 14, 16, 17, 19})))
    hanon_title = "Hanon No. 1 (37-key edition) | Hanon n°1 | 37 keys"
    hanon_desc = (
        "[h1]Hanon – The Virtuoso Pianist, Exercise No. 1[/h1]\n"
        "C.-L. Hanon's classic finger-independence exercise (public domain, 1873), shortened to one octave up and "
        "back down so it fits 37 keys. 16th notes in 2/4, hands an octave apart.\n\n"
        f"{COMMON_EN}\n\n{SERIES_EN}\n\n"
        "[h1]Hanon – Le Pianiste virtuose, exercice n°1[/h1]\n"
        "L'exercice classique d'indépendance des doigts de C.-L. Hanon (domaine public, 1873), raccourci à une "
        "octave de montée et de descente pour tenir sur 37 touches. Doubles croches en 2/4, mains à l'octave.\n\n"
        f"{COMMON_FR}\n\n{SERIES_FR}"
    )
    items.append(("1 - Echauffement/02 - Hanon n°1.musicxml", hanon_title, hanon_desc, "Normal",
                  ("Warm-up · 37 keys", "Hanon No. 1", "Le Pianiste virtuose", {0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19, 21})))

    src = {p.name.split(" - ", 1)[0] + p.parent.name[0]: p for p in ROOT.rglob("*.musicxml")}
    for folder, keys, mode in (("2", MAJOR, "maj"), ("3", MINOR, "min")):
        for i, (letter, alt, diff) in enumerate(keys, 1):
            f = src[f"{i:02d}{folder}"]
            title, desc, diff, thumb = key_item(letter, alt, mode, diff)
            items.append((str(f.relative_to(ROOT)).replace("\\", "/"), title, desc, diff, thumb))

    guide = ["# Publication Workshop — Gammes & arpèges pour 37 touches", "",
             "Une fiche par élément dans `fiches/`, une miniature 512×512 dans `miniatures/`.", ""]
    for n, (rel, title, desc, diff, (kicker, big, sub, lit)) in enumerate(items, 1):
        tag = f"{n:02d}"
        thumbnail(OUT / "miniatures" / f"{tag}.png", kicker, big, sub, lit, "PianoGlow · MusicXML · fingerings")
        assert len(title) <= 128, title
        (OUT / "fiches").mkdir(parents=True, exist_ok=True)
        (OUT / "fiches" / f"{tag}.txt").write_text(
            f"FICHIER     : {rel}\nMINIATURE   : miniatures/{tag}.png\nDIFFICULTÉ  : {diff}\n"
            f"TITRE       : {title}\n\nDESCRIPTION :\n{desc}\n", encoding="utf-8")
        guide.append(f"| {tag} | {diff} | {title} |")
    print(len(items), "fiches")


if __name__ == "__main__":
    main()
