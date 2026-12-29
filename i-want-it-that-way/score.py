"""Kenneth Acoustic's 89 numbered bars, including the opening rest.

Eight columns per bar. E A D G B e run from low to high. Stack notes by
writing them together. X is the pair of bass slaps, r a rest, . a hold,
~ a tie and a comma splits an eighth into sixteenths. A small approach
fret in the video becomes a quick slide (G2/4) or hammer-on (D0h2).
Prefixes s, p, h connect to the preceding column. v slides in from above.
w rolls a chord, d/u brush down/up. An integer repeats an identical bar.
"""
import re
from dataclasses import replace

from practice.notation import Bar, EIGHTH, Step, WHOLE


BPM = 99
CAPO = 2
SECTIONS = (
    (1, 5, "Intro"),
    (6, 21, "Verse 1"),
    (22, 29, "Chorus 1"),
    (30, 37, "Verse 2"),
    (38, 45, "Chorus 2"),
    (46, 61, "Bridge"),
    (62, 69, "Chorus 3"),
    (70, 85, "Final chorus"),
    (86, 89, "Outro"),
)

# D3 and Dbar distinguish the other two diagrams labelled D.
# The second chord lands on the & of 2 unless @ gives another eighth.
ROWS = (
    ("",        "r . . . . . . ."),                                # 1
    ("Em",      "E0 D2 B0 G0 D2 B1 pB0 G0"),
    ("C G",     "A3 D2 B1 E3 D0 G0 B3 G0"),
    2,
    ("C G",     "A3 D2 B1 E3 D0 G0B0 D0h2 G0"),

    ("Em",      "E0 D2 B0 G0 D2 B1 G2/4 D0"),                     # 6
    ("C G",     "A3D2 . A3 E3D0 . G0B0 D0h2 G0"),
    6,
    ("C G",     "A3D2 . A3 E3G2 pG0 G0B0 D0h2 G0"),
    6,
    ("C G",     "A3D2 . A3 E3D0 . D0 G0B3 D0"),                  # 11
    ("Em",      "E0D2 . E0 D2/5 E0 D5 G4 sG2E0"),
    ("D G",     "D0G2 . X E3D0G0 . E3 XD0h2 G0"),
    ("Em",      "E0 D2 XG0B0 G0 D2 B1 XG2/4 D0"),
    ("C G",     "A3D2 r X E3D0 . G0B0 XD0h2 G0"),
    14,                                                           # 16
    ("C G",     "wA3D2G0 A3 X E3G2 pG0 E3 XG2/4 E0"),
    ("Em",      "E0G2 pG0,D2 X E0 D2 B1 XG2/4 D0"),
    ("C G",     "wA3D2G0 A3 X E3D0 . G0 XG0B3 D0"),
    ("Em",      "E0D2 . X E0D2/5 E0 D5 XG4 sG2E0"),
    ("D G",     "D0G2 r X E3D0G0 . E3 XB0 B3"),

    ("C",       "A3G0B3 sB5 XB3 pB1A3 B1 B0 XG2 pG0A0"),         # 22
    ("D3 Em",   "A3/5D2/4 . X E0D2G0 . E0 XB0 B3"),
    22,
    ("D3 Em",   "A3/5D2/4 A5 X E0D2G0 . E0 XD4 D2"),
    ("C",       "wA3D2G0 A3 XB3 pB1A3 B1 B0 XG2 pG0A0"),
    ("D G",     "D0G2 r X E3D0G0B0 . G0 X E0"),
    ("Em",      "wE0A2D2 . X E0D2/5 E0 D5 XG4 sG2E0"),
    ("D G",     "D0G2 r X E3D0G0 . E3 XD0h2 G0"),

    14, 15, 14,                                                    # 30–32
    ("C G",     "wA3D2G0 A3 X E3G2 pG0 B0 XB1/3 B3"),
    ("Em",      "E0 vB1 pB0X G0 E0 D2 XG0 E0"),
    ("C G",     "wA3D0G2 pG0 hG2X E3D0G0B0 . D0 XG0B3 G2,pG0"),
    20, 21,

    22,                                                            # 38
    ("D3 Em",   "A3/5D2/4 . X wA2D2G0B0e0 . E0 XG0B3 B3"),
    ("C",       "A3 D2 XB3 pB1A3 B1 B0 XG2 pG0A0"),
    ("D3 Em",   "A3/5D2/4 A5 X E0D2G0 . E0 XD2/4 D2"),
    26, 27,
    ("Em",      "wE0A2D2 . X E0D2/5 E0 D5 XG4 E0"),
    ("Bsus2",   "wA2D4G4 A2 X A2D4G4 . A2 X A0"),

    ("Em",      "wE0A2D2G0 G0 XD2/4 E0G0 E0 G0 XD4 G0"),         # 46
    ("D3",      "A5 G0 XD4 A5D4G0 . A5 X D2,hD4"),
    ("C",       "A3G0 G0 XD4 A3G0 A3 B0 X D2"),
    ("Am7 D3@4","A0 D2 XG0 D2/4 A5 uD4G0B3e0 XG0B3e0 A0e0"),
    ("Em",      "E0e2/3 e2 pe0X E0G0B0e0 . uG0B0e0 X E0e0"),
    ("D D3",    "D0e2/3 e2 pe0X wA5D4G0B3e0 . A5 XG0B3e0 A0e0"), # 51
    ("Cmaj7",   "A3e3 e2 pe0X A3G0B0e0 . A3 B1/3 B3"),
    ("D3",      "dA5D4G0B3 . X A5 D4 . D2 G0"),
    ("Cmaj7",   "A3 D2 G0 B0 . . G2/4 ."),
    ("D G",     "D0G2 . ExDxGx E3D0G0 . . D2 G0"),
    ("Cmaj7",   "A3 D2 G0 B0 . D2 G0 B0"),                        # 56
    55,
    ("Cmaj7",   "A3 G0B0 D2 G0 A3 D2 B1 sB3"),
    ("D3 G@4",  "A5 D4 e3 se2 E3 G0B3 . D0"),
    ("Em",      "E0D2 . E0 D2/5 E0 D5 G4 sG2"),                   # 60
    ("D",       "D0 dD0G2B3e3 e3 e0 B3/5e3/5 . B3e3 ."),

    ("Dbar",    "wD0G2B3e5 D0 X D0G2B3e5 D0 G2B3 X D0"),          # 62
    ("E F#m",   "E0D2G1B0 . X E2D4G2B2 . E2 XD4G2B2 E0"),
    ("D",       "wD0G2B3e0 D0 X D0G2B3e0 D0 G2 XG2 D0G2"),
    ("E F#m",   "wE0A2D2G1B0 E0 X E2D4G2B2 . E2 XD4G2B2 E0"),
    64,
    ("E A",     "wE0A2D2G1B0 E0 X A0D2G2B2 . B2/3 sB2X A0B0"),
    ("F#m",     "E2 D4 XG2B2 E2 D4 G2B2 XG2B2h3 G2B2"),
    ("E A",     "wE0A2D2G1B0 E0 X A0D2G2 . A0 XD2G2B2 e0"),

    ("D",       "wD0G2B3e0 he2 XG2/4B3/5 sG2B3D0 G2B3 G2B2 XG2B0 D0G2"), # 70
    ("E F#m",   "wE0A2D2G1 E0 X E2G2B2e2 . E2 XG2B5 e0"),
    ("D",       "wD0G2B3e0 D0 XG2/4B3/5 sG2B3D0 G2B3 G2B2 XG2B0 D0G2"),
    ("E F#m",   "wE0A2D2G1 E0 X E2D4G2 . E2 XG2 D4"),
    ("D3",      "A3/5D2/4 A5 XB5 A5 B3 sB2A0 pB0X D0G2"),
    ("E A",     "wE0A2D2G1B0 E0 X A0D2G2B2 B2 B2 XD2G2B2 B3"),   # 75
    ("F#m",     "wE2D4B2 E2 X E2D4G2 . E2 XG2B2 E0"),
    69,
    ("D",       "wD0G2B3e0 D0 XG2/4B3/5 sG2B3D0 G2B3 G2B2 XG2B0 D0e2/5"),
    ("E F#m7",  "E0e4 se2 pe0X E2G2B2e0 . E2 XG2B2e0 E0"),
    ("D",       "D0 G2 XG2/4B3/5 sG2B3D0 G2B3 G2B2 XG2B0 D0G2"), # 80
    73, 74,
    ("E A",     "wE0A2D2G1B0 E0 X A0D2G2B2 . A0 XD2G2B2 A0"),
    ("F#m",     "E2D4 . E2 D4G2 . E2 G2B2 E0"),
    ("E A",     "wE0D2G1B0 . E0 A0D2G2 . A0 D2 G2"),

    ("F#m",     "E2D4 . E2 D4G2 . . wD2G2B2 ."),                  # 86
    ("E A@4",   "wE0D2G1B0 . . . wA0D2G2 . . ."),
    ("A",       "~A0D2G2 . . . . . . ."),
    88,
)

