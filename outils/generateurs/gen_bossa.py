"""Bossa nova : rythme bossa et grilles de standards, pour 37 touches."""
import sys
from pathlib import Path

from gen_exercices import Score, ev
from gen_jazz import (CYCLE, FIFTHS, build, choose, comp, degree_root, fr_name, harmony_xml,
                      parse_root, split_q, voicings, BLUE_BOSSA)


def parse_chart(chart):
    return [[tuple(c.split(":")) for c in bar.split()] for bar in chart.split("|") if bar.strip()]


def bass_notes(root):
    r = build(root, [(0, 0)], 48)
    r5 = build(root, [(-5, -3)], 48) if r[0][3] - 5 >= 48 else build(root, [(7, 4)], 48)
    return r, r5


def bossa(s, bars, words=None, tempo=None, key=None):
    """Basse 1 (2&) 3 (4&) fondamentale-quinte, accords en 3+3+2 croches avec anticipation."""
    prev = None
    for n, bar in enumerate(bars):
        chords = []
        for name, q in bar:
            root = parse_root(name)
            q, bass = split_q(q)
            r, r5 = bass_notes(root) if not bass else (build(bass, [(0, 0)], 48),) * 2
            top = max(r[0][3], r5[0][3])
            v = choose([c for c in voicings(root, q, "rootless") if min(x[3] for x in c) > top],
                       prev, 61, 55, 82)
            prev = v
            chords.append((root, q, v, r, r5, bass))
        a, b = chords[0], chords[-1]
        rh = [ev(a[2], 6, None, harmony_xml(a[0], a[1], a[5])),
              ev(b[2], 6, None, harmony_xml(b[0], b[1], b[5])) if b is not a else ev(a[2], 6),
              ev(b[2], 4)]
        if b is a:
            lh = [ev(a[3], 6), ev(a[3], 2), ev(a[4], 6), ev(a[4], 2)]
        else:
            lh = [ev(a[3], 6), ev(a[4], 2), ev(b[3], 6), ev(b[4], 2)]
        s.measure(rh, lh, key=key if n == 0 else None, words=words if n == 0 else None,
                  tempo=tempo if n == 0 else None)


def standard(title, key, chart, tempo):
    s = Score(title, divisions=4)
    s.beams = False
    bars = parse_chart(chart)
    comp(s, bars, "rootless", "1. Accords tenus (apprendre la grille)", tempo, key)
    bossa(s, bars, "2. Rythme bossa nova")
    return s


def rhythm_251():
    s = Score("Rythme bossa nova sur ii-V-I (12 tonalités)", divisions=4)
    s.beams = False
    for t in CYCLE:
        bars = [[(degree_root(t, 2, 1), "m7")], [(degree_root(t, 7, 4), "7")], [(t, "maj7")], [(t, "maj7")]]
        bossa(s, bars, f"{fr_name(t)} majeur", 120 if t == "C" else None, FIFTHS[t])
    return s


# Grilles d'après standardrepertoire.com (relues le 2026-12-02)
IPANEMA_A1 = "F:maj7 | F:maj7 | G:7#11 | G:7#11 | G:m7 | Gb:7#11 | F:maj7 | Gb:7 | "
IPANEMA_A2 = "F:maj7 | F:maj7 | G:7#11 | G:7#11 | G:m7 | Gb:7#11 | F:maj7 | F:maj7 | "
IPANEMA = (IPANEMA_A1 + IPANEMA_A2 +
           "F#:maj7 | F#:maj7 | B:7 | B:7 | F#:m7 | F#:m7 | D:7 | D:7 | "
           "G:m7 | G:m7 | Eb:7 | Eb:7 | A:m7 | D:7b9b5 | G:m7 | C:7b9b5 | " + IPANEMA_A1)

INSENSATEZ = ("D:m | D:m | C#:dim7 | C#:dim7 | C:m6 | C:m6 | G:7/B | G:7/B | "
              "Bb:maj7 | Bb:maj7 | Eb:maj7#11 | Eb:maj7#11 | E:m7b5 | A:7b9 | D:m | D:m Db:7 | "
              "C:m6 | C:m6 | B:dim7 | B:dim7 | Bb:maj7 | E:m7b5 A:7b9 | D:m | D:m Db:7 | "
              "C:m7 | F:7 | B:m7 | E:7b9 | Bb:maj7 | A:7b9 | D:m | D:m")

CORCOVADO_A = "A:m6 | A:m6 | Ab:dim7 | Ab:dim7 | G:m7 | C:7 | F:dim7 F:maj7 | F:maj7 | "
CORCOVADO = (CORCOVADO_A + "F:m7 | Bb:7 | E:m7 | A:7b13 | D:7 | D:7 | D:m7 | G:7 | " + CORCOVADO_A +
             "F:m7 | Bb:7 | E:m7 | A:m7 | D:m7 | G:7 | E:m7 | A:7 | D:m7 | G:7 | C:6")

