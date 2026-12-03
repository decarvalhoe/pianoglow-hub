"""Génère des exercices MusicXML pour PianoGlow, tenant dans 37 touches (MIDI 48-84)."""
import sys
from pathlib import Path
from xml.sax.saxutils import escape

LO, HI = 48, 84

LETTERS = "CDEFGAB"
NAT_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
FR = {"C": "Do", "D": "Ré", "E": "Mi", "F": "Fa", "G": "Sol", "A": "La", "B": "Si"}
ACC_FR = {-1: " bémol", 0: "", 1: " dièse"}

# (lettre, altération, armure, doigtés MD montée, MG montée)
MAJOR = [
    ("C", 0, 0, "12312345", "54321321"),
    ("G", 0, 1, "12312345", "54321321"),
    ("D", 0, 2, "12312345", "54321321"),
    ("A", 0, 3, "12312345", "54321321"),
    ("E", 0, 4, "12312345", "54321321"),
    ("B", 0, 5, "12312345", "43214321"),
    ("F", 1, 6, "23412312", "43213214"),
    ("D", -1, -5, "23123412", "32143213"),
    ("A", -1, -4, "34123123", "32143213"),
    ("E", -1, -3, "31234123", "32143213"),
    ("B", -1, -2, "41231234", "32143213"),
    ("F", 0, -1, "12341234", "54321321"),
]
MINOR = [
    ("A", 0, 0, "12312345", "54321321"),
    ("E", 0, 1, "12312345", "54321321"),
    ("B", 0, 2, "12312345", "43214321"),
    ("F", 1, 3, "34123123", "43213214"),
    ("C", 1, 4, "34123123", "32143213"),
    ("G", 1, 5, "34123123", "32143213"),
    ("E", -1, -6, "31234123", "21432132"),
    ("B", -1, -5, "41231234", "21321432"),
    ("F", 0, -4, "12341234", "54321321"),
    ("C", 0, -3, "12312345", "54321321"),
    ("G", 0, -2, "12312345", "54321321"),
    ("D", 0, -1, "12312345", "54321321"),
]
SCALE = {"maj": [0, 2, 4, 5, 7, 9, 11, 12], "min": [0, 2, 3, 5, 7, 8, 11, 12]}
TRIAD = {"maj": [0, 4, 7], "min": [0, 3, 7]}


def key_name(letter, alter, mode):
    return f"{FR[letter]}{ACC_FR[alter]} {'majeur' if mode == 'maj' else 'mineur'}"


def spell(letter, alter, tonic_midi, semis, degrees):
    """Notes (step, alter, octave, midi) pour des intervalles + degrés diatoniques."""
    li = LETTERS.index(letter)
    out = []
    for s, d in zip(semis, degrees):
        midi = tonic_midi + s
        step = LETTERS[(li + d) % 7]
        alt = (midi - NAT_PC[step]) % 12
        alt = alt - 12 if alt > 6 else alt
        octave = (midi - alt) // 12 - 1
        out.append((step, alt, octave, midi))
    return out