TECH = {"w": "roll", "h": "hammer", "p": "pull", "s": "slide", "v": "slide from above"}
PICK = {"d": "down", "u": "up"}
NOTE = re.compile(r"([eBGDAE])([0-5x])(?:([/h])([0-5]))?")


def attacks(token, ticks):
    if token == "r":
        return [Step(ticks)]
    prefix = token[0] if token[0] in (*TECH, *PICK, "~") else ""
    frets = token[len(prefix):].replace("X", "ExAx")
    notes, landing, technique = [], [], ""
    pos = 0
    while pos < len(frets):
        match = NOTE.match(frets, pos)
        assert match, token
        label, fret, move, target = match.groups()
        string = " eBGDAE".index(label)
        notes.append((string, fret if fret == "x" else int(fret)))
        if move:
            technique = "hammer" if move == "h" else "slide"
            landing.append((string, int(target)))
        pos = match.end()
    assert len(dict(notes)) == len(notes) > 0, token
    if prefix == "~":
        return [Step(ticks, ties=tuple(notes))]
    tech = TECH.get(prefix, "mute" if "x" in frets else "")
    if landing:
        # Play the approach on the beat, with the bass or tap. Only the
        # strings under the small slur/slide move a thirty-second later.
        grace = EIGHTH // 4
        return [Step(grace, tuple(notes), tech), Step(ticks - grace, tuple(landing), technique)]
    return [Step(ticks, tuple(notes), tech, PICK.get(prefix, ""))]


def measure(chords, tab):
    shapes = chords.split()
    changes = []
    if len(shapes) == 2:
        shape, _, offset = shapes[1].partition("@")
        changes.append((int(offset or 3) * EIGHTH, shape))
    steps = []
    for column in tab.split():
        if column == ".":
            steps[-1] = replace(steps[-1], ticks=steps[-1].ticks + EIGHTH)
        else:
            parts = column.split(",")
            assert 1 <= len(parts) <= 2
            for token in parts:
                steps.extend(attacks(token, EIGHTH // len(parts)))
    assert sum(st.ticks for st in steps) == WHOLE, tab
    return Bar(shapes[0] if shapes else "", tuple(steps), tuple(changes))


BARS = []
for row in ROWS:
    BARS.append(BARS[row - 1] if isinstance(row, int) else measure(*row))
