"""Fiches et miniatures Workshop pour le pack jazz."""
import sys
from pathlib import Path

from gen_workshop import thumbnail

ROOT = Path(sys.argv[1])
OUT = ROOT / "Workshop" / "Jazz"
JAZZ = ROOT / "4 - Jazz"

COMMON_EN = (
    "Fits a 37-key MIDI keyboard (e.g. Akai MPK Mini Plus): every note stays between MIDI 48 and 84, "
    "no octave shifting needed, and the hands never share a note. Chord symbols are written above the staff. "
    "Note: PianoGlow currently plays swing eighths straight — keep the metronome on and feel the swing yourself."
)
COMMON_FR = (
    "Tient sur un clavier MIDI de 37 touches (ex. Akai MPK Mini Plus) : toutes les notes restent entre MIDI 48 "
    "et 84, sans changer d'octave, et les deux mains ne jouent jamais la même note. Noms d'accords au-dessus de "
    "la portée. À noter : PianoGlow joue actuellement le swing en croches droites — garde le métronome et "
    "pense le swing toi-même."
)
SERIES_EN = "Part of the series “Jazz for 37 keys” (16 items: voicings, ii-V-I, blues, and standard chord changes)."
SERIES_FR = "Fait partie de la série « Jazz pour 37 touches » (16 éléments : voicings, ii-V-I, blues et grilles de standards)."
GRID_EN = ("Chord changes only, no melody. Played twice: (1) left-hand shells (root + 3rd or 7th) with right-hand "
           "guide tones, (2) left-hand root with right-hand rootless voicings, with smooth voice leading. "
           "Learn the changes here, then play the melody (from your own lead sheet) over the shells.")
GRID_FR = ("Grille d'accords seulement, sans la mélodie. Jouée deux fois : (1) « shells » à la main gauche "
           "(fondamentale + 3ce ou 7e) et notes guides à la main droite, (2) fondamentale à la main gauche et "
           "voicings sans fondamentale à la main droite, enchaînés au plus près. Apprends la grille ici, puis joue "
           "la mélodie (de ta propre partition) par-dessus les shells.")


def notes(*pcs):
    return {m for m in range(24) if m % 12 in pcs}


