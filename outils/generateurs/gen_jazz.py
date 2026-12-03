"""Exercices de jazz (voicings, ii-V-I, grilles de standards) pour 37 touches."""
import sys
from pathlib import Path

from gen_exercices import Score, ev, spell, LETTERS, NAT_PC, FR, ACC_FR

# qualité: (rootless A, rootless B, shells, kind MusicXML, texte, degrés ajoutés)
Q = {
    "maj7": ([(4, 2), (7, 4), (11, 6), (14, 8)], [(11, 6), (14, 8), (16, 9), (19, 11)],
             [[(0, 0), (11, 6)], [(0, 0), (4, 2)]], "major-seventh", "maj7", ""),
    "m7": ([(3, 2), (7, 4), (10, 6), (14, 8)], [(10, 6), (14, 8), (15, 9), (19, 11)],
           [[(0, 0), (10, 6)], [(0, 0), (3, 2)]], "minor-seventh", "m7", ""),
    "7": ([(4, 2), (9, 5), (10, 6), (14, 8)], [(10, 6), (14, 8), (16, 9), (21, 12)],
          [[(0, 0), (10, 6)], [(0, 0), (4, 2)]], "dominant", "7", ""),
    "m7b5": ([(3, 2), (6, 4), (10, 6), (12, 7)], [(10, 6), (12, 7), (15, 9), (18, 11)],
             [[(0, 0), (10, 6)], [(0, 0), (3, 2)]], "half-diminished", "m7b5", ""),
    "7b9": ([(4, 2), (8, 5), (10, 6), (13, 8)], [(10, 6), (13, 8), (16, 9), (20, 12)],
            [[(0, 0), (10, 6)], [(0, 0), (4, 2)]], "dominant", "7b9",
            "<degree><degree-value>9</degree-value><degree-alter>-1</degree-alter><degree-type>add</degree-type></degree>"),
    "m6": ([(3, 2), (7, 4), (9, 5), (14, 8)], [(9, 5), (14, 8), (15, 9), (19, 11)],
           [[(0, 0), (9, 5)], [(0, 0), (3, 2)]], "minor-sixth", "m6", ""),
    "dim7": ([(3, 2), (6, 4), (9, 5), (12, 7)], [(9, 5), (12, 7), (15, 9), (18, 11)],
             [[(0, 0), (9, 5)], [(0, 0), (3, 2)]], "diminished-seventh", "dim7", ""),
}

DOM_SHELLS = [[(0, 0), (10, 6)], [(0, 0), (4, 2)]]
Q.update({
    "6": ([(4, 2), (7, 4), (9, 5), (14, 8)], [(9, 5), (14, 8), (16, 9), (19, 11)],
          [[(0, 0), (9, 5)], [(0, 0), (4, 2)]], "major-sixth", "6", ""),
    "m": ([(3, 2), (7, 4), (12, 7), (14, 8)], [(7, 4), (12, 7), (14, 8), (15, 9)],
          [[(0, 0), (7, 4)], [(0, 0), (3, 2)]], "minor", "m", ""),
    "9": (Q["7"][0], Q["7"][1], DOM_SHELLS, "dominant-ninth", "9", ""),
    "13": (Q["7"][0], Q["7"][1], DOM_SHELLS, "dominant-13th", "13", ""),
    "7#11": ([(4, 2), (6, 3), (10, 6), (14, 8)], [(10, 6), (14, 8), (16, 9), (18, 10)],
             DOM_SHELLS, "dominant", "7#11", "<degree><degree-value>11</degree-value><degree-alter>1</degree-alter><degree-type>add</degree-type></degree>"),
    "7b13": ([(4, 2), (8, 5), (10, 6), (14, 8)], [(10, 6), (14, 8), (16, 9), (20, 12)],
             DOM_SHELLS, "dominant", "7b13", "<degree><degree-value>13</degree-value><degree-alter>-1</degree-alter><degree-type>add</degree-type></degree>"),
    "7#5": ([(4, 2), (8, 4), (10, 6), (14, 8)], [(10, 6), (14, 8), (16, 9), (20, 11)],
            DOM_SHELLS, "augmented-seventh", "7#5", ""),
    "7#9": ([(4, 2), (9, 5), (10, 6), (15, 8)], [(10, 6), (15, 8), (16, 9), (20, 12)],
            DOM_SHELLS, "dominant", "7#9", "<degree><degree-value>9</degree-value><degree-alter>1</degree-alter><degree-type>add</degree-type></degree>"),
    "7b9b5": ([(4, 2), (6, 4), (10, 6), (13, 8)], [(10, 6), (13, 8), (16, 9), (18, 11)],
              DOM_SHELLS, "dominant", "7b9b5", "<degree><degree-value>9</degree-value><degree-alter>-1</degree-alter><degree-type>add</degree-type></degree><degree><degree-value>5</degree-value><degree-alter>-1</degree-alter><degree-type>alter</degree-type></degree>"),
    "7sus": ([(5, 3), (7, 4), (10, 6), (14, 8)], [(10, 6), (14, 8), (17, 10), (19, 11)],
             [[(0, 0), (10, 6)], [(0, 0), (5, 3)]], "suspended-fourth", "7sus", "<degree><degree-value>7</degree-value><degree-alter>-1</degree-alter><degree-type>add</degree-type></degree>"),
    "maj7#11": ([(4, 2), (6, 3), (11, 6), (14, 8)], [(11, 6), (14, 8), (16, 9), (18, 10)],
                Q["maj7"][2], "major-seventh", "maj7#11", "<degree><degree-value>11</degree-value><degree-alter>1</degree-alter><degree-type>add</degree-type></degree>"),
})