ONE_NOTE_A = "D:m7 | Db:7 | C:m7 | B:7#11 | D:m7 | Db:7 | C:m7 | B:7#11 | F:m7 | Bb:7 | Eb:maj7 | Ab:7 | "
ONE_NOTE = (ONE_NOTE_A + "D:m7 | Db:7 | C:m7 B:7#11 | Bb:6 | "
            "Eb:m7 | Ab:7 | Db:maj7 | Db:maj7 | C#:m7 | F#:7 | B:maj7 | C:m7b5 F:7 | "
            + ONE_NOTE_A + "Db:6 | C:7 | B:maj7 | Bb:6")

MEDITACAO_A12 = ("C:6 | C:6 | B:7sus | B:7 | C:6 | C:6 | E:m7 | A:7b13 | "
                 "D:m7 | D:m7 | F:m6 | F:m6 | ")
MEDITACAO_A = MEDITACAO_A12 + "E:m7 | A:7b13 | D:m7 | G:7#5 | "
MEDITACAO = (MEDITACAO_A + MEDITACAO_A +
             "F:maj7 | F:maj7 | F:m6 | F:m6 | E:m7 | Eb:dim7 | D:m7 | G:7#5 | " +
             MEDITACAO_A12 + "E:m7 A:7b13 | D:m7 G:7 | C:6 | D:m7 G:7")

WAVE_A = ("D:maj7 | Bb:dim7 | A:m7 | D:7b9 | G:maj7 | G:m6 | F#:13 F#:7b13 | B:9 B:7b9 | "
          "E:9 | Bb:7 A:7 | D:m7 G:7 | D:m7 G:7 | ")
WAVE = (WAVE_A + WAVE_A +
        "G:m7/Bb | C:7/Bb | F:maj7/A | F:maj7/A | F:m7/Ab | Bb:7/Ab | Eb:maj7/G | A:7b9 | " + WAVE_A)

AMOR_A = ("G:m7 | C:7#5 | F:maj7 | F#:dim7 | G:m7 | G#:dim7 | A:m7 | A:m7/G | "
          "F:m7 | Bb:7#5 | Eb:maj7 | Eb:maj7 | E:m7b5 | A:7b9 | ")
AMOR = (AMOR_A + "D:maj7 | D:7b9 | " + AMOR_A + "D:maj7 | G:7 | "
        "C:maj7 | F:7 | Bb:maj7 | Bb:maj7 | B:dim7 | Bb:m6 | A:m6 | Ab:7#11 | "
        "G:7 | G:m7 A:7b9 | D:m6 | D:m6")

TRISTE = ("A:maj7 | A:maj7 | F:maj7#11 | F:maj7#11 | A:maj7 | A:maj7 | C#:m7 | F#:7b9 | "
          "B:m7 | G#:m7b5 C#:7b9 | F#:m7 | G#:7#9 | C#:maj7 | D#:m7 G#:7 | C#:maj7 F#:7 | B:m7 E:7 | "
          "A:maj7 | A:maj7 | A:m7 | D:7 | A:maj7 | A:maj7 | E:m7 | A:7 | "
          "D:maj7 | G:7 | C#:m7 F#:7 | B:7 | B:m7 | E:7 | A:m7 D:7 | A:m7 D:7 | A:m7 D:7 | A:m7 D:7")

DESAF_A = "F:maj7 | F:maj7 | G:7#11 | G:7#11 | G:m7 | C:7 | A:m7b5 | D:7b9 | "
DESAFINADO = (DESAF_A + "G:m7 | A:7b9 | D:7 | D:7b9 | G:7b9 | G:7b9 | Gb:maj7 | Gb:maj7 | "
              + DESAF_A + "G:m7 | Bb:m6 | F:maj7 | E:7#9 | A:maj7 | Bb:dim7 | B:m7 | E:7 | "
              "A:maj7 | Bb:dim7 | B:m7 | E:7 | A:maj7 | F#:m7 | B:m7 | E:7 | "
              "C:maj7 | C#:dim7 | D:m7 | G:7 | G:m7 | Eb:m6 | G:7 | C:7b9 | "
              + DESAF_A + "G:m7 | Bb:m6 | F:maj7 | D:m7 | G:7 | G:7 | Eb:7 | Eb:7 | "
              "G:7 | G:m7 C:7 | F:6 | C:7")

