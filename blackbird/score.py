"""The 59 printed measures of the supplied Blackbird tab, in playing order.

Each beat has four sixteenth-note slots. E/e are the low/high E strings,
+ joins simultaneous notes, and . extends the preceding event. d/u mark
brush direction, parentheses a light brush, ~ a tie and r a rest.
"""
from practice.notation import Bar, QUARTER, Step


SECTIONS = (
    (1, 2, "Intro"), (3, 10, "Verse 1"), (11, 12, "Interlude 1"),
    (13, 20, "Verse 2"), (21, 25, "Chorus 1"), (26, 33, "Instrumental"),
    (34, 38, "Chorus 2"), (39, 44, "Bridge"), (45, 46, "Interlude 2"),
    (47, 54, "Verse 3"), (55, 59, "Outro"),
)
TEMPO_CHANGES = {1: 93, 21: 95, 34: 93, 39: 95, 45: 93}
METER_CHANGES = {1: 3, 2: 4, 3: 3, 4: 4, 7: 2, 8: 4, 13: 3, 14: 4,
                 17: 2, 18: 4, 25: 2, 26: 3, 27: 4, 30: 2, 31: 4,
                 38: 2, 39: 3, 40: 4, 43: 3, 44: 2, 45: 4, 47: 3,
                 48: 4, 51: 2, 52: 4}


def brush(bass, fret, *, first=None, last=None, passing="G0"):
    """Two beats of alternating index brushes over one bass note."""
    pair = f"G0+B{fret}"
    return (f"{bass}+B{fret} . {first or 'd:' + pair} u:{pair} | "
            f"{bass} {passing} {last or 'd:' + pair} .")


def halves(chords, first, second):
    return chords, first + " | " + second


opening = "E3+B0 . G0 . | A0+B1 . G0 . | A2+B3↗ . . ."
high_g = brush("A10", 12)
em_eb = halves("Em - E♭aug", brush("A7", 8), brush("A6", 8))
c_minor = halves("C - Cm", brush("A3", 5), brush("A3", 4))
g_over_b = brush("A2", 3)
d_sus = brush("D0", 1)
low_g = brush("E3", 0)
c_to_b = "A3+B5 . G0 . | A2+B3 . G0 ."
chorus_walk = ("Fadd9 Em Dmadd11 C", "A8+B10 . G0 . | A7+B8 . G0 . | A5+B6 . G0 . | A3+B5 . G0 .")
climb = "C A7/C# Dadd11 B7#5/D#"
short_walk = "A5+B7 . G0 . | A4+e3 . G0 ."