class Score:
    def __init__(self, title, beats=4, divisions=2):
        self.title, self.beats, self.div = title, beats, divisions
        self.beams = True
        self.measures = []  # (attrs_xml, directions, staff1_events, staff2_events)
        self.used = []

    def measure(self, rh, lh, key=None, words=None, tempo=None):
        """rh/lh: liste d'événements (notes|None=silence, durée, doigtés) ou None (pause)."""
        self.measures.append((key, words, tempo, rh, lh))

    def _note_xml(self, ev, staff, voice, beam_info):
        notes, dur, fingers = ev[0], ev[1], ev[2]
        harmony = ev[3] if len(ev) > 3 else ""
        typ = {1: "16th", 2: "eighth", 3: "eighth", 4: "quarter", 6: "quarter", 8: "half", 12: "half",
               16: "whole"}[dur * 4 // self.div]
        dot = "<dot/>" if dur * 4 // self.div in (3, 6, 12) else ""
        xml = []
        if notes is None:
            return harmony + f"<note><rest/><duration>{dur}</duration><voice>{voice}</voice><type>{typ}</type>{dot}<staff>{staff}</staff></note>"
        for i, (step, alt, octv, midi) in enumerate(notes):
            assert LO <= midi <= HI, (self.title, midi)
            self.used.append(midi)
            x = "<note>" + ("<chord/>" if i else "")
            x += f"<pitch><step>{step}</step>" + (f"<alter>{alt}</alter>" if alt else "") + f"<octave>{octv}</octave></pitch>"
            x += f"<duration>{dur}</duration><voice>{voice}</voice><type>{typ}</type>{dot}"
            x += f"<staff>{staff}</staff>"
            if beam_info and not i:
                x += "".join(f'<beam number="{n}">{b}</beam>' for n, b in beam_info)
            if fingers and fingers[i]:
                x += f"<notations><technical><fingering>{fingers[i]}</fingering></technical></notations>"
            x += "</note>"
            xml.append(x)
        return harmony + "".join(xml)

    def _staff_xml(self, events, staff, voice):
        full = self.beats * self.div
        if events is None:
            return (f'<note><rest measure="yes"/><duration>{full}</duration><voice>{voice}</voice>'
                    f"<staff>{staff}</staff></note>")
        total = sum(e[1] for e in events)
        assert total == full, (self.title, total, full)
        # Poutres par groupes d'une noire
        out, i = [], 0
        while i < len(events):
            dur = events[i][1]
            if self.beams and dur < self.div and events[i][0] is not None:
                group = [events[i]]
                while len(group) * dur < self.div and i + len(group) < len(events):
                    group.append(events[i + len(group)])
                levels = 1 if dur * 2 == self.div else 2
                for j, ev in enumerate(group):
                    b = "begin" if j == 0 else "end" if j == len(group) - 1 else "continue"
                    out.append(self._note_xml(ev, staff, voice, [(n + 1, b) for n in range(levels)]))
                i += len(group)
            else:
                out.append(self._note_xml(events[i], staff, voice, None))
                i += 1
        return "".join(out)

    def xml(self):
        full = self.beats * self.div
        parts = []
        for n, (key, words, tempo, rh, lh) in enumerate(self.measures, 1):
            m = f'<measure number="{n}">'
            if n == 1 or key is not None:
                m += "<attributes>"
                if n == 1:
                    m += f"<divisions>{self.div}</divisions>"
                if key is not None:
                    m += f"<key><fifths>{key}</fifths></key>"
                if n == 1:
                    m += (f"<time><beats>{self.beats}</beats><beat-type>4</beat-type></time><staves>2</staves>"
                          '<clef number="1"><sign>G</sign><line>2</line></clef>'
                          '<clef number="2"><sign>F</sign><line>4</line></clef>')
                m += "</attributes>"
            if words:
                m += (f'<direction placement="above"><direction-type><words font-weight="bold">{escape(words)}'
                      "</words></direction-type><staff>1</staff></direction>")
            if tempo:
                m += ('<direction placement="above"><direction-type><metronome><beat-unit>quarter</beat-unit>'
                      f"<per-minute>{tempo}</per-minute></metronome></direction-type><staff>1</staff>"
                      f'<sound tempo="{tempo}"/></direction>')
            m += self._staff_xml(rh, 1, 1)
            m += f"<backup><duration>{full}</duration></backup>"
            m += self._staff_xml(lh, 2, 5)
            m += "</measure>"
            parts.append(m)
        return ('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<!DOCTYPE score-partwise PUBLIC "-//Recordare//DTD MusicXML 4.0 Partwise//EN" '
                '"http://www.musicxml.org/dtds/partwise.dtd">\n'
                f'<score-partwise version="4.0"><work><work-title>{escape(self.title)}</work-title></work>'
                "<identification><creator type=\"composer\">Exercices</creator></identification>"
                '<part-list><score-part id="P1"><part-name>Piano</part-name></score-part></part-list>'
                '<part id="P1">' + "".join(parts) + "</part></score-partwise>\n")

    def save(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.xml(), encoding="utf-8")
        return min(self.used), max(self.used)


def ev(notes, dur, fingers=None, harmony=None):
    return (notes, dur, fingers) if harmony is None else (notes, dur, fingers, harmony)


def key_file(letter, alter, fifths, rh_f, lh_f, mode):
    pc = (NAT_PC[letter] + alter) % 12
    name = key_name(letter, alter, mode)
    s = Score(f"{name} : gamme, arpège, accords")
    sc = SCALE[mode]
    deg = list(range(8))

    def scale_bars(tonic, fing):
        up = spell(letter, alter, tonic, sc, deg)
        down = up[::-1]
        return ([ev([n], 1, [f]) for n, f in zip(up, fing)],
                [ev([n], 1, [f]) for n, f in zip(down, fing[::-1])],
                [ev([up[0]], 8, [fing[0]])])

    r1, r2, r3 = scale_bars(60 + pc, rh_f)
    l1, l2, l3 = scale_bars(48 + pc, lh_f)
    s.measure(r1, None, key=fifths, words=f"{name} — Gamme main droite", tempo=60)
    s.measure(r2, None)
    s.measure(r3, None)
    s.measure(None, l1, words="Gamme main gauche")
    s.measure(None, l2)
    s.measure(None, l3)
    s.measure(r1, l1, words="Gamme mains ensemble")
    s.measure(r2, l2)
    s.measure(r3, l3)

    arp_semis = TRIAD[mode] + [12]
    def arp_bars(tonic, fing):
        n = spell(letter, alter, tonic, arp_semis, [0, 2, 4, 7])
        return ([ev([x], 2, [f]) for x, f in zip(n, fing)],
                [ev([n[2]], 2, [fing[2]]), ev([n[1]], 2, [fing[1]]), ev([n[0]], 4, [fing[0]])])
    a1, a2 = arp_bars(60 + pc, "1235")
    b1, b2 = arp_bars(48 + pc, "5321")
    s.measure(a1, None, words="Arpège main droite")
    s.measure(a2, None)
    s.measure(None, b1, words="Arpège main gauche")
    s.measure(None, b2)
    s.measure(a1, b1, words="Arpège mains ensemble")
    s.measure(a2, b2)

    def chords(tonic, fings):
        t = TRIAD[mode]
        inv = [(t, [0, 2, 4]), (t[1:] + [12], [2, 4, 7]), ([t[2], 12, 12 + t[1]], [4, 7, 9])]
        c = [spell(letter, alter, tonic, semis, d) for semis, d in inv]
        return ([ev(c[0], 2, fings[0]), ev(c[1], 2, fings[1]), ev(c[2], 2, fings[2]), ev(c[1], 2, fings[1])],
                [ev(c[0], 8, fings[0])])
    rh_t = 60 + pc if pc <= 8 else 48 + pc
    c1, c2 = chords(rh_t, ["135", "125", "135"])
    d1, d2 = chords(48 + pc, ["531", "531", "521"])
    s.measure(c1, None, words="Accords et renversements main droite")
    s.measure(c2, None)
    s.measure(None, d1, words="Accords et renversements main gauche")
    s.measure(None, d2)
    return s, name


def five_finger():
    s = Score("Positions des cinq doigts (12 tonalités)")
    semis, deg = [0, 2, 4, 5, 7], [0, 1, 2, 3, 4]
    for letter, alter, fifths, _, _ in MAJOR:
        pc = (NAT_PC[letter] + alter) % 12
        r = spell(letter, alter, 60 + pc, semis, deg)
        l = spell(letter, alter, 48 + pc, semis, deg)
        order = [0, 1, 2, 3, 4, 3, 2, 1]
        s.measure([ev([r[i]], 1, [str(i + 1)]) for i in order],
                  [ev([l[i]], 1, [str(5 - i)]) for i in order],
                  key=fifths, words=key_name(letter, alter, "maj"), tempo=60 if letter == "C" and not alter else None)
        s.measure([ev([r[0]], 8, ["1"])], [ev([l[0]], 8, ["5"])])
    return s


def hanon1():
    s = Score("Hanon n°1 (adapté 37 touches)", beats=2, divisions=4)
    def note(deg, base):
        o, d = divmod(deg, 7)
        step = LETTERS[d]
        return (step, 0, base + o, (base + 1 + o) * 12 + NAT_PC[step])
    up, upf_r, upf_l = [0, 2, 3, 4, 5, 4, 3, 2], "12345432", "54321234"
    dn, dnf_r, dnf_l = [0, -2, -3, -4, -5, -4, -3, -2], "54321234", "12345432"
    first = True
    for start in range(0, 8):
        s.measure([ev([note(start + x, 4)], 1, [f]) for x, f in zip(up, upf_r)],
                  [ev([note(start + x, 3)], 1, [f]) for x, f in zip(up, upf_l)],
                  key=0 if first else None, words="Montée" if first else None, tempo=60 if first else None)
        first = False
    for i, start in enumerate(range(11, 4, -1)):
        s.measure([ev([note(start + x, 4)], 1, [f]) for x, f in zip(dn, dnf_r)],
                  [ev([note(start + x, 3)], 1, [f]) for x, f in zip(dn, dnf_l)],
                  words="Descente" if i == 0 else None)
    s.measure([ev([note(0, 4)], 8, ["1"])], [ev([note(0, 3)], 8, ["5"])])
    return s


def main():
    OUT = Path(sys.argv[1])
    report = []
    report.append(("1 - Echauffement/01 - Positions des cinq doigts.musicxml", five_finger()))
    report.append(("1 - Echauffement/02 - Hanon n°1.musicxml", hanon1()))
    for i, k in enumerate(MAJOR, 1):
        s, name = key_file(*k, "maj")
        report.append((f"2 - Tonalites majeures/{i:02d} - {name}.musicxml", s))
    for i, k in enumerate(MINOR, 1):
        s, name = key_file(*k, "min")
        report.append((f"3 - Tonalites mineures/{i:02d} - {name}.musicxml", s))

    for rel, s in report:
        lo, hi = s.save(OUT / rel)
        print(f"{rel}  [{len(s.measures)} mesures, MIDI {lo}-{hi}]")


if __name__ == "__main__":
    main()
