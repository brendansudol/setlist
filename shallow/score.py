"""Fret positions, picked figures and strums from the supplied Shallow chart."""
from practice.notation import Bar, EIGHTH, QUARTER, WHOLE, Step, hit

BPM = 97
# Six strings, low E to high e. The chart shows positions without finger numbers.
SHAPES = {
    "Em7": "02203x", "D/F#": "20023x", "G": "320033", "D": "xx0232",
    "C": "x32010", "Am": "x02210", "Em": "022000", "A": "x02220", "Bm": "x24432",
}

def eighths(chord, columns):
    return Bar(chord, tuple(hit(EIGHTH, *notes) for notes in columns))


# The G arrives on the last offbeat and rings through the empty measure.
g_pick = ((6, 3), (3, 0), (2, 3))
g_upper = ((3, 0), (2, 3))
d_pick = ((4, 0), (3, 2), (2, 3))
opening = Bar("Em7", (
    hit(EIGHTH, (6, 0)), hit(EIGHTH, (4, 2)), hit(EIGHTH, (2, 3)), hit(EIGHTH, (3, 0)),
    hit(EIGHTH, (6, 2)), hit(QUARTER, (3, 2), (2, 3)), hit(EIGHTH, *g_pick),
), ((2 * QUARTER, "D/F#"), (7 * EIGHTH, "G")))
held_g = Bar("G", (Step(WHOLE, ties=g_pick),))
intro_c = eighths("C", [((5, 3),), ((4, 2),), ((2, 1),), ((2, 3),),
                        ((3, 0),), ((5, 3),), ((1, 0),), ((2, 3),)])
verse_c = eighths("C", [((5, 3),), ((4, 2),), ((2, 1),), ((3, 0),),
                        ((4, 2),), ((1, 0),), ((2, 1),), ((3, 0),)])

g_to_d = (hit(EIGHTH, (6, 3)), hit(QUARTER, *g_upper))
d_change = ((3 * EIGHTH, "D"),)
intro_end = Bar("G", (*g_to_d, hit(QUARTER, *d_pick),
                      hit(6, (1, 0)), hit(3, (1, 2), tech="hammer"), hit(3, (1, 0), tech="pull"),
                      hit(EIGHTH, (2, 3)), hit(EIGHTH, (3, 2))), d_change)
verse_end = Bar("G", (*g_to_d, hit(5 * EIGHTH, *d_pick)), d_change)
pre_end = Bar("G", (hit(2 * QUARTER, *g_pick), hit(2 * QUARTER, *d_pick)), ((2 * QUARTER, "D"),))

INTRO = (opening, held_g, intro_c, intro_end, opening, held_g)
VERSE = (opening, held_g, verse_c, verse_end)
BREAK = (opening, held_g)
PRECHORUS = (opening, held_g, verse_c, pre_end)

# One character per eighth-note slot. A dash carries the previous stroke.
PATTERNS = (
    ("Chorus strum", "Am", "D-DU-UDU", (), ()),
    ("G to D", "G", "D-DUD-DU", ((2 * QUARTER, "D"),), ()),
    ("Bridge strum", "Bm", "DDDDDDDD", (), (0, 3, 6)),
)


def strum_bar(chord, strokes, changes):
    slots = [i for i, stroke in enumerate(strokes) if stroke != "-"]
    steps = []
    shape = chord
    for i, end in zip(slots, slots[1:] + [8]):
        shape = dict(changes).get(i * EIGHTH, shape)
        notes = [(6 - n, int(fret)) for n, fret in enumerate(SHAPES[shape]) if fret != "x"]
        steps.append(hit((end-i) * EIGHTH, *notes, pick="down" if strokes[i] == "D" else "up"))
    return Bar(chord, tuple(steps), changes)


STRUMS = tuple(strum_bar(chord, strokes, changes) for _, chord, strokes, changes, _ in PATTERNS)
