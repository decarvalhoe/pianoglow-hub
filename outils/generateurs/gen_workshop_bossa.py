"""Fiches et miniatures Workshop pour le pack bossa nova."""
import sys
from pathlib import Path

from gen_workshop import thumbnail
from gen_workshop_jazz import notes

ROOT = Path(sys.argv[1])
OUT = ROOT / "Workshop" / "Bossa"
SRC = ROOT / "5 - Bossa nova"

COMMON_EN = (
    "Fits a 37-key MIDI keyboard (e.g. Akai MPK Mini Plus): every note stays between MIDI 48 and 84, "
    "no octave shifting needed, and the hands never share a note. Chord symbols are written above the staff. "
    "Bossa pattern: left hand root–fifth bass on 1 (2&) 3 (4&), right hand 4-note rootless voicings on "
    "1, 2& and 4, anticipating the next chord on 2& when there are two chords in a bar."
)
COMMON_FR = (
    "Tient sur un clavier MIDI de 37 touches (ex. Akai MPK Mini Plus) : toutes les notes restent entre MIDI 48 "
    "et 84, sans changer d'octave, et les deux mains ne jouent jamais la même note. Noms d'accords au-dessus de "
    "la portée. Rythme bossa : basse fondamentale-quinte à la main gauche sur 1 (2&) 3 (4&), voicings à 4 notes "
    "sans fondamentale à la main droite sur 1, 2& et 4, avec anticipation du deuxième accord sur le 2& quand "
    "la mesure en contient deux."
)
SERIES_EN = "Part of the series “Bossa Nova for 37 keys” (13 items)."
SERIES_FR = "Fait partie de la série « Bossa nova pour 37 touches » (13 éléments)."
GRID_EN = ("Chord changes only, no melody. Played twice: (1) held chords to learn the changes, "
           "(2) the same changes with the bossa nova rhythm. Then play the melody (from your own lead sheet) "
           "over the left-hand bass.")
GRID_FR = ("Grille d'accords seulement, sans la mélodie. Jouée deux fois : (1) accords tenus pour apprendre la "
           "grille, (2) la même grille en rythme bossa nova. Joue ensuite la mélodie (de ta propre partition) "
           "par-dessus la basse de la main gauche.")

JOBIM = "Antonio Carlos Jobim"
ITEMS = [
    ("01", "Bossa Nova Rhythm on ii-V-I – 12 keys | Rythme bossa nova | 37 keys", "Normal",
     ("Bossa Rhythm", "ii-V-I · 12 tonalités", notes(2, 5, 9, 0)),
     "Learn the bossa nova comping pattern on the ii-V-I progression in all 12 keys, before tackling the standards.",
     "Apprends le rythme d'accompagnement bossa nova sur la progression ii-V-I dans les 12 tonalités, avant "
     "d'attaquer les standards.", None),
    ("02", "The Girl from Ipanema Changes (F) – Bossa Comping | Garota de Ipanema | 37 keys", "Intermediate",
     ("Garota de Ipanema", "Grille · Fa", notes(5, 9, 0, 4)), None, None, f"{JOBIM} / Vinicius de Moraes"),
    ("03", "How Insensitive Changes (D minor) – Bossa Comping | Insensatez | 37 keys", "Normal",
     ("Insensatez", "Grille · ré mineur", notes(2, 5, 9, 0)), None, None, f"{JOBIM} / Vinicius de Moraes"),
    ("04", "Corcovado Changes (C) – Bossa Comping | Quiet Nights | 37 keys", "Normal",
     ("Corcovado", "Grille · Do", notes(9, 0, 4, 6)), None, None, JOBIM),
    ("05", "One Note Samba Changes (B♭) – Bossa Comping | Samba de Uma Nota Só | 37 keys", "Normal",
     ("One Note Samba", "Samba de Uma Nota Só", notes(2, 5, 9, 0)), None, None, f"{JOBIM} / Newton Mendonça"),
    ("06", "Meditation Changes (C) – Bossa Comping | Meditação | 37 keys", "Normal",
     ("Meditação", "Grille · Do", notes(0, 4, 7, 9)), None, None, f"{JOBIM} / Newton Mendonça"),
    ("07", "Wave Changes (D) – Bossa Comping | 37 keys", "Intermediate",
     ("Wave", "Grille · Ré", notes(2, 6, 9, 1)), None, None, JOBIM),
    ("08", "Once I Loved Changes (D minor) – Bossa Comping | O Amor em Paz | 37 keys", "Intermediate",
     ("O Amor em Paz", "Once I Loved · ré mineur", notes(7, 10, 2, 5)), None, None, f"{JOBIM} / Vinicius de Moraes"),
    ("09", "Triste Changes (A) – Bossa Comping | 37 keys", "Intermediate",
     ("Triste", "Grille · La", notes(9, 1, 4, 8)), None, None, JOBIM),
    ("10", "Desafinado Changes (F) – Bossa Comping | 37 keys", "Hard",
     ("Desafinado", "Grille · Fa", notes(5, 9, 0, 4)), None, None, f"{JOBIM} / Newton Mendonça"),
    ("11", "Blue Bossa Changes (C minor) – Bossa Rhythm | 37 keys", "Normal",
     ("Blue Bossa", "Rythme bossa · do mineur", notes(0, 3, 7, 10)), None, None, "Kenny Dorham"),
    ("12", "A Felicidade Changes (C minor) – Bossa Comping | 37 keys", "Intermediate",
     ("A Felicidade", "Grille · do mineur", notes(0, 3, 7, 2)), None, None, f"{JOBIM} / Vinicius de Moraes"),
    ("13", "Eu Pensei Changes (C♯ minor) – Bossa Comping | 37 keys", "Normal",
     ("Eu Pensei", "Grille · do♯ mineur", notes(1, 4, 8, 3)), None, None, "Pedro Mizutani / Skinshape"),
]


def main():
    files = {p.name[:2]: p for p in SRC.glob("*.musicxml")}
    for num, title, diff, (big, sub, lit), en, fr, credit in ITEMS:
        assert len(title) <= 128, title
        f = files[num]
        cr_en = f"Original tune by {credit}. " if credit else ""
        cr_fr = f"Morceau original : {credit}. " if credit else ""
        desc = (f"[h1]{title.split(' | ')[0]}[/h1]\n{cr_en}{en or GRID_EN}\n\n{COMMON_EN}\n\n{SERIES_EN}\n\n"
                f"[h1]{f.stem[5:]}[/h1]\n{cr_fr}{fr or GRID_FR}\n\n{COMMON_FR}\n\n{SERIES_FR}")
        thumbnail(OUT / "miniatures" / f"B{num}.png", "Bossa nova · 37 keys", big, sub, lit,
                  "PianoGlow · MusicXML · chord symbols")
        (OUT / "fiches").mkdir(parents=True, exist_ok=True)
        (OUT / "fiches" / f"B{num}.txt").write_text(
            f"FICHIER     : 5 - Bossa nova/{f.name}\nMINIATURE   : miniatures/B{num}.png\nDIFFICULTÉ  : {diff}\n"
            f"TITRE       : {title}\n\nDESCRIPTION :\n{desc}\n", encoding="utf-8")
    print(len(ITEMS), "fiches bossa")


if __name__ == "__main__":
    main()