def split_q(q):
    """'7/B' -> ('7', ('B', 0)) ; '7' -> ('7', None)."""
    if "/" in q:
        q, bass = q.split("/")
        return q, parse_root(bass)
    return q, None


def parse_root(name):
    step, rest = name[0], name[1:]
    return step, {"": 0, "b": -1, "#": 1}[rest]


def build(root, offsets, base_midi):
    step, alt = root
    pc = (NAT_PC[step] + alt) % 12
    tonic = base_midi + (pc - base_midi) % 12
    return spell(step, alt, tonic, [o[0] for o in offsets], [o[1] for o in offsets])


def harmony_xml(root, q, bass=None):
    step, alt = root
    kind, text, degree = Q[q][3], Q[q][4], Q[q][5]
    a = f"<root-alter>{alt}</root-alter>" if alt else ""
    b = ""
    if bass:
        ba = f"<bass-alter>{bass[1]}</bass-alter>" if bass[1] else ""
        b = f"<bass><bass-step>{bass[0]}</bass-step>{ba}</bass>"
    return (f"<harmony><root><root-step>{step}</root-step>{a}</root>"
            f'<kind text="{text}">{kind}</kind>{b}{degree}</harmony>')


def dist(a, b):
    if b is None:
        return 0
    a, b = sorted(n[3] for n in a), sorted(n[3] for n in b)
    return sum(abs(x - y) for x, y in zip(a, b)) + 3 * abs(len(a) - len(b))


def choose(cands, prev, target, lo, hi):
    ok = [c for c in cands if min(n[3] for n in c) >= lo and max(n[3] for n in c) <= hi]
    if prev is None:
        return min(ok, key=lambda c: abs(min(n[3] for n in c) - target))
    return min(ok, key=lambda c: (dist(c, prev), abs(min(n[3] for n in c) - target)))


def voicings(root, q, kind):
    """Candidats sur plusieurs octaves."""
    forms = [Q[q][0], Q[q][1]] if kind == "rootless" else Q[q][2]
    return [build(root, f, base) for f in forms for base in range(36, 80, 12)]


def guide_cands(root, q):
    offs = Q[q][0] + Q[q][1]
    third = next((o for o in offs if o[1] == 2), None) or next(o for o in offs if o[1] == 3)
    seventh = next((o for o in offs if o[1] % 7 == 6), None) or next(
        (o for o in offs if o[1] % 7 == 5), None) or next(o for o in offs if o[1] % 7 == 4)
    return [build(root, [o], base) for o in (third, seventh) for base in range(48, 84, 12)]