# Grilles relevées accord par accord dans des arrangements MIDI fournis par un contributeur
# (2026-12-03), pas dans une grille publiée. Qualités ramenées à celles du moteur (m9 -> m7, etc.).
FELICIDADE = ("C:m | C:m | Ab:9 | C:m | C:m | G:m/D | D:7b9 | G:m | "
              "F:m7 Bb:13 | Eb:maj7 | C:7b9 | F:m7 | D:m7b5 G:13 | C:m | F:m | Bb:m7 | "
              "Eb:13 | Ab:6 | G:13 | C:m | D:m7b5 G:13 | C:m7 | D:m7b5 G:13 | C:m | "
              "F:m7 Bb:7b9 | Eb:6 | Ab:13 | Eb:maj7 | Eb:maj7 | Bb:m7 | Eb:13 | Ab:maj7 | "
              "Ab:maj7 | F:m7 | Bb:13 | Eb:maj7 | Eb:maj7 | A:m7b5 | D:7b9 | G:m7 C:13 | "
              "F:m7 Bb:13 | C:m7 | C:m7/Bb | C:m6/A | Ab:maj7 | C:m7 | D:m7b5 G:7b9 | C:m7 | "
              "C:m7 | C:m | C:m | C:m | D:m7b5 G:13 | C:m | C:m | C:m | "
              "D:m7b5 G:13 | C:m | C:m | C:m | Ab:9 | C:m | C:m | C:m | Eb:maj7#11/G")
EU_PENSEI_A = "C#:m7 | B:9 | A:maj7 | G#:9 F#:9 | "
EU_PENSEI = ("C#:m | B:9 | A:maj7 | G#:9 F#:9 | " + EU_PENSEI_A * 3 +
             "C#:m7 B:9 | B:9 | A:maj7 F#:m7 | G#:9 C#:m7 | B:9 | B:9 | A:maj7 G#:9 | F#:9 G#:9 | "
             "C#:m7 | B:9 | A:maj7 | G#:9 | C#:m | B:9 | A:maj7 | F#:9 | "
             "C#:m7 | B:9 | A:maj7 | A:maj7 | F#:9 | G#:9 | B:9 | B:9 | "
             + EU_PENSEI_A + "C#:m | B:9 | A:maj7 | G#:9 F#:9 | C#:m7 | E:maj7/G#")

SONGS = [
    # (fichier, titre, armure, grille, tempo, mesures attendues)
    ("02 - Grille type Garota de Ipanema (Fa)", "Grille type Garota de Ipanema", -1, IPANEMA, 130, 40),
    ("03 - Grille type Insensatez (ré mineur)", "Grille type Insensatez", -1, INSENSATEZ, 120, 32),
    ("04 - Grille type Corcovado (Do)", "Grille type Corcovado", 0, CORCOVADO, 115, 35),
    ("05 - Grille type Samba de Uma Nota Só (Si bémol)", "Grille type Samba de Uma Nota Só", -2, ONE_NOTE, 130, 40),
    ("06 - Grille type Meditação (Do)", "Grille type Meditação", 0, MEDITACAO, 125, 56),
    ("07 - Grille type Wave (Ré)", "Grille type Wave", 2, WAVE, 120, 44),
    ("08 - Grille type O Amor em Paz - Once I Loved (ré mineur)", "Grille type O Amor em Paz", -1, AMOR, 115, 44),
    ("09 - Grille type Triste (La)", "Grille type Triste", 3, TRISTE, 130, 34),
    ("10 - Grille type Desafinado (Fa)", "Grille type Desafinado", -1, DESAFINADO, 130, 68),
]


def main():
    out = Path(sys.argv[1]) / "5 - Bossa nova"
    for old in out.glob("*.musicxml"):
        old.unlink()
    files = [("01 - Rythme bossa nova sur ii-V-I", rhythm_251())]
    for fname, title, key, chart, tempo, n in SONGS:
        assert len(parse_chart(chart)) == n, (fname, len(parse_chart(chart)), n)
        files.append((fname, standard(title, key, chart, tempo)))
    files.append(("11 - Grille type Blue Bossa, rythme bossa (do mineur)",
                  standard("Grille type Blue Bossa", -3, BLUE_BOSSA, 130)))
    files.append(("12 - Grille type A Felicidade (do mineur)",
                  standard("Grille type A Felicidade", -3, FELICIDADE, 140)))
    files.append(("13 - Grille type Eu Pensei (do dièse mineur)",
                  standard("Grille type Eu Pensei", 4, EU_PENSEI, 92)))
    assert [len(parse_chart(c)) for c in (FELICIDADE, EU_PENSEI)] == [65, 50]
    for name, s in files:
        lo, hi = s.save(out / f"{name}.musicxml")
        print(f"{name}: {len(s.measures)} mesures, MIDI {lo}-{hi}")


if __name__ == "__main__":
    main()