# (fichier, titre, difficulté, miniature (gros titre, sous-titre, notes allumées), texte EN, texte FR)
ITEMS = [
    ("01", "7th-Chord Arpeggios – 12 keys | Arpèges de septième | Jazz 37 keys", "Normal",
     ("7th Chords", "Arpèges de septième", notes(0, 4, 7, 11)),
     "maj7, 7, m7 and m7♭5 arpeggios on every root around the cycle of fourths (C F B♭ E♭ …), right hand over a "
     "left-hand root. The four chord types behind almost every jazz standard.",
     "Arpèges maj7, 7, m7 et m7♭5 sur chaque fondamentale, dans l'ordre du cycle des quartes (Do Fa Si♭ Mi♭ …), "
     "main droite sur la fondamentale à la main gauche. Les quatre accords derrière presque tous les standards."),
    ("02", "ii-V-I Major – Shells & Guide Tones, 12 keys | ii-V-I shells | Jazz 37 keys", "Normal",
     ("ii-V-I Shells", "Shells et notes guides", notes(2, 0, 5)),
     "The most important progression in jazz in all 12 keys. Left hand plays shells (root + 7th or 3rd), "
     "right hand plays the missing guide tone, so you hear the 3rd → 7th line that defines the harmony.",
     "La progression la plus importante du jazz dans les 12 tonalités. La main gauche joue les shells "
     "(fondamentale + 7e ou 3ce), la main droite la note guide qui manque : on entend la ligne 3ce → 7e qui "
     "définit l'harmonie."),
    ("03", "ii-V-I Major – Rootless Voicings, 12 keys | Voicings sans fondamentale | Jazz 37 keys", "Intermediate",
     ("ii-V-I Rootless", "Voicings sans fondamentale", notes(0, 4, 5, 9)),
     "Bill Evans–style 4-note rootless voicings (3-5-7-9 / 7-9-3-13) in the right hand over a left-hand root, "
     "in all 12 keys, chosen for the smoothest voice leading.",
     "Voicings à 4 notes sans fondamentale, façon Bill Evans (3-5-7-9 / 7-9-3-13), à la main droite sur la "
     "fondamentale à la main gauche, dans les 12 tonalités, enchaînés au plus près."),
    ("04", "ii-V-i Minor – Rootless Voicings, 12 keys | ii-V-i mineur | Jazz 37 keys", "Intermediate",
     ("ii-V-i Minor", "ii-V-i mineur", notes(0, 2, 5, 8)),
     "m7♭5 → 7♭9 → m6 in all 12 minor keys, rootless voicings over a left-hand root.",
     "m7♭5 → 7♭9 → m6 dans les 12 tonalités mineures, voicings sans fondamentale sur la fondamentale à la main gauche."),
    ("05", "Blues Scale – 12 keys | Gamme blues | Jazz 37 keys", "Beginner",
     ("Blues Scale", "Gamme blues", notes(0, 3, 5, 6, 7, 10)),
     "The blues scale (1 ♭3 4 ♭5 5 ♭7) up and down in all 12 keys — the first tool for improvising.",
     "La gamme blues (1 ♭3 4 ♭5 5 ♭7) montante et descendante dans les 12 tonalités : le premier outil pour improviser."),
    ("06", "Jazz Blues in F – Changes & Voicings | Blues jazz en Fa | Jazz 37 keys", "Normal",
     ("Jazz Blues in F", "Grille blues jazz en Fa", notes(5, 9, 0, 3)), None, None),
    ("07", "Jazz Blues in B♭ – Changes & Voicings | Blues jazz en Si♭ | Jazz 37 keys", "Normal",
     ("Jazz Blues in B♭", "Grille blues jazz en Si♭", notes(10, 2, 5, 8)), None, None),
    ("08", "Autumn Leaves Changes (G minor) – Comping Study | Jazz 37 keys", "Intermediate",
     ("Autumn Leaves", "Grille · sol mineur", notes(7, 10, 2, 4)), None, None),
    ("09", "Rhythm Changes, A Section (B♭) – Comping Study | Jazz 37 keys", "Hard",
     ("Rhythm Changes", "Section A · Si♭", notes(10, 2, 5, 9)), None, None),
    ("10", "All the Things You Are Changes, A Section – Comping Study | Jazz 37 keys", "Intermediate",
     ("All the Things", "Grille · section A", notes(5, 8, 0, 3)), None, None),
    ("11", "Blue Bossa Changes (C minor) – Comping Study | Jazz 37 keys", "Normal",
     ("Blue Bossa", "Grille · do mineur", notes(0, 3, 7, 10)), None, None),
    ("12", "Fly Me to the Moon Changes (C) – Comping Study | Jazz 37 keys", "Normal",
     ("Fly Me to the Moon", "Grille · Do", notes(9, 0, 4, 7)), None, None),
    ("13", "Satin Doll Changes (C) – Comping Study | Jazz 37 keys", "Intermediate",
     ("Satin Doll", "Grille · Do", notes(2, 5, 9, 0)), None, None),
    ("14", "Take the A Train Changes (C) – Comping Study | Jazz 37 keys", "Normal",
     ("Take the A Train", "Grille · Do", notes(2, 6, 9, 0)), None, None),
    ("15", "Take Five Changes (E♭ minor, 5/4) – Comping Study | Jazz 37 keys", "Intermediate",
     ("Take Five", "Grille 5/4 · mi♭ mineur", notes(3, 6, 10, 1)),
     "Original tune by Paul Desmond. Chord changes only, no melody, in 5/4: each bar is split 3 + 2 beats. "
     "Played twice: (1) left-hand shells with right-hand guide tones, (2) left-hand root with right-hand "
     "rootless voicings. Learn the changes here, then play the melody (from your own lead sheet) over them.",
     "Morceau original : Paul Desmond. Grille d'accords seulement, sans la mélodie, en 5/4 : chaque mesure est "
     "coupée en 3 + 2 temps. Jouée deux fois : (1) shells à la main gauche et notes guides à la main droite, "
     "(2) fondamentale à la main gauche et voicings sans fondamentale à la main droite. Apprends la grille ici, "
     "puis joue la mélodie (de ta propre partition) par-dessus."),
    ("16", "Watermelon Man Changes (F) – Comping Study | Jazz 37 keys", "Beginner",
     ("Watermelon Man", "Grille · Fa", notes(5, 9, 3, 8)),
     "Original tune by Herbie Hancock (also on the album Head Hunters). 16-bar blues with F7♯9, B♭9 and C9, "
     "even eighths. " + GRID_EN,
     "Morceau original : Herbie Hancock (repris sur l'album Head Hunters). Blues de 16 mesures avec F7♯9, B♭9 "
     "et C9, croches droites. " + GRID_FR),
]


def main():
    files = {p.name[:2]: p for p in JAZZ.glob("*.musicxml")}
    rows = []
    for num, title, diff, (big, sub, lit), en, fr in ITEMS:
        assert len(title) <= 128, title
        f = files[num]
        en, fr = en or GRID_EN, fr or GRID_FR
        name_en = title.split(" | ")[0]
        desc = (f"[h1]{name_en}[/h1]\n{en}\n\n{COMMON_EN}\n\n{SERIES_EN}\n\n"
                f"[h1]{f.stem[5:]}[/h1]\n{fr}\n\n{COMMON_FR}\n\n{SERIES_FR}")
        thumbnail(OUT / "miniatures" / f"J{num}.png", "Jazz · 37 keys", big, sub, lit,
                  "PianoGlow · MusicXML · chord symbols")
        (OUT / "fiches").mkdir(parents=True, exist_ok=True)
        (OUT / "fiches" / f"J{num}.txt").write_text(
            f"FICHIER     : 4 - Jazz/{f.name}\nMINIATURE   : miniatures/J{num}.png\nDIFFICULTÉ  : {diff}\n"
            f"TITRE       : {title}\n\nDESCRIPTION :\n{desc}\n", encoding="utf-8")
        rows.append(num)
    print(len(rows), "fiches jazz")


if __name__ == "__main__":
    main()