def comp(s, bars, mode, title_words=None, tempo=None, key=None):
    """bars: liste de mesures, chaque mesure = liste de (racine, qualité)."""
    prev_r = prev_l = None
    first = True
    for bar in bars:
        if s.beats == 5:  # 5/4 : 3 + 2 temps, accord rejoué si un seul par mesure
            bar = bar if len(bar) == 2 else bar * 2
            durs = [3 * s.div, 2 * s.div]
        else:
            durs = [s.beats * s.div // len(bar)] * len(bar)
        rh, lh = [], []
        for (name, q), dur in zip(bar, durs):
            root = parse_root(name)
            q, bass = split_q(q)
            h = harmony_xml(root, q, bass)
            if mode == "shell" and bass:
                l = choose([build(bass, [(0, 0)], b) for b in (36, 48)], None, 50, 48, 59)
                used = {n[3] % 12 for n in l}
                r = choose([c for c in guide_cands(root, q) if c[0][3] % 12 not in used], prev_r, 65, 60, 79)
            elif mode == "shell":
                l = choose(voicings(root, q, "shell"), prev_l, 50, 48, 66)
                used = {n[3] % 12 for n in l}
                r = choose([c for c in guide_cands(root, q) if c[0][3] % 12 not in used], prev_r, 65, 60, 79)
            else:
                l = choose([build(bass or root, [(0, 0)], b) for b in (36, 48)], None, 50, 48, 59)
                top = max(n[3] for n in l)
                r = choose([c for c in voicings(root, q, "rootless") if min(n[3] for n in c) > top],
                           prev_r, 61, 55, 82)
            prev_l, prev_r = l, r
            rh.append(ev(r, dur, None, h))
            lh.append(ev(l, dur, None))
        s.measure(rh, lh, key=key if first else None, words=title_words if first else None,
                  tempo=tempo if first else None)
        first = False


CYCLE = ["C", "F", "Bb", "Eb", "Ab", "Db", "F#", "B", "E", "A", "D", "G"]
FIFTHS = {"C": 0, "F": -1, "Bb": -2, "Eb": -3, "Ab": -4, "Db": -5, "F#": 6, "B": 5, "E": 4, "A": 3, "D": 2, "G": 1}
MIN_FIFTHS = {"C": -3, "F": -4, "Bb": -5, "Eb": -6, "Ab": 5, "Db": 4, "F#": 3, "B": 2, "E": 1, "A": 0, "D": -1, "G": -2}
MIN_NAME = {"Ab": "G#", "Db": "C#"}  # tonalités mineures usuelles


def degree_root(tonic, semis, deg):
    step, alt = parse_root(tonic)
    n = spell(step, alt, 60 + (NAT_PC[step] + alt) % 12, [semis], [deg])[0]
    return n[0] + {0: "", -1: "b", 1: "#"}[n[1]]


def fr_name(name):
    step, alt = parse_root(name)
    return FR[step] + ACC_FR[alt]


def two_five_one(mode, minor=False):
    s = Score(("ii-V-i mineur" if minor else "ii-V-I majeur") +
              (" – shells et notes guides" if mode == "shell" else " – voicings sans fondamentale"))
    for t in CYCLE:
        if minor:
            t = MIN_NAME.get(t, t)
            bars = [[(degree_root(t, 2, 1), "m7b5")], [(degree_root(t, 7, 4), "7b9")], [(t, "m6")], [(t, "m6")]]
            key, label = MIN_FIFTHS[{"G#": "Ab", "C#": "Db"}.get(t, t)], f"{fr_name(t)} mineur"
        else:
            bars = [[(degree_root(t, 2, 1), "m7")], [(degree_root(t, 7, 4), "7")], [(t, "maj7")], [(t, "maj7")]]
            key, label = FIFTHS[t], f"{fr_name(t)} majeur"
        comp(s, bars, mode, label, 80 if t in ("C", "A") else None, key)
    return s


def grid(title, key, chart, tempo=100, beats=4):
    s = Score(title, beats=beats)
    bars = [[tuple(c.split(":")) for c in bar.split()] for bar in chart.split("|") if bar.strip()]
    comp(s, bars, "shell", "1. Shells + notes guides", tempo, key)
    comp(s, bars, "rootless", "2. Voicings sans fondamentale", None, None)
    return s


BLUES_F = ("F:7 | Bb:7 | F:7 | C:m7 F:7 | Bb:7 | B:dim7 | F:7 | A:m7b5 D:7b9 | "
           "G:m7 | C:7 | F:7 D:7b9 | G:m7 C:7")
BLUES_BB = ("Bb:7 | Eb:7 | Bb:7 | F:m7 Bb:7 | Eb:7 | E:dim7 | Bb:7 | D:m7b5 G:7b9 | "
            "C:m7 | F:7 | Bb:7 G:7b9 | C:m7 F:7")
AUTUMN = ("C:m7 | F:7 | Bb:maj7 | Eb:maj7 | A:m7b5 | D:7b9 | G:m6 | G:m6 | "
          "C:m7 | F:7 | Bb:maj7 | Eb:maj7 | A:m7b5 | D:7b9 | G:m6 | G:m6 | "
          "A:m7b5 | D:7b9 | G:m6 | G:m6 | C:m7 | F:7 | Bb:maj7 | Eb:maj7 | "
          "A:m7b5 | D:7b9 | G:m7 C:7 | F:m7 Bb:7 | A:m7b5 | D:7b9 | G:m6 | G:m6")
RHYTHM_A = ("Bb:maj7 G:7b9 | C:m7 F:7 | D:m7 G:7b9 | C:m7 F:7 | "
            "F:m7 Bb:7 | Eb:maj7 E:dim7 | D:m7 G:7b9 | C:m7 F:7")
ALL_THINGS_A = ("F:m7 | Bb:m7 | Eb:7 | Ab:maj7 | Db:maj7 | D:m7 G:7 | C:maj7 | C:maj7")

BLUE_BOSSA = ("C:m7 | C:m7 | F:m7 | F:m7 | D:m7b5 | G:7b9 | C:m7 | C:m7 | "
              "Eb:m7 | Ab:7 | Db:maj7 | Db:maj7 | D:m7b5 | G:7b9 | C:m7 | D:m7b5 G:7b9")
FLY_ME = ("A:m7 | D:m7 | G:7 | C:maj7 C:7 | F:maj7 | B:m7b5 | E:7b9 | A:m7 A:7 | "
          "D:m7 | G:7 | C:maj7 | A:m7 | D:m7 | G:7 | C:maj7 | B:m7b5 E:7b9 | "
          "A:m7 | D:m7 | G:7 | C:maj7 C:7 | F:maj7 | B:m7b5 | E:7b9 | A:m7 A:7 | "
          "D:m7 | G:7 | E:m7 | A:7 | D:m7 | G:7 | C:maj7 | B:m7b5 E:7b9")
SATIN_A = ("D:m7 G:7 | D:m7 G:7 | E:m7 A:7 | E:m7 A:7 | A:m7 D:7 | Ab:m7 Db:7 | C:maj7 | C:maj7 | ")
SATIN_DOLL = (SATIN_A + SATIN_A + "G:m7 | C:7 | F:maj7 | F:maj7 | A:m7 | D:7 | D:m7 | G:7 | " + SATIN_A)

A_TRAIN_A1 = "C:maj7 | C:maj7 | D:7 | D:7 | D:m7 | G:7 | C:maj7 | D:m7 G:7 | "
A_TRAIN_A2 = "C:maj7 | C:maj7 | D:7 | D:7 | D:m7 | G:7 | C:maj7 | C:maj7 | "
A_TRAIN = (A_TRAIN_A1 + A_TRAIN_A2 + "F:maj7 | F:maj7 | F:maj7 | F:maj7 | D:7 | D:7 | D:m7 | G:7 | " + A_TRAIN_A1)

# D'après standardrepertoire.com (grilles relues le 2026-12-03)
TAKE_FIVE_A = "Eb:m Bb:m7 | " * 8
TAKE_FIVE = (TAKE_FIVE_A + "Cb:maj7 Ab:m6 | Bb:m7 Eb:m7 | Ab:m7 Db:7 | Gb:maj7 | "
             "Cb:maj7 Ab:m6 | Bb:m7 Eb:m7 | Ab:m7 Db:7 | F:m7b5 Bb:7b9 | " + TAKE_FIVE_A)
WATERMELON = ("F:7#9 | F:7#9 | F:7#9 | F:7#9 | Bb:9 | Bb:9 | F:7#9 | F:7#9 | "
              "C:9 | Bb:9 | C:9 | Bb:9 | C:9 | Bb:9 | F:7#9 | F:7#9")


def seventh_arpeggios():
    s = Score("Arpèges d'accords de septième (12 tonalités)")
    types = [("maj7", [(0, 0), (4, 2), (7, 4), (11, 6)]), ("7", [(0, 0), (4, 2), (7, 4), (10, 6)]),
             ("m7", [(0, 0), (3, 2), (7, 4), (10, 6)]), ("m7b5", [(0, 0), (3, 2), (6, 4), (10, 6)])]
    for t in CYCLE:
        root = parse_root(t)
        for i, (q, offs) in enumerate(types):
            up = build(root, offs + [(12, 7)], 60)
            seq = up + up[3:0:-1]
            rh = [ev([n], 1) for n in seq]
            rh[0] = ev([seq[0]], 1, None, harmony_xml(root, q))
            lh = [ev(build(root, [(0, 0)], 48), 8)]
            s.measure(rh, lh, key=FIFTHS[t] if i == 0 else None,
                      words=fr_name(t) if i == 0 else None, tempo=80 if t == "C" and i == 0 else None)
    return s


def blues_scale():
    s = Score("Gamme blues (12 tonalités)")
    up = [(0, 0), (3, 2), (5, 3), (6, 4), (7, 4), (10, 6), (12, 7), (10, 6)]
    down = [(7, 4), (6, 4), (5, 3), (3, 2)]
    for t in CYCLE:
        root = parse_root(t)
        u = build(root, up, 60)
        d = build(root, down, 60)
        tonic = build(root, [(0, 0)], 60)
        s.measure([ev([n], 1) for n in u], [ev(build(root, [(0, 0)], 48), 8)],
                  key=FIFTHS[t], words=f"{fr_name(t)} blues",
                  tempo=90 if t == "C" else None)
        s.measure([ev([n], 1) for n in d] + [ev(tonic, 4)], [ev(build(root, [(0, 0)], 48), 8)])
    return s


def main():
    out = Path(sys.argv[1]) / "4 - Jazz"
    files = [
        ("01 - Arpèges de septième", seventh_arpeggios()),
        ("02 - ii-V-I majeur (shells et notes guides)", two_five_one("shell")),
        ("03 - ii-V-I majeur (voicings sans fondamentale)", two_five_one("rootless")),
        ("04 - ii-V-i mineur (voicings sans fondamentale)", two_five_one("rootless", minor=True)),
        ("05 - Gamme blues", blues_scale()),
        ("06 - Grille blues jazz en Fa", grid("Grille blues jazz en Fa", -1, BLUES_F, 110)),
        ("07 - Grille blues jazz en Si bémol", grid("Grille blues jazz en Si bémol", -2, BLUES_BB, 110)),
        ("08 - Grille type Autumn Leaves (sol mineur)", grid("Grille type Autumn Leaves", -2, AUTUMN, 100)),
        ("09 - Grille Rhythm Changes, section A (Si bémol)", grid("Rhythm Changes – section A", -2, RHYTHM_A, 120)),
        ("10 - Grille type All the Things You Are, section A", grid("Grille type All the Things You Are – A", -4, ALL_THINGS_A, 100)),
        ("11 - Grille type Blue Bossa (do mineur)", grid("Grille type Blue Bossa", -3, BLUE_BOSSA, 120)),
        ("12 - Grille type Fly Me to the Moon (Do)", grid("Grille type Fly Me to the Moon", 0, FLY_ME, 110)),
        ("13 - Grille type Satin Doll (Do)", grid("Grille type Satin Doll", 0, SATIN_DOLL, 110)),
        ("14 - Grille type Take the A Train (Do)", grid("Grille type Take the A Train", 0, A_TRAIN, 130)),
        ("15 - Grille type Take Five, 5-4 (mi bémol mineur)", grid("Grille type Take Five (5/4)", -6, TAKE_FIVE, 120, beats=5)),
        ("16 - Grille type Watermelon Man (Fa)", grid("Grille type Watermelon Man", -1, WATERMELON, 120)),
    ]
    for name, s in files:
        s.title = s.title
        lo, hi = s.save(out / f"{name}.musicxml")
        print(f"{name}: {len(s.measures)} mesures, MIDI {lo}-{hi}".encode("ascii", "replace").decode())


if __name__ == "__main__":
    main()