# A number reuses an earlier measure only when the frets, brushes and rhythm match.
ROWS = (
    ("G Am7 Bm", opening),                                                        # 1
    halves("G", high_g, brush("A10", 12, last="G0+B12↘")),                       # 2
    1,                                                                            # 3
    halves("G", high_g, brush("A10", 12, last="u:G0+B12↘")),                     # 4
    (climb, "A3+B5 . G0 . | A4+e3 . G0 . | A5+B7 . G0 . | A6+e5 . G0 ."),       # 5
    em_eb,                                                                        # 6
    ("Dadd11 A7/C#", "A5+B7 . G0 . | A4+B0+e3 . G0 ."),                          # 7
    c_minor,                                                                      # 8
    halves("G/B - A7", g_over_b, brush("A0", 2, first="d:G0+B(2)")),              # 9
    halves("D7sus4 - G", d_sus, brush("E3", 0, passing="D0")),                    # 10
    halves("C G/B A7", c_to_b, brush("A0", 2, first="d:G0+B(2)", last="d:G0+B2+e(0)")),  # 11
    halves("D7sus4 - G", brush("D0", 1, last="d:G0+B1+e(0)"), low_g),             # 12
    ("G Am7 Bm", "E3+B0 . d:D(0)+G0+B0 . | A0+B1 . G0+B(0) . | A2+B3↗ . . ."),   # 13
    halves("G", high_g, brush("A10", 12, last="d:G0+B(12)")),                     # 14
    (climb, "A3+B5 . G0 . | A4+e3 . G0 . | A5+B7 . G0+B7 . | A6+B(0)+e5 . G0 ."), # 15
    6, ("Dadd11 A7/C#", short_walk), 8,                                           # 16–18
    halves("G/B - A7", g_over_b, brush("A0", 2)),                                 # 19
    halves("D7sus4 - G", d_sus, low_g),                                           # 20
    chorus_walk,                                                                  # 21
    halves("B♭6 - C", brush("A1", 3), brush("A3", 5)),                            # 22
    21, halves("B♭6 - A7", brush("A1", 3), brush("A0", 2)),                       # 23–24
    ("D7sus4", d_sus),                                                            # 25
    ("G Am7 G/B", opening),                                                       # 26
    halves("G", high_g, "A10+B12 . d:G0+B12 . | A10+B12↘ . . ."),                # 27
    (climb, "A3+B5 . G0+B5 . | A4+e3 . G0 . | A5+B7 . G0+B7 . | A6+e5 . G0 ."), # 28
    6, 17, 8, 19, 20,                                                             # 29–33
    21, 22, 21, 24, 25,                                                           # 34–38
    1, halves("G", high_g, "A10+B12 . G0 . | A10 G0 d:G0+B12 ."),                 # 39–40
    halves("G", high_g, high_g),                                                  # 41
    ("G", "A10+B12 . G0 . | A10+B12 . G0 . | A10+B12 . G0+B12 . | A10+B12 . . ."), # 42
    ("G", "~A10+B12 . . . | . . . . | . . . ."),                                 # 43
    ("G", "r . . . | r . A10+B12↘ ."),                                           # 44
    ("G Am7 G/B C", "E3+B0 . G0 . | A0+B1 . G0 . | A2+B3 . G0 . | A3+B5 . G0 ."), # 45
    halves("G/B A7 D7sus4", "A2+B3 . G0 . | A0+B2 . G0 .", d_sus),               # 46
    1, 4,                                                                         # 47–48
    (climb, "A3+B5 . G0 . | A4+e3 . G0 . | A5+B7 . G0+B7 . | A6+e5 . G0 ."),   # 49
    6, 17, 8, 19, 20,                                                             # 50–54
    halves("C G/B A7", c_to_b, brush("A0", 2)), 20, 55,                           # 55–57
    halves("D7sus4 - G", d_sus, "E3+B0 . . D0+G0+B0+ex | . . . ."),               # 58
    ("G", "~D0+G0+B0+ex . . . | . . . . | . . . . | . . . ."),                   # 59
)

STRING_NUMBER = {name: n for n, name in enumerate("eBGDAE", 1)}


def read_step(token, ticks):
    if token == "r":
        return Step(ticks)
    pick = {"d:": "down", "u:": "up"}.get(token[:2], "")
    if pick:
        token = token[2:]
    tech = {"↗": "slide up", "↘": "slide out"}.get(token[-1], "")
    if tech:
        token = token[:-1]
    tied = token.startswith("~")
    notes, ghosts = [], []
    for symbol in token.lstrip("~").split("+"):
        string, value = STRING_NUMBER[symbol[0]], symbol[1:]
        if value.startswith("(") and value.endswith(")"):
            ghosts.append(string)
            value = value[1:-1]
        fret = value if value == "x" else int(value)
        assert fret == "x" or 0 <= fret <= 24
        notes.append((string, fret))
    assert len(dict(notes)) == len(notes)
    if tied:
        return Step(ticks, ties=tuple(notes))
    return Step(ticks, tuple(notes), tech, pick, ghosts=tuple(ghosts))


def read_bar(chords, grid):
    beats = [group.split() for group in grid.split("|")]
    assert all(len(group) == 4 for group in beats)
    slots = [token for beat in beats for token in beat]
    starts = [i for i, token in enumerate(slots) if token != "."]
    assert starts[0] == 0
    steps = tuple(read_step(slots[i], (end-i) * QUARTER // 4)
                  for i, end in zip(starts, starts[1:] + [len(slots)]))
    names = chords.split()
    assert len(names) <= len(beats)
    changes = tuple((beat * QUARTER, name) for beat, name in enumerate(names) if beat and name != "-")
    return Bar(names[0], steps, changes)


BARS = []
for number, row in enumerate(ROWS, 1):
    if isinstance(row, int):
        assert 1 <= row < number
        BARS.append(BARS[row - 1])
    else:
        BARS.append(read_bar(*row))
