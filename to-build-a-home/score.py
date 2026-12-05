"""Acoustic Academy's tab. Each distinct printed line is a practice passage."""
from dataclasses import dataclass

from practice.notation import Bar, EIGHTH, HALF, QUARTER, Step, WHOLE, hit

BPM = 72  # Adjustable practice tempo. The PDF gives no tempo marking.
VIDEO_ID = "5p2-_xA-_zU"
SOURCE = f"https://www.youtube.com/watch?v={VIDEO_ID}"
STRING = {name: number for number, name in enumerate("eBGDAE", 1)}


def note(ticks, column):
    """E/e are low/high E. A plus joins frets plucked together."""
    notes = tuple((STRING[n[0]], int(n[1:])) for n in column.split("+"))
    assert len(dict(notes)) == len(notes)
    return hit(ticks, *notes)


def bar(*steps, chord=""):
    return Bar(chord, steps)


def eighths(columns):
    return bar(*(note(EIGHTH, column) for column in columns.split()))


def held(chord, frets):
    return bar(note(WHOLE, frets), chord=chord)


def alternating(bass, melody, inner):
    """Pinch bass and melody once, then alternate with the inner string."""
    return eighths(" ".join((bass + "+" + melody, inner, melody, inner, melody, inner, melody, inner)))


D = "D0+G2+e2"
A = "A0+D2+B2"
E_ADD9 = "E0+D4+G1"

OPENING = (held("D", D), held("A", A), held("Eadd9", E_ADD9), held("Bm", "A2+D4+B3"),
           held("Dsus2", "D0+G2+e0"), held("A", A),
           bar(*(note(QUARTER, n) for n in ("E0", "B0", "D4", "G1")), chord="Eadd9"))


def opening_melody(last_note):
    return bar(note(HALF, D), *(note(EIGHTH, n) for n in ("e2", "e0", "B2", last_note)))


# The two brackets marked 3 span unequal written values. Scale the stems
# inside each bracket by 2/3, including the longer first and last notes.
TRIPLET_MELODY = (
    opening_melody("e0"),
    bar(note(32, A), note(16, "B2"), note(16, "D2+B2")),
    bar(note(16, "E0"), note(16, "B0"), note(16, "G2"), note(32, "D4+G1")),
)
FIFTH_FRET = (
    opening_melody("B5"),
    bar(note(EIGHTH, "A0"), note(QUARTER, "B2"), note(36, "D2+B2"), note(QUARTER, "B2")),
    bar(note(EIGHTH, "E0"), note(EIGHTH, "B0"), note(72, "D4+G1+B0")),
)
BM_WALK = bar(note(EIGHTH, "A2"), note(EIGHTH, "D4"), note(QUARTER, "B3"),
              note(EIGHTH, "B2"), note(EIGHTH, "B3"), note(QUARTER, "e0"))
D_WALK = bar(note(36, "D0+G2"), note(EIGHTH, "B2"), note(QUARTER, "B2"), note(QUARTER, "B2"))
TIED_ENDING = (BM_WALK, D_WALK,
               bar(note(36, A), note(QUARTER, "B0"), note(6, "B2"), note(6, "B0"),
                   Step(QUARTER, ties=((2, 0),))),
               held("Eadd9", E_ADD9))
LOWER_ENDING = (BM_WALK, D_WALK,
                bar(note(HALF, "A0+D2+G4+B2"), note(QUARTER, "G4"), note(QUARTER, "G2")),
                held("Eadd9", E_ADD9))

LOW_D = alternating("A5", "G2", "D4")
HIGH_D = alternating("D0", "e2", "G2")
OVER_A = alternating("A0", "e4", "G2")
HIGH_A = alternating("D0", "e5", "G2")
OPEN_A = alternating("A0", "e0", "G2")
OPEN_E = alternating("E0", "e0", "G1")

MELODY_FILL = (
    bar(note(EIGHTH, "D0+e2"), note(EIGHTH, "G2"), note(EIGHTH, "e2"), note(6, "e4"),
        note(6, "e2"), note(EIGHTH, "e0"), note(EIGHTH, "G2"), note(EIGHTH, "D0+e2"), note(EIGHTH, "G2")),
    eighths("e2 G2 e2 G2 e2 G2 e2 G2"), OVER_A, OVER_A,
)
UPPER_MELODY = (
    HIGH_A, bar(*(note(EIGHTH, n) for n in "D0+e5 G2 e5 G2 e5 G2".split()), note(QUARTER, "e10")),
    alternating("A0", "e5", "G2"), eighths("A0+e5 G2 e5 G2 e5 G2 e9 e7"),
)
DESCENT = (eighths("E0+e7 D6 e7 D6 e5 D6 e4 D6"), alternating("E0", "e4", "D6"))
MOVING_BASS = (HIGH_A, eighths("D0+e5 G2 e5 G2 e4 G2 e5 G2"),
               alternating("D4", "e5", "G2"), alternating("D4", "e5", "G2"))
CLOSING = (
    alternating("E0", "B0", "D2"), eighths("E0+B0 D2 B0 D2 A0+D2+B2 D2 B2 G4"),
    bar(*(note(QUARTER, n) for n in ("E0", "D2", "D4", "G2"))), held("E", "E0+A2+D2+G1"),
)


@dataclass(frozen=True)
class Passage:
    name: str
    times: tuple
    bars: tuple


CHAPTERS = (
    ("opening", "Opening chords and melody", (
        Passage("Opening chord shapes", (20,), OPENING),
        Passage("Melody with triplets", (140, 300), TRIPLET_MELODY),
        Passage("Melody to fret 5", (220,), FIFTH_FRET),
        Passage("The tied open B", (320,), TIED_ENDING),
        Passage("The lower ending", (430,), LOWER_ENDING),
    )),
    ("picking", "Repeating picking patterns", (
        Passage("D in two positions", (480, 610), (LOW_D, LOW_D, HIGH_D, HIGH_D)),
        Passage("High e at frets 4 and 5", (550, 618), (OVER_A, OVER_A, HIGH_A, HIGH_A)),
        Passage("Open high e over A and E", (590, 630), (OPEN_A, OPEN_A, OPEN_E, OPEN_E)),
    )),
    ("closing", "Melody and closing variations", (
        Passage("The 4–2–0 fill", (640, 790), MELODY_FILL),
        Passage("Up to fret 10", (710,), UPPER_MELODY),
        Passage("Descending over low E", (750,), DESCENT),
        Passage("Moving the D-string bass", (810, 858), MOVING_BASS),
        Passage("The closing E chord", (850, 870), CLOSING),
    )),
)
