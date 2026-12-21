"""Your Song · Chris Murrin's fingerstyle intro and verse.

Bars 1–8 follow the supplied first page. Bars 9–18 are a practice reading
of the remaining lesson. Each row of hits below is one quarter-note beat.
Durations are in ticks (24 per beat, 6 per sixteenth, 3 per thirty-second).
"""
from practice.notation import Bar, HALF, Step, hit

BPM = 66
CAPO = 2
VIDEO_ID = "o3AstcWl7E8"

# (string, fret above the capo). Lowercase e is the high string.
E2, E3, E4 = (6, 2), (6, 3), (6, 4)
A0, A2, A4, A7 = (5, 0), (5, 2), (5, 4), (5, 7)
D0, D2, D4 = (4, 0), (4, 2), (4, 4)
G0, G2, G3, G4, G6, G9 = (3, 0), (3, 2), (3, 3), (3, 4), (3, 6), (3, 9)
B0, B2, B3, B5, B7, B8 = (2, 0), (2, 2), (2, 3), (2, 5), (2, 7), (2, 8)
e0, e2, e3, e5, e7 = (1, 0), (1, 2), (1, 3), (1, 5), (1, 7)


def bar(first, second, *steps):
    return Bar(first, steps, ((HALF, second),))


INTRO = (
    bar("D", "G/D",
        hit(12, D0), hit(6, G2), hit(6, B3),
        hit(6, D0), hit(6, e2), hit(12, B3),
        hit(12, D0, e3), hit(6, B3), hit(6, G4),
        hit(6, D0), hit(6, e3), hit(12, B3)),
    bar("A/D", "G/D",
        hit(6, D0, G4), hit(6, G6, tech="slide"), hit(6, G2), hit(6, B5),
        hit(6, D0), hit(6, G6), hit(12, G2),
        hit(6, D0, e3), hit(6, B3), hit(6, G4), hit(6, e7),
        hit(6, D0), hit(6, e3), hit(12, B3)),
)

# The second half varies the melody but keeps these figures.
BM_A = (hit(12, A0), hit(6, D4), hit(12, G4, B3), hit(18, G4, B3))
G6 = (hit(12, E3), hit(6, B3), hit(6, G2),
      hit(6, G4, tech="hammer"), hit(6, B3), hit(12, B3))
SLIDE_TO_BM = (
    hit(6, e5), hit(12, e7, tech="slide"), hit(6, G4, B3),
    hit(12, A2), hit(6, D4), hit(6, G4),
    hit(6, B2), hit(3, B3, tech="hammer"), hit(3, B2, tech="pull"), hit(6, G4), hit(6, D4),
)

FIRST_LINE = (
    bar("D", "Gmaj7",
        hit(6, D0), hit(6, G2), hit(6, B3, e2), hit(6, B3, e0),
        hit(6, B3, e2), hit(6, e0, tech="pull"), hit(12, B3, e2),
        hit(6, E3, B3, e2), hit(12, B3, e2), hit(12, B3, e2),
        hit(6, e0, tech="pull"), hit(12, B3)),
    bar("A/C#", "F#m7",
        hit(12, A4), hit(6, D2), hit(6, G2),
        hit(6, e0), hit(6, e5, tech="hammer"), hit(12, e0, tech="pull"),
        hit(18, E2, B2, e2), hit(3, e3, tech="hammer"), hit(3, e2, tech="pull"),
        hit(12, B5), hit(12, B2)),
    bar("Bm", "Bm/A",
        hit(12, A2, B3), hit(6, D4), hit(6, G4),
        hit(6, B3), hit(6, B3), hit(6, B2, tech="pull"), hit(6, B3),
        *BM_A),
    bar("Bm/G#", "G6",
        hit(12, E4), hit(6, G4, B3, pick="down"), hit(12, e2),
        hit(12, B3), hit(6, B0, e0),
        *G6),
)

# From 13:18 the teacher takes the D melody up to Em, then down to G.
D_EM = bar("D", "Em",
           hit(12, D0), hit(6, G2), hit(6, B3),
           hit(12, e2), hit(12, e5),
           hit(18, A7, B8, e7), hit(6, B8),
           hit(12, B7, tech="pull"), hit(12, G9))
G = (hit(12, E3), hit(6, D0), hit(6, G0), hit(12, B3), hit(12, B3))

SECOND_LINE = (
    bar("D", "A",
        hit(12, D0), hit(6, G2), hit(12, B3),
        hit(6, B3), hit(12, B3),
        hit(6, A0, B2, e0), hit(12, e0), hit(12, B3),
        hit(18, e0)),
    bar("F#7", "Bm",
        hit(18, E2), hit(6, G3, B2, e2, pick="down"),
        *SLIDE_TO_BM),
    D_EM,
    bar("G", "A", *G,
        hit(6, A0, B2, e0), hit(6, D2), hit(6, B3), hit(6, B2, tech="pull"),
        hit(6, G4), hit(6, G2, tech="pull"), hit(6, G2, B2, e0, pick="up"),
        hit(6, D2, G2, B2, e0, pick="down")),
)

# 16:37–19:50. Faster hammer and pull on A/C#, then the Bm pickup
# just before the downbeat. Carry the two upper strings into bar 13.
FIRST_VARIATION = (
    bar("D", "Gmaj7",
        hit(12, D0, B3, e2), hit(12, B3, e2),
        hit(6, B3, e2), hit(6, e0, tech="pull"), hit(12, B3, e2),
        hit(6, E3), hit(12, B3, e2), hit(12, B3, e2),
        hit(6, e0, tech="pull"), hit(12, B3)),
    bar("A/C#", "F#m7",
        hit(12, A4), hit(6, D2), hit(6, G2),
        hit(6, e0), hit(3, e5, tech="hammer"), hit(3, e0, tech="pull"), hit(12, B2, e2),
        hit(12, E2), hit(12, B2, e2),
        hit(18, e0), hit(6, G4, B3)),
    bar("Bm", "Bm/A",
        Step(12, (A2,), ties=(G4, B3)), hit(6, D4), hit(6, A2),
        hit(6, G4, B3), hit(6, B2, tech="pull"), hit(12, B3),
        *BM_A),
    bar("Bm/G#", "G6",
        hit(12, E4), hit(6, D4), hit(12, G4),
        hit(6, B3), hit(6, e2), hit(6, B3),
        hit(12, E3, B0, e0), *G6[1:]),
)

# 19:55–21:49. Brush D, add the suspended note over A and finish on D.
SECOND_VARIATION = (
    bar("D", "A",
        hit(12, D0), hit(6, G2), hit(12, B3),
        hit(6, G2, B3, e2, pick="up"), hit(12, D0, G2, B3, e2, pick="down"),
        hit(12, A0, B2, e0), hit(6, B3), hit(12, A0),
        hit(6, B3), hit(12, e0)),
    bar("F#7", "Bm",
        hit(6, G3, B2, e2), hit(6, E2), hit(12, B2, e2),
        *SLIDE_TO_BM),
    D_EM,
    bar("G", "D", *G,
        hit(12, D0, G2, B3, e2, pick="down"), hit(6, D0, G2, B3, e2, pick="down"),
        hit(6, G2, B3, e3, pick="up"),
        hit(6, G2, B3, e3, pick="up"), hit(18, D0, G2, B3, e2, pick="down")),
)

BARS = INTRO + FIRST_LINE + SECOND_LINE + FIRST_VARIATION + SECOND_VARIATION
